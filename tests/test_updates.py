import asyncio
import re
from contextlib import closing
from unittest.mock import AsyncMock

import httpx
import pytest
from cryptography.fernet import Fernet
from fastapi.testclient import TestClient

from app.db import Database
from app.main import create_app
from app.version import Updates, is_newer, retry_deadline


@pytest.mark.parametrize("current,latest,expected", [
    ("v1.9.9", "v1.10.0", True),
    ("1.10.0", "1.9.99", False),
    ("v1.0.0", "1.0.0", False),
    ("1.0.0+build.1", "1.0.0+build.2", False),
    ("dev", "1.0.0", False),
    ("ci", "1.0.0", False),
    ("1.0.0", "v2.0.0-beta.1", False),
    ("1.0.0-rc.2", "1.0.0-rc.10", True),
    ("1.0.0-rc.1", "v1.0.0", True),
    ("1.0.0", "1.02.3", False),
])
def test_comparison(current, latest, expected):
    assert is_newer(current, latest) is expected


@pytest.fixture
def db(tmp_path, monkeypatch):
    for name in ("SMOKE_TEST", "DISCORD_TOKEN", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID",
                 "ADMIN_USER", "ADMIN_PASSWORD", "SECRET_KEY", "COOKIE_SECURE", "GITHUB_TOKEN",
                 "UPDATE_CHECK_ENABLED", "UPDATE_CHECK_INTERVAL_HOURS"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    monkeypatch.setenv("APP_VERSION", "v1.4.2")
    monkeypatch.setenv("APP_REPOSITORY", "owner/project")
    database = Database(tmp_path / "service.db", Fernet(Fernet.generate_key()))
    with closing(database.conn):
        yield database


def test_conditional_and_persisted_cache(db, monkeypatch, caplog):
    monkeypatch.setenv("GITHUB_TOKEN", "private-test-value")
    requests = []

    def respond(request):
        requests.append(request)
        assert request.url == "https://api.github.com/repos/owner/project/releases/latest"
        assert request.headers["Authorization"] == "Bearer private-test-value"
        assert request.headers["Accept"] == "application/vnd.github+json"
        assert request.extensions["timeout"]["read"] == 5
        if len(requests) == 1:
            return httpx.Response(200, json={"tag_name": "v1.5.0"}, headers={"ETag": '"abc"'})
        assert request.headers["If-None-Match"] == '"abc"'
        return httpx.Response(304)

    transport = httpx.MockTransport(respond)
    first = Updates(db, AsyncMock(), transport)
    assert asyncio.run(first.check()) is None
    second = Updates(db, AsyncMock(), transport)
    assert second.status()["latest"] == "1.5.0"
    asyncio.run(second.check())
    assert len(requests) == 1
    assert asyncio.run(second.check(manual=True)) is None
    assert second.status()["release_url"] == "https://github.com/owner/project/releases/tag/v1.5.0"
    assert second.status()["update_available"]
    assert "Espera" in asyncio.run(Updates(db, AsyncMock(), transport).check(manual=True))
    assert len(requests) == 2
    assert "private-test-value" not in caplog.text
    assert "private-test-value" not in str(db.updates(second.scope))


@pytest.mark.parametrize("code", [403, 429])
def test_limits_survive_restart(db, monkeypatch, code):
    clock = [1700000000]
    monkeypatch.setattr("app.version.time", lambda: clock[0])
    calls = []

    def respond(request):
        calls.append(request)
        return httpx.Response(code, headers={"Retry-After": "90", "X-RateLimit-Reset": "1700000180"})

    transport = httpx.MockTransport(respond)
    updates = Updates(db, AsyncMock(), transport)
    assert str(code) in asyncio.run(updates.check())
    updates = Updates(db, AsyncMock(), transport)
    assert updates.next_check() == 1700000180
    clock[0] += 120
    assert str(code) in asyncio.run(updates.check(manual=True))
    assert len(calls) == 1
    clock[0] += 61
    asyncio.run(updates.check())
    assert len(calls) == 2
    assert retry_deadline({"Retry-After": "Tue, 14 Nov 2023 22:20:00 GMT"}, 1700000000) == 1700000400


@pytest.mark.parametrize("code,reason", [
    (404, "privado"), (401, "credenciales"), (500, "500"), (304, "304"),
    (0, "5 segundos"), (-1, "conectar"), (200, "no válida"),
])
def test_failure(db, code, reason):
    def respond(request):
        if code == 0:
            raise httpx.ReadTimeout("sensitive-data")
        if code == -1:
            raise httpx.ConnectError("sensitive-data")
        return httpx.Response(code, content=b"sensitive-data")

    updates = Updates(db, AsyncMock(), httpx.MockTransport(respond))
    assert reason in asyncio.run(updates.check())
    assert "sensitive-data" not in str(updates.status())
    assert not updates.status()["update_available"]


def test_preview_channel(db, monkeypatch):
    monkeypatch.setenv("APP_VERSION", "1.5.0-rc.1")

    def respond(request):
        assert request.url.path.endswith("/releases")
        return httpx.Response(200, json=[
            {"tag_name": "v1.4.2"}, {"tag_name": "v1.5.0-rc.2", "prerelease": True},
            {"tag_name": "v3.0.0", "draft": True},
        ])

    updates = Updates(db, AsyncMock(), httpx.MockTransport(respond))
    asyncio.run(updates.check())
    assert updates.status()["latest"] == "1.5.0-rc.2"


def test_notice_once_per_release(db):
    async def scenario():
        telegram = AsyncMock()
        telegram.send.return_value = True
        tag = ["v1.5.0"]
        transport = httpx.MockTransport(lambda req: httpx.Response(200, json={"tag_name": tag[0]}))
        for version, count in [("v1.5.0", 1), ("v1.5.0", 1), ("v1.6.0", 2), ("v1.5.0", 2)]:
            tag[0] = version
            monitor = Updates(db, telegram, transport)
            monitor.configure(True, 1, True)
            monitor.cache["checked"] = 0
            task = asyncio.create_task(monitor.run())
            try:
                async with asyncio.timeout(2):
                    while not monitor.cache["checked"] or monitor.notice:
                        await asyncio.sleep(0)
                assert telegram.send.await_count == count
                assert db.notified(monitor.repo, version[1:])
            finally:
                task.cancel()
                await asyncio.gather(task, return_exceptions=True)

    asyncio.run(scenario())


@pytest.mark.parametrize("var,value", [
    ("UPDATE_CHECK_ENABLED", "false"), ("APP_VERSION", "dev"), ("APP_VERSION", "ci"),
    ("SMOKE_TEST", "1"), ("APP_REPOSITORY", "../other"),
])
def test_no_external_checks(db, monkeypatch, var, value):
    monkeypatch.setenv(var, value)
    monitor = Updates(db, AsyncMock(), httpx.MockTransport(lambda request: pytest.fail("Unexpected HTTP")))
    assert asyncio.run(monitor.check(manual=True))
    assert not monitor.status()["update_available"]


def test_panel_auth_privacy_and_manual(db, monkeypatch):
    monkeypatch.setenv("APP_COMMIT", "abcdef1234567890")
    monkeypatch.setenv("UPDATE_CHECK_INTERVAL_HOURS", "12")
    calls = []

    def respond(request):
        calls.append(request)
        return httpx.Response(200, json={"tag_name": "v1.5.0"})

    app = create_app()
    app.state.update_transport = httpx.MockTransport(respond)
    with TestClient(app) as client:
        def post(action, **data):
            data["csrf"] = re.search('name="csrf" value="([^"]+)"', client.get("/").text)[1]
            return client.post("/" + action, data=data)

        assert client.get("/health").json() == {"status": "ok", "version": "1.4.2"}
        assert client.get("/api/version").status_code == 401
        assert post("check-version").status_code == 403
        assert client.post("/updates", data={"hours": 1}).status_code == 403
        page = post("setup", user="admin", password="test-password-123")
        assert "abcdef12" in page.text and "Actualización disponible: v1.5.0" in page.text
        assert "docker compose pull &amp;&amp; docker compose up -d" in page.text
        result = client.get("/api/version").json()
        assert set(result) == {"current", "latest", "update_available", "release_url", "checked_at", "error"}
        assert result["update_available"]
        assert app.state.updates.settings["hours"] == 12
        assert len(calls) == 1
        assert "Comprobación completada" in post("check-version").text
        assert "Espera" in post("check-version").text
        assert post("updates", hours=2).status_code == 400
        assert "Actualización disponible" not in post("updates", hours=24).text
        assert client.get("/api/version").json()["latest"] is None
        post("check-version")
        assert len(calls) == 2

    app = create_app()
    app.state.update_transport = httpx.MockTransport(respond)
    with TestClient(app):
        assert not app.state.updates.active
        assert app.state.updates.settings["hours"] == 24
        assert len(calls) == 2
