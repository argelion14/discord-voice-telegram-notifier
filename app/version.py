"""Build metadata and the read-only GitHub release monitor."""
import asyncio
import math
import os
import re
import sqlite3
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from time import time

import httpx
from semver import Version

INTERVALS = (1, 6, 12, 24)
DEFAULT_REPO = "argelion14/discord-voice-telegram-notifier"


def parse_version(value):
    if not isinstance(value, str) or len(value) > 200:
        return None
    try:
        return Version.parse(value.strip().removeprefix("v"))
    except ValueError:
        return None


def is_newer(current, latest):
    installed, candidate = parse_version(current), parse_version(latest)
    if installed is None or candidate is None:
        return False
    return (not candidate.prerelease or bool(installed.prerelease)) and candidate > installed


def timestamp(seconds):
    if seconds:
        return datetime.fromtimestamp(seconds, UTC).isoformat(timespec="seconds").replace("+00:00", "Z")
    return None


def retry_deadline(headers, now):
    """Both delta seconds and an HTTP date are valid Retry-After values."""
    deadlines = [now + 60]
    retry = headers.get("Retry-After", "")
    if re.fullmatch(r"[0-9]{1,10}", retry):
        deadlines.append(now + int(retry))
    elif retry:
        try:
            deadlines.append(parsedate_to_datetime(retry).timestamp())
        except (ValueError, TypeError, OverflowError, OSError):
            pass
    reset = headers.get("X-RateLimit-Reset", "")
    if re.fullmatch(r"[0-9]{1,10}", reset):
        deadlines.append(int(reset))
    return max(deadlines)


def release_tag(data, preview):
    # The stable endpoint returns one release. Preview builds also follow RCs.
    entries = data if preview else [data]
    if not isinstance(entries, list):
        return None
    candidates = {}
    for entry in entries:
        if not isinstance(entry, dict) or entry.get("draft"):
            continue
        tag = entry.get("tag_name")
        version = parse_version(tag)
        if version is None or tag != tag.strip():
            continue
        if not preview and (entry.get("prerelease") or version.prerelease):
            continue
        candidates[version] = tag
    return candidates[max(candidates)] if candidates else None


