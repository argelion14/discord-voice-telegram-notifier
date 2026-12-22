import asyncio
import re
import sqlite3
from time import monotonic

import aiohttp


class Telegram:
    def __init__(self, db, session):
        self.db = db
        self.session = session
        self.error = ""
        self.queue = asyncio.Queue(200)
        self.lock = asyncio.Lock()
        self.retry_at = 0.0

    def enqueue(self, event, message, actor=""):
        try:
            self.queue.put_nowait((self.db.config, event, message, actor))
        except asyncio.QueueFull:
            self.error = "Cola llena. Se ha descartado un aviso."

    async def run(self):
        while True:
            item = await self.queue.get()
            try:
                await self.send(*item)
            finally:
                self.queue.task_done()

    async def send(self, config, event, message, actor=""):
        ok = await self._send(config, event, message, actor)
        if hasattr(self.db, "log"):
            try:
                self.db.log("INFO" if ok else "ERROR", "Telegram enviado" if ok else "Error de Telegram")
            except sqlite3.Error:
                self.error = "No se pudo guardar el registro."
        return ok

    async def _send(self, config, event, message, actor):
        if self.session is None:
            self.error = "Telegram desactivado durante la prueba."
            return False
        async with self.lock:
            token = config["telegram_token"]
            chat = config["chat"]
            if not re.fullmatch(r"[0-9]+:[A-Za-z0-9_-]+", token) or not chat:
                self.error = "Revisa el token y el ID del chat de Telegram."
                return False
            url = f"https://api.telegram.org/bot{token}/sendMessage"
            payload = {"chat_id": chat, "text": message[:4096],
                       "disable_notification": config["silent"]}
            for attempt in range(4):
                # The deadline belongs to the sender, even after the last attempt.
                remaining = self.retry_at - monotonic()
                if remaining > 0:
                    await asyncio.sleep(remaining)
                if any(config[k] != self.db.config[k] for k in ("telegram_token", "chat")):
                    return False
                delay = 2 ** attempt
                try:
                    async with self.session.post(url, json=payload, allow_redirects=False) as response:
                        status = response.status
                        body = await response.json(content_type=None)
                    if status == 200 and body.get("ok"):
                        try:
                            if actor:
                                self.db.record(event, payload["text"], actor)
                            else:
                                self.db.record(event, payload["text"])
                        except sqlite3.Error:
                            self.error = "Aviso enviado. No se pudo guardar el historial."
                            return True
                        self.error = ""
                        return True
                    self.error = f"Telegram rechazó la petición (HTTP {status})."
                    if status == 429:
                        delay = max(delay, int(body.get("parameters", {}).get("retry_after", 0)))
                        self.retry_at = monotonic() + delay
                        self.error = f"Telegram pide esperar {delay} segundos."
                        if delay > 60:
                            return False
                        continue
                    elif status < 500 and status != 408:
                        return False
                except (aiohttp.ClientError, TimeoutError, ValueError, AttributeError, TypeError):
                    self.error = "Sin respuesta válida de Telegram."
                if attempt < 3:
                    await asyncio.sleep(delay)
            return False
