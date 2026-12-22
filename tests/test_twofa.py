import base64
import csv
import json
import re
import sqlite3
import time
from contextlib import contextmanager
from io import BytesIO, StringIO

import pyotp
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app import cli, security, twofa
from app.db import Database
from app.main import create_app

CREDS = {"user": "admin", "password": "test-only-local-42"}


@pytest.fixture
def panel(tmp_path, monkeypatch):
    for name in ("ADMIN_USER", "ADMIN_PASSWORD", "SECRET_KEY", "DISCORD_TOKEN", "TELEGRAM_BOT_TOKEN",
                 "TELEGRAM_CHAT_ID", "COOKIE_SECURE"):
        monkeypatch.setenv(name, "")
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    monkeypatch.setenv("SMOKE_TEST", "1")
    with TestClient(create_app()) as client:
        post(client, "setup", **CREDS)
        yield client


def post(client, action, **data):
    csrf = re.search('name="csrf" value="([^"]+)"', client.get("/").text)[1]
    return client.post("/" + action, data={**data, "csrf": csrf})


def account(client):
    with sqlite3.connect(client.app.state.folder / "config.db") as conn:
        return dict(zip(("enabled", "remaining"), conn.execute(
            "SELECT enabled,(SELECT count(*) FROM recovery WHERE used=0) FROM account"
        ).fetchone(), strict=True))


def enable(client):
    page = post(client, "begin", current=CREDS["password"])
    assert "data:image/png;base64," in page.text
    secret = re.search('<code id="secret"[^>]*>([^<]+)', page.text)[1]
    with sqlite3.connect(client.app.state.folder / "config.db") as conn:
        assert secret.encode() not in conn.execute("SELECT pending FROM account").fetchone()[0]
    # Use the preceding step to leave the current one available for login.
    code = pyotp.TOTP(secret).at(time.time() - 30)
    page = post(client, "confirm", code=code)
    codes = re.search('<pre id="codes"[^>]*>([^<]+)', page.text)[1].splitlines()
    assert len(set(codes)) == 10
    assert codes[0] not in client.get("/").text
    return secret, codes


@contextmanager
def temporary_cookie(panel, value):
    original = panel.cookies["voz"]
    panel.cookies.set("voz", value, domain="testserver.local", path="/")
    try:
        yield
    finally:
        panel.cookies.set("voz", original, domain="testserver.local", path="/")


def test_window_and_replay():
    secret = pyotp.random_base32()
    for step in (99, 100, 101):
        code = pyotp.TOTP(secret).at(30 * step)
        assert twofa.step_for(secret, code, -1, 3000) == step
        assert twofa.step_for(secret, code, step, 3000) is None
    assert twofa.step_for(secret, pyotp.TOTP(secret).at(3060), -1, 3000) is None


def test_factor_flow(panel):
    previous = panel.cookies["voz"]
    secret, codes = enable(panel)
    with temporary_cookie(panel, previous):
        assert panel.get("/api/version").status_code == 401
    post(panel, "logout")
    login = post(panel, "login", **CREDS)
    assert "Max-Age=300" in login.history[0].headers["set-cookie"]
    pending = panel.cookies["voz"]
    for path in ("version", "history", "logs", "audit", "avatar"):
        assert panel.get("/api/" + path).status_code == 401
    assert post(panel, "save").status_code == 403
    assert panel.post("/verify", data={"code": codes[0]}).status_code == 403
    code = pyotp.TOTP(secret).now()
    assert "Actividad de voz" in post(panel, "verify", code=code, trust="on").text
    with temporary_cookie(panel, pending):
        assert "Actividad de voz" not in post(panel, "verify", code=codes[1]).text
    post(panel, "logout")
    assert "Actividad de voz" in post(panel, "login", **CREDS).text
    post(panel, "revoke")
    post(panel, "logout")
    post(panel, "login", **CREDS)
    assert "Verifica tu identidad" in post(panel, "verify", code=code).text
    assert "Actividad de voz" in post(panel, "verify", code=codes[0]).text
    post(panel, "logout")
    post(panel, "login", **CREDS)
    assert twofa.INVALID in post(panel, "verify", code=codes[0]).text
    post(panel, "verify", code=codes[1])
    assert account(panel)["remaining"] == 8
    for value in (secret, *codes, CREDS["password"]):
        assert value not in panel.get("/api/audit").text
        assert value not in panel.get("/api/logs").text
        assert value.encode() not in (panel.app.state.folder / "config.db").read_bytes()
    post(panel, "disable", current=CREDS["password"], code=codes[2])
    assert not account(panel)["enabled"]


