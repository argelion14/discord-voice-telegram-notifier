import asyncio
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

import aiohttp
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from . import security
from .bot import VoiceBot
from .db import Database
from .telegram import Telegram
from .web import BASE, router

# Avoid library diagnostics containing request URLs, headers or payloads.
for name in ("discord", "aiohttp", "asyncio", "uvicorn.error", "uvicorn.access"):
    logger = logging.getLogger(name)
    logger.handlers = [logging.NullHandler()]
    logger.propagate = False


@asynccontextmanager
async def lifespan(app):
    state = app.state
    state.db = Database(state.folder / "config.db", state.cipher)
    try:
        if not state.db.admin():
            user = os.getenv("ADMIN_USER", "").strip()
            password = os.getenv("ADMIN_PASSWORD", "")
            if user or password:
                security.validate(user, password)
                state.db.create(user, await security.digest(password))
        state.attempts = security.Attempts()
        if os.getenv("SMOKE_TEST") == "1":
            state.telegram = Telegram(state.db, None)
            state.bot = VoiceBot(state.db, state.telegram)
            yield
            return
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session:
            state.telegram = Telegram(state.db, session)
            state.bot = VoiceBot(state.db, state.telegram)
            worker = asyncio.create_task(state.telegram.run())
            try:
                await state.bot.restart()
                yield
            finally:
                worker.cancel()
                await asyncio.gather(worker, return_exceptions=True)
                await state.bot.restart(stop=True)
    finally:
        state.db.conn.close()


def create_app():
    os.umask(0o077)
    app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
    folder = Path(os.getenv("DATA_DIR") or "/data")
    folder.mkdir(parents=True, exist_ok=True)
    app.state.folder = folder
    app.state.cipher, signing = security.keys(folder)
    app.add_middleware(
        SessionMiddleware, secret_key=signing, session_cookie="voz", max_age=28800,
        same_site="strict", https_only=os.getenv("COOKIE_SECURE", "").lower() in ("1", "true"),
    )
    app.mount("/static", StaticFiles(directory=BASE / "static"))
    app.include_router(router)
    return app
