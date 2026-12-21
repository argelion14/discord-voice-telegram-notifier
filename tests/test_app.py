import asyncio
import os
import re
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as Obj
from unittest.mock import AsyncMock, MagicMock, Mock, patch

import discord
from fastapi.testclient import TestClient

from app.bot import VoiceBot, notification
from app.config import EVENTS, initial, parse
from app.main import create_app
from app.telegram import Telegram


class Panel(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        env = patch.dict(os.environ, {
            "DATA_DIR": folder.name, "SECRET_KEY": "", "COOKIE_SECURE": "", "SMOKE_TEST": "",
            "APP_VERSION": "dev", "UPDATE_CHECK_ENABLED": "",
            "ADMIN_USER": "", "ADMIN_PASSWORD": "", "DISCORD_TOKEN": "",
            "TELEGRAM_BOT_TOKEN": "123:initial", "TELEGRAM_CHAT_ID": "-1",
        })
        env.start()
        self.addCleanup(env.stop)
        self.app = create_app()
        self.client = self.enterContext(TestClient(self.app))
        self.creds = {"user": "admin", "password": "una-clave-larga"}

    def post(self, url, **data):
        page = self.client.get("/")
        data["csrf"] = re.search('name="csrf" value="([^"]+)"', page.text)[1]
        return self.client.post(url, data=data)

    def test_panel_uses_pages_logo(self):
        logo = self.client.get("/static/voice.svg")
        self.assertEqual(logo.status_code, 200)
        self.assertEqual(logo.headers["content-type"], "image/svg+xml")
        original = Path(__file__).resolve().parents[1] / "docs/public/voice.svg"
        self.assertEqual(logo.content, original.read_bytes())

        setup = self.client.get("/")
        panel = self.post("/setup", **self.creds)
        login = self.post("/logout")
        for page in (setup, panel, login):
            self.assertRegex(page.text, r'<link rel="icon"[^>]*href="/static/voice\.svg"')
            self.assertIn('<img src="/static/voice.svg"', page.text)

    def test_smoke_without_integrations(self):
        self.post("/setup", **self.creds)
        with patch.dict(os.environ, SMOKE_TEST="1"), patch("app.main.aiohttp.ClientSession") as http:
            smoke = create_app()
            with TestClient(smoke) as client:
                self.client = client
                self.assertEqual(client.get("/health").status_code, 200)
                self.post("/login", **self.creds)
                form = {k: str(v) for k, v in smoke.state.db.config.items() if v}
                form["discord_token"] = "fake"
                self.assertIn("guardada", self.post("/save", **form).text)
                self.assertIsNone(smoke.state.bot.task)
                self.assertIn("Telegram desactivado", self.post("/test").text)
                http.assert_not_called()

    def test_setup_security(self):
        self.assertEqual(self.client.get("/health").json(), {"status": "ok", "version": "dev"})
        page = self.client.get("/")
        self.assertIn("Configuración inicial", page.text)
        self.assertNotIn("123:initial", page.text)
        self.assertIn("httponly", page.headers["set-cookie"].lower())
        self.assertIn("samesite=strict", page.headers["set-cookie"].lower())
        self.assertEqual(self.client.post("/setup", data=self.creds).status_code, 403)
        self.assertEqual(self.post("/test").status_code, 403)
        self.assertIn("Actividad de voz", self.post("/setup", **self.creds).text)
        self.assertIn(b"$argon2id$", (self.app.state.folder / "config.db").read_bytes())
        old = self.client.cookies["voz"]
        new = "otra-clave-larga"
        self.assertIn("actualizada", self.post("/password", current=self.creds["password"], password=new).text)
        self.client.cookies.clear()
        self.client.cookies.set("voz", old, domain="testserver.local", path="/")
        self.assertIn("Iniciar sesión", self.client.get("/").text)
        self.assertIn("Actividad de voz", self.post("/login", user="admin", password=new).text)
        self.post("/logout")
        for _ in range(5):
            self.assertIn("incorrectos", self.post("/login", **self.creds).text)
        self.assertIn("Demasiados", self.post("/login", **self.creds).text)

    def test_admin_from_environment_and_history(self):
        with patch.dict(os.environ, ADMIN_USER="admin", ADMIN_PASSWORD=self.creds["password"]):
            app = create_app()
            with TestClient(app) as client:
                self.assertIn("Iniciar sesión", client.get("/").text)
        self.post("/login", **self.creds)
        response = AsyncMock(status=200)
        response.json.return_value = {"ok": True}
        with patch.object(self.app.state.telegram.session, "post", new_callable=MagicMock) as post:
            post.return_value.__aenter__.return_value = response
            page = self.post("/test")
            self.assertIn("Prueba enviada.", page.text)
            self.assertIn("🔔 Prueba de voz", page.text)

    def test_config(self):
        self.post("/setup", **self.creds)
        state = self.app.state
        form = {k: str(v) for k, v in state.db.config.items() if v}
        form.update(telegram_token="4321:private", discord_token="my-private-token", users="12, 23")
        with patch.object(state.bot, "restart", new_callable=AsyncMock) as restart:
            self.assertIn("guardada", self.post("/save", **form).text)
            self.post("/save", **form)
            restart.assert_awaited_once()
        raw = (state.folder / "config.db").read_bytes()
        for token in ("4321:private", "my-private-token", "123:initial"):
            self.assertNotIn(token.encode(), raw)
        with patch.object(VoiceBot, "run", new_callable=AsyncMock):
            restored = create_app()
            with TestClient(restored):
                self.assertEqual(restored.state.db.config["telegram_token"], "4321:private")
                self.assertEqual(restored.state.db.config["users"], ["12", "23"])
        form["text_move"] = "{user.__class__}"
        with self.assertRaises(ValueError):
            parse(form)

    def test_save_recovers_after_intent_error(self):
        self.post("/setup", **self.creds)
        state = self.app.state
        form = {k: str(v) for k, v in state.db.config.items() if v}
        form["discord_token"] = "fake"
        with patch.object(discord.Client, "start", side_effect=discord.PrivilegedIntentsRequired(None)):
            self.post("/save", **form)
            self.assertTrue(state.bot.task.done())
            self.assertIn("Server Members Intent", state.bot.error)
        with patch.object(discord.Client, "start", new_callable=AsyncMock) as start:
            self.post("/save", **form)
            start.assert_awaited_once_with("fake", reconnect=True)

    def test_safe_startup_errors(self):
        for env, hint in [({"ADMIN_USER": "hidden-name", "ADMIN_PASSWORD": "hidden-pass"}, "ADMIN_PASSWORD"),
                          ({"SECRET_KEY": "hidden-key"}, "SECRET_KEY")]:
            with patch.dict(os.environ, env), self.assertLogs("uvicorn.error") as logs:
                with self.assertRaisesRegex(RuntimeError, hint), TestClient(create_app()):
                    self.fail("Startup should have failed")
                self.assertIn(hint, logs.output[0])
                self.assertNotIn("hidden-", str(logs.output))
        with (
            patch("app.main.Database", side_effect=OSError("sensitive-token")),
            self.assertLogs("uvicorn.error") as logs,
            self.assertRaisesRegex(RuntimeError, "config.db"),
            TestClient(create_app()),
        ):
            self.fail("Startup should have failed")
        self.assertIn("OSError", logs.output[0])
        self.assertNotIn("sensitive-token", str(logs.output))


class Events(unittest.IsolatedAsyncioTestCase):
    async def test_reconnect(self):
        calls = []
        ready = asyncio.Event()

        async def start(client, token, reconnect):
            self.assertTrue(client.intents.members and client.intents.voice_states and client.intents.guilds)
            calls.append(token)
            ready.set()
            await asyncio.Event().wait()

        bot = VoiceBot(Obj(config={}), Mock())
        with patch.object(discord.Client, "start", start):
            for token in ("first", "second"):
                bot.db.config["discord_token"] = token
                ready.clear()
                await bot.restart()
                await asyncio.wait_for(ready.wait(), 2)
            await bot.restart(stop=True)
        self.assertEqual(calls, ["first", "second"])

    async def test_events(self):
        c = initial()
        m = Obj(id=5, display_name="Ana", bot=False, guild=Obj(id=1, name="Club"))
        a, b = Obj(id=2, name="Café"), Obj(id=3, name="Sala")
        self.assertIsNone(notification(c, m, a, a))
        for kind, old, new in zip(EVENTS, (None, a, a), (a, None, b)):
            event, text = notification(c, m, old, new)
            self.assertEqual(event, kind)
            for value in ("Ana", "Club", "Café"):
                self.assertIn(value, text)
            self.assertIsNone(notification({**c, kind: False}, m, old, new))
        self.assertIn("Sala", text)
        for key, value in (("users", "5"), ("guilds", "9"), ("channels", "7"), ("excluded", "2")):
            self.assertIsNone(notification({**c, key: [value]}, m, a, b))
        bot = VoiceBot(Obj(config=c), Mock())
        for _ in range(2):
            await bot.on_voice_state_update(m, Obj(channel=a), Obj(channel=b))
        bot.telegram.enqueue.assert_called_once()

    async def test_retry(self):
        c = dict(initial(), telegram_token="1:fake", chat="-4", silent=True)
        db = Obj(config=c, record=Mock())
        session = MagicMock()
        response = AsyncMock(status=429)
        response.json.return_value = {"parameters": {"retry_after": 3}}
        success = AsyncMock(status=200)
        success.json.return_value = {"ok": True}
        denied = AsyncMock(status=403)
        denied.json.return_value = {"ok": False}
        session.post.return_value.__aenter__.side_effect = [response, success, denied]
        telegram = Telegram(db, session)
        with patch("app.telegram.asyncio.sleep", new_callable=AsyncMock) as sleep, \
                patch("app.telegram.monotonic", return_value=100):
            self.assertTrue(await telegram.send(c, "test", "hola"))
            sleep.assert_awaited_once_with(3)
            self.assertFalse(await telegram.send(c, "test", "error"))
        db.record.assert_called_once_with("test", "hola")
        self.assertIn("403", telegram.error)
        self.assertTrue(session.post.call_args.kwargs["json"]["disable_notification"])

    async def test_shared_rate_limit(self):
        for delays in ([120], [1, 2, 4, 30]):
            c = dict(initial(), telegram_token="1:fake", chat="-4")
            session = MagicMock()
            telegram = Telegram(Obj(config=c, record=Mock()), session)
            responses = []
            for delay in delays:
                response = AsyncMock(status=429)
                response.json.return_value = {"parameters": {"retry_after": delay}}
                responses.append(response)
            success = AsyncMock(status=200)
            success.json.return_value = {"ok": True}
            session.post.return_value.__aenter__.side_effect = [*responses, success]
            with patch("app.telegram.monotonic", return_value=100) as clock:
                async def advance(seconds):
                    clock.return_value += seconds

                with patch("app.telegram.asyncio.sleep", side_effect=advance):
                    self.assertFalse(await telegram.send(c, "join", "primero"))
                    clock.return_value += 5
                    self.assertTrue(await telegram.send(c, "test", "siguiente"))
                    self.assertEqual(clock.return_value, 100 + sum(delays))
