import asyncio
import logging
import os
from contextlib import asynccontextmanager, contextmanager
from pathlib import Path

import aiohttp
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from . import security
from .bot import VoiceBot
from .db import Database
from .telegram import Telegram
from .version import Updates
from .web import BASE, router

# Avoid library diagnostics containing request URLs, headers or payloads.
for name in ("discord", "aiohttp", "asyncio", "uvicorn.access"):
    logger = logging.getLogger(name)
    logger.handlers = [logging.NullHandler()]
    logger.propagate = False


def safe_diagnostic(record):
    # Uvicorn receives ASGI lifespan tracebacks as preformatted strings.
    return not record.exc_info and "Traceback (most recent call last)" not in record.getMessage()


startup_log = logging.getLogger("uvicorn.error")
startup_log.addFilter(safe_diagnostic)


@contextmanager
def startup_step(hint):
    try:
        yield
    except Exception as exc:  # noqa: BLE001 - sanitize every failure at this startup boundary
        # Never pass exception text, configuration values or request data to logs.
        explanation = f"Error de arranque ({type(exc).__name__}). {hint}"
        startup_log.error(explanation)
        raise RuntimeError(explanation) from None


@asynccontextmanager
async def lifespan(app):
    state = app.state
    with startup_step("Revisa config.db, los permisos del volumen y la clave de cifrado original."):
        state.db = Database(state.folder / "config.db", state.cipher)
    try:
        with startup_step("Revisa ADMIN_USER (1–64 caracteres) y ADMIN_PASSWORD (12–256), o deja ambos vacíos."):
            if not state.db.admin():
                user = os.getenv("ADMIN_USER", "").strip()
                password = os.getenv("ADMIN_PASSWORD", "")
                if user or password:
                    security.validate(user, password)
                    state.db.create(user, await security.digest(password))
        state.attempts = security.Attempts()
        state.factors = security.FactorAttempts()
        state.auth_lock = asyncio.Lock()
        state.db.log("INFO", "Panel iniciado")
        if os.getenv("SMOKE_TEST") == "1":
            state.telegram = Telegram(state.db, None)
            state.bot = VoiceBot(state.db, state.telegram)
            state.updates = Updates(state.db, state.telegram)
            yield
            return
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session:
            state.telegram = Telegram(state.db, session)
            state.bot = VoiceBot(state.db, state.telegram)
            state.updates = Updates(state.db, state.telegram, getattr(state, "update_transport", None))
            worker = asyncio.create_task(state.telegram.run())
            monitor = asyncio.create_task(state.updates.run())
            try:
                await state.bot.restart()
                yield
            finally:
                worker.cancel()
                monitor.cancel()
                await asyncio.gather(worker, monitor, return_exceptions=True)
                await state.bot.restart(stop=True)
    finally:
        state.db.conn.close()


def create_app():
    os.umask(0o077)
    app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
    folder = Path(os.getenv("DATA_DIR") or "/data")
    with startup_step("Revisa los permisos de DATA_DIR y la clave Fernet de SECRET_KEY o secret.key."):
        folder.mkdir(parents=True, exist_ok=True)
        app.state.folder = folder
        app.state.cipher, signing = security.keys(folder)
    app.state.signing = signing
    app.state.secure = os.getenv("COOKIE_SECURE", "").lower() in ("1", "true")

    app.add_middleware(
        SessionMiddleware, secret_key=signing, session_cookie="voz", max_age=28800,
        same_site="strict", https_only=app.state.secure,
    )

    @app.middleware("http")
    async def headers(request, call_next):
        response = await call_next(request)
        if request.scope.get("session", {}).get("pending"):
            # SQLite also checks the absolute deadline, even if a cookie is replayed.
            response.raw_headers[:] = [
                (key, value.replace(b"Max-Age=28800", b"Max-Age=300"))
                if key == b"set-cookie" and value.startswith(b"voz=") else (key, value)
                for key, value in response.raw_headers
            ]
        response.headers.update({
            "Cache-Control": "no-store",
            "Content-Security-Policy": "default-src 'self'; img-src 'self' data:; frame-ancestors 'none'; "
                                       "base-uri 'none'; form-action 'self'; object-src 'none'",
            "Referrer-Policy": "no-referrer", "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
        })
        return response

    app.mount("/static", StaticFiles(directory=BASE / "static"))
    app.include_router(router)
    return app