def test_regenerate_policy_cli(panel, monkeypatch):
    secret, codes = enable(panel)
    post(panel, "require", current=CREDS["password"], required="on")
    post(panel, "disable", current=CREDS["password"], code=codes[0])
    assert account(panel)["enabled"]
    page = post(panel, "regenerate", current=CREDS["password"], code=pyotp.TOTP(secret).now())
    assert 'id="codes"' in page.text
    post(panel, "logout")
    post(panel, "login", **CREDS)
    assert twofa.INVALID in post(panel, "verify", code=codes[0]).text
    monkeypatch.setattr("sys.argv", ["cli", "disable-2fa", "admin"])
    cli.main()
    assert "Actividad de voz" in post(panel, "login", **CREDS).text
    assert account(panel)["remaining"] == 0


def test_limits_and_expiry(panel):
    secret, _ = enable(panel)
    post(panel, "logout")
    post(panel, "login", **CREDS)
    for _ in range(5):
        assert twofa.INVALID in post(panel, "verify", code="wrong").text
    assert twofa.INVALID in post(panel, "verify", code=pyotp.TOTP(secret).now()).text
    attempts = panel.app.state.factors
    assert attempts.blocked(["user:admin"])
    assert attempts.blocked(["ip:testclient"])
    attempts.fail(["user:admin"])
    assert attempts.failures["user:admin"][1] > attempts.failures["ip:testclient"][1]
    attempts.failures.clear()
    with sqlite3.connect(panel.app.state.folder / "config.db") as conn:
        conn.execute("UPDATE challenges SET expires=0")
    assert twofa.INVALID in post(panel, "verify", code=pyotp.TOTP(secret).now()).text


def test_history_profile_and_settings(panel):
    api = "/api/history"
    assert panel.get(api).headers["x-frame-options"] == "DENY"
    assert panel.post("/profile").status_code == 415
    post(panel, "profile", avatar="invalid")
    assert panel.get("/api/avatar").status_code == 404
    raw = BytesIO()
    Image.new("RGB", (240, 260)).save(raw, "JPEG")
    post(panel, "profile", display="Ada", avatar=base64.b64encode(raw.getvalue()).decode())
    avatar = Image.open(BytesIO(panel.get("/api/avatar").content))
    assert avatar.format == "PNG" and avatar.size == (160, 160)
    post(panel, "save", group="connections", telegram_token="1234:sample", chat="-1")
    post(panel, "save", group="events", cooldown=5, join="on", ignored_guilds="97")
    assert panel.app.state.db.config["telegram_token"] == "1234:sample"
    assert panel.app.state.db.config["ignored_guilds"] == ["97"]
    with sqlite3.connect(panel.app.state.folder / "config.db") as conn:
        conn.executemany("INSERT INTO history(event,actor,message) VALUES ('join','Ada',?)",
                         [("=1+1",)] * 21)
    assert panel.get(api + "?page=2&user=ada").json()["rows"][0][2] == "Ada"
    assert panel.get(api + "?event=move").json()["total"] == 0
    data = panel.get(api + "?export=true").content.decode("utf-8-sig")
    assert list(csv.reader(StringIO(data)))[1][-1] == "'=1+1"
    assert "1234:sample" not in panel.get("/api/audit").text
    assert "unsafe-inline" not in panel.get("/").headers["content-security-policy"]


def test_avatar_rejects_bad_inputs():
    for value in (b"<svg/>", b"x" * 1048577):
        with pytest.raises(ValueError):
            security.avatar(base64.b64encode(value))


def test_preexisting_database_migrates_once(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "")
    cipher, _ = security.keys(tmp_path)
    path = tmp_path / "config.db"
    with sqlite3.connect(path) as conn:
        conn.executescript("""
            CREATE TABLE history(id INTEGER PRIMARY KEY,sent TEXT DEFAULT CURRENT_TIMESTAMP,
                                 event TEXT NOT NULL,message TEXT NOT NULL);
            INSERT INTO history(event,message) VALUES ('join','old');
            CREATE TABLE settings(id INTEGER PRIMARY KEY,body TEXT NOT NULL);
        """)
        token = cipher.encrypt(b"stored").decode()
        conn.execute("INSERT INTO settings VALUES (1,?)", (json.dumps({
            "discord_token": token, "telegram_token": token, "timezone": "UTC",
        }),))
    for _ in range(2):
        db = Database(path, cipher)
        try:
            assert db.config["ignored_guilds"] == []
            assert db.config["discord_token"] == "stored"
            assert db.stats()["join"] == 1
            assert db.history(1)[0][2] == "old"
        finally:
            db.conn.close()


def test_expired_enrollment(panel):
    page = post(panel, "begin", current=CREDS["password"])
    secret = re.search('<code id="secret"[^>]*>([^<]+)', page.text)[1]
    with sqlite3.connect(panel.app.state.folder / "config.db") as conn:
        conn.execute("UPDATE account SET deadline=0")
    assert twofa.INVALID in post(panel, "confirm", code=pyotp.TOTP(secret).now()).text
    assert not account(panel)["enabled"]
