import secrets
from pathlib import Path
from urllib.parse import parse_qsl

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from . import config, security
from .version import INTERVALS

BASE = Path(__file__).parent
templates = Jinja2Templates(directory=BASE / "templates")
router = APIRouter()


def redirect(request, message="", error=False):
    if message:
        request.session["flash"] = [message, error]
    return RedirectResponse("/", status_code=303)


def login(request, revision):
    request.session.clear()
    request.session.update(revision=revision, csrf=secrets.token_urlsafe(32))


@router.get("/health")
async def health(request: Request):
    request.app.state.db.conn.execute("SELECT 1")
    return {"status": "ok", "version": request.app.state.updates.current}


@router.get("/api/version")
async def version(request: Request):
    state = request.app.state
    admin = state.db.admin()
    if not admin or request.session.get("revision") != admin[2]:
        raise HTTPException(401, "Inicia sesión.")
    return JSONResponse(state.updates.status(), headers={"Cache-Control": "no-store"})


@router.get("/")
async def home(request: Request, n: int = 25):
    state = request.app.state
    admin = state.db.admin()
    authenticated = admin and request.session.get("revision") == admin[2]
    context = {
        "version": state.updates.status(),
        "csrf": request.session.setdefault("csrf", secrets.token_urlsafe(32)),
        "flash": request.session.pop("flash", None), "setup": not admin,
    }
    if authenticated:
        n = max(1, min(n, 500))
        context.update(c=state.db.config, bot=state.bot, telegram=state.telegram,
                       updates=state.updates, intervals=INTERVALS,
                       version_flash=request.session.pop("version_flash", None),
                       history=state.db.history(n), n=n, user=admin[0],
                       events=config.EVENTS, filters=config.FILTERS,
                       defaults=config.TEMPLATES, variables=config.VARIABLES)
    response = templates.TemplateResponse(
        request, "panel.html" if authenticated else "login.html", context
    )
    response.headers.update({
        "Cache-Control": "no-store",
        "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'; "
                                   "base-uri 'none'; form-action 'self'; object-src 'none'",
        "Referrer-Policy": "no-referrer",
        "X-Content-Type-Options": "nosniff",
    })
    return response


@router.post("/{action}")
async def handle(action: str, request: Request):
    if request.headers.get("content-type", "").split(";")[0] != "application/x-www-form-urlencoded":
        raise HTTPException(415)
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > 131072:
            raise HTTPException(413)
        body.extend(chunk)
    try:
        form = dict(parse_qsl(body.decode(), keep_blank_values=True, max_num_fields=50))
    except ValueError:
        raise HTTPException(400) from None
    csrf = request.session.get("csrf")
    if not csrf or not secrets.compare_digest(csrf.encode(), form.get("csrf", "").encode()):
        raise HTTPException(403, "Recarga la página para renovar la sesión.")
    state = request.app.state
    db = state.db
    admin = db.admin()
    if action not in ("setup", "login") and (
        not admin or request.session.get("revision") != admin[2]
    ):
        raise HTTPException(403)
    ip = request.client.host if request.client else "local"
    if action in ("setup", "login", "password") and not state.attempts.allow(ip):
        return redirect(request, "Demasiados intentos. Espera cinco minutos.", True)
    password = form.get("password", "")
    user = form.get("user", "").strip()
    try:
        if action == "setup" and not admin:
            security.validate(user, password)
            if not db.create(user, await security.digest(password)):
                return redirect(request)
            login(request, 1)
        elif action == "login" and admin:
            valid = await security.matches(admin[1], password)
            if not valid or user != admin[0]:
                return redirect(request, "Usuario o contraseña incorrectos.", True)
            login(request, admin[2])
        elif action == "password":
            if not await security.matches(admin[1], form.get("current", "")):
                return redirect(request, "Contraseña actual incorrecta.", True)
            security.validate(admin[0], password)
            if not db.change(await security.digest(password), admin[2]):
                return redirect(request)
            login(request, admin[2] + 1)
        elif action == "logout":
            request.session.clear()
            return redirect(request)
        elif action == "save":
            updated = config.parse(form)
            token = updated["discord_token"]
            task = state.bot.task
            changed = token != db.config["discord_token"]
            db.save(updated)
            if changed or (token and task is not None and task.done()):
                await state.bot.restart()
            return redirect(request, "Configuración guardada.")
        elif action == "updates":
            if not state.updates.locked:
                hours = form.get("hours", "")
                if hours not in {str(n) for n in INTERVALS}:
                    raise HTTPException(400, "Intervalo no válido.")
                state.updates.configure("enabled" in form, int(hours), "notify" in form)
                request.session["version_flash"] = "Preferencias guardadas."
            return RedirectResponse("/#about", status_code=303)
        elif action == "check-version":
            error = await state.updates.check(manual=True)
            request.session["version_flash"] = error or "Comprobación completada."
            return RedirectResponse("/#about", status_code=303)
        elif action == "test":
            ok = await state.telegram.send(db.config, "test", "🔔 Prueba de voz · " + config.local_time(db.config))
            return redirect(request, "Prueba enviada." if ok else state.telegram.error or "Destino modificado.", not ok)
        else:
            raise HTTPException(404)
    except ValueError as exc:
        return redirect(request, str(exc), True)
    state.attempts.clear(ip)
    return redirect(request, "Contraseña actualizada." if action == "password" else "")