class Updates:
    def __init__(self, db, telegram, transport=None):
        self.db = db
        self.telegram = telegram
        self.transport = transport
        raw = os.getenv("APP_VERSION", "").strip() or "dev"
        installed = parse_version(raw)
        self.current = str(installed) if installed else raw if raw in ("ci", "dev") else "dev"
        self.preview = bool(installed and installed.prerelease)
        self.commit = os.getenv("APP_COMMIT", "").strip()[:8]
        self.built = os.getenv("APP_BUILD_DATE", "").strip()
        repo = os.getenv("APP_REPOSITORY", "").strip() or DEFAULT_REPO
        self.repo = repo if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*/[\w.-]+", repo, re.ASCII) and repo.split("/")[1] not in (".", "..") else ""
        self.scope = f"{self.repo.lower()}:{'preview' if self.preview else 'stable'}"
        self.cache = db.updates(self.scope)
        hours = os.getenv("UPDATE_CHECK_INTERVAL_HOURS", "")
        self.settings = {"enabled": True, "notify": False,
                         "hours": int(hours) if hours in ("1", "6", "12", "24") else 6}
        self.settings.update(db.updates("preferences"))
        self.locked = os.getenv("UPDATE_CHECK_ENABLED", "").strip().lower() in ("false", "0", "off", "no")
        self.smoke = os.getenv("SMOKE_TEST") == "1"
        self.lock = asyncio.Lock()
        self.wake = asyncio.Event()
        self.notice = None

    @property
    def enabled(self):
        return self.settings["enabled"] and not self.locked and not self.smoke

    @property
    def active(self):
        return self.enabled and self.current not in ("dev", "ci") and bool(self.repo)

    def configure(self, enabled, hours, notify):
        if hours not in INTERVALS:
            raise ValueError("El intervalo debe ser 1, 6, 12 o 24 horas.")
        settings = {"enabled": enabled, "hours": hours, "notify": notify}
        self.db.save_updates("preferences", settings)
        self.settings = settings
        if self.notice and (not self.active or not notify):
            self.notice.cancel()
        self.wake.set()

    def status(self):
        cache = self.cache if self.active else {}
        tag = cache.get("tag")
        latest = tag.removeprefix("v") if tag else None
        error = cache.get("error")
        if self.enabled and not self.repo:
            error = "APP_REPOSITORY debe tener el formato propietario/repositorio."
        return {
            "current": self.current,
            "latest": latest,
            "update_available": not error and is_newer(self.current, latest),
            "release_url": f"https://github.com/{self.repo}/releases/tag/{tag}" if tag else None,
            "checked_at": timestamp(cache.get("checked")),
            "error": error,
        }

    def next_check(self):
        return self.cache.get("retry_at") or (
            self.cache.get("checked", 0) + self.settings["hours"] * 3600
        )

    async def _fetch(self):
        headers = {"User-Agent": "Voz-Update-Checker/1", "Accept": "application/vnd.github+json"}
        token = os.getenv("GITHUB_TOKEN", "").strip()
        if token:
            headers["Authorization"] = f"Bearer {token}"
        if self.cache.get("etag") and self.cache.get("tag"):
            headers["If-None-Match"] = self.cache["etag"]
        suffix = "?per_page=100" if self.preview else "/latest"
        url = f"https://api.github.com/repos/{self.repo}/releases{suffix}"
        async with asyncio.timeout(5), httpx.AsyncClient(
            timeout=5, transport=self.transport, follow_redirects=False, trust_env=False
        ) as client:
            response = await client.get(url, headers=headers)
        code = response.status_code
        if code == 304 and self.cache.get("tag"):
            return {"error": None, "etag": response.headers.get("etag", self.cache.get("etag"))}
        if code in (403, 429):
            until = retry_deadline(response.headers, time())
            return {"error": f"GitHub ha limitado el acceso ({code}). Reintento a partir de {timestamp(until)}.",
                    "retry_at": until}
        if code == 404:
            return {"error": "Repositorio privado, inexistente o sin versiones publicadas.",
                    "tag": None, "etag": None}
        if code == 401:
            return {"error": "GitHub rechazó las credenciales. Revisa GITHUB_TOKEN."}
        if code != 200:
            return {"error": f"GitHub respondió con HTTP {code}."}
        tag = release_tag(response.json(), self.preview)
        if not tag:
            return {"error": "No hay versiones publicadas compatibles con SemVer.", "tag": None, "etag": None}
        return {"tag": tag, "etag": response.headers.get("etag"), "error": None}

    async def check(self, manual=False):
        async with self.lock:
            now = time()
            if not self.active:
                return "Las comprobaciones no están disponibles en esta configuración."
            if now < self.cache.get("retry_at", 0):
                return self.cache["error"]
            if manual:
                remaining = self.cache.get("manual_at", 0) + 60 - now
                if remaining > 0:
                    return f"Espera {math.ceil(remaining)} s antes de volver a comprobar."
                self.cache["manual_at"] = now
            elif now < self.next_check():
                return None
            try:
                result = await self._fetch()
            except (TimeoutError, httpx.TimeoutException):
                result = {"error": "GitHub no respondió en 5 segundos."}
            except httpx.HTTPError:
                result = {"error": "No se pudo conectar con GitHub."}
            except (ValueError, TypeError, OverflowError, RecursionError):
                result = {"error": "Respuesta de GitHub no válida."}
            self.cache.update(checked=time(), retry_at=0)
            self.cache.update(result)
            self.db.save_updates(self.scope, self.cache)
            if manual:
                self.wake.set()
            return self.cache["error"]

    async def _notify(self, status):
        version = status["latest"]
        message = f"🔔 Voz · Actualización disponible: v{version}\n{status['release_url']}"
        if await self.telegram.send(self.db.config, "update", message):
            self.db.mark_notified(self.repo.lower(), version)

    async def run(self):
        try:
            while True:
                self.wake.clear()
                try:
                    if not self.active:
                        await self.wake.wait()
                        continue
                    await self.check()
                    status = self.status()
                    if (self.settings["notify"] and status["update_available"]
                            and not self.db.notified(self.repo.lower(), status["latest"])):
                        self.notice = asyncio.create_task(self._notify(status))
                        await asyncio.gather(self.notice, return_exceptions=True)
                        self.notice = None
                    delay = max(1, self.next_check() - time())
                except sqlite3.Error:
                    delay = 300
                try:
                    await asyncio.wait_for(self.wake.wait(), timeout=delay)
                except TimeoutError:
                    pass
        finally:
            if self.notice:
                self.notice.cancel()
