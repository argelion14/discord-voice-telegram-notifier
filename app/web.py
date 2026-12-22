import asyncio
import secrets
from pathlib import Path
from urllib.parse import parse_qsl

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from . import config, security, twofa
from .activity import api, local
from .version import INTERVALS

BASE = Path(__file__).parent
templates = Jinja2Templates(directory=BASE / "templates")
router = APIRouter()
router.include_router(api)


def redirect(request, message="", error=False, tab=""):
    if message:
        request.session["flash"] = [message, error]
    return RedirectResponse("/#" + tab if tab else "/", status_code=303)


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


def render(request, template, **context):
    session = request.session
    return templates.TemplateResponse(request, template, {
        "version": request.app.state.updates.status(),
        "csrf": session.setdefault("csrf", secrets.token_urlsafe(32)),
        "flash": session.pop("flash", None), **context,
    })


@router.get("/")
async def home(request: Request):
    state = request.app.state
    db = state.db
    admin = db.admin()
    if not admin or request.session.get("revision") != admin[2]:
        return render(request, "login.html", setup=not admin,
                      pending=twofa.valid_challenge(db, request.session, admin))
    recent = [(local(db, t), event, msg) for t, event, msg in db.history(10)]
    last = db.conn.execute(
        "SELECT level FROM logs WHERE message IN ('Telegram enviado','Error de Telegram') ORDER BY id DESC LIMIT 1"
    ).fetchone()
    c = db.config
    guilds = set(c["guilds"]) - set(c["ignored_guilds"])
    channels = set(c["channels"]) - set(c["excluded"])
    guild_count = len(guilds) if c["guilds"] else "Todos"
    channel_count = len(channels) if c["channels"] else "Todos"
    if state.bot.connected:
        watched = [g for g in state.bot.client.guilds if str(g.id) not in c["ignored_guilds"]
                   and (not c["guilds"] or str(g.id) in guilds)]
        guild_count = len(watched)
        channel_count = sum(1 for g in watched for ch in [*g.voice_channels, *g.stage_channels]
                            if str(ch.id) not in c["excluded"] and (not c["channels"] or str(ch.id) in channels))
    return render(request, "panel.html", c=c, bot=state.bot, telegram=state.telegram,
                  guild_count=guild_count, channel_count=channel_count,
                  updates=state.updates, intervals=INTERVALS, last=last and last[0],
                  version_flash=request.session.pop("version_flash", None),
                  recent=recent, stats=db.stats(), user=admin[0], account=db.account(),
                  events=config.EVENTS, filters=config.FILTERS,
                  defaults=config.TEMPLATES, variables=config.VARIABLES)


def audit(db, user, event):
    with db.conn:
        db.audit(user, event)


async def auth(request, action, form, ip):
    state = request.app.state
    db = state.db
    admin = db.admin()
    session = request.session
    password = form.get("password", "")
    user = form.get("user", "").strip()
    if action == "cancel":
        with db.conn:
            db.conn.execute("DELETE FROM challenges WHERE nonce=?", (session.get("pending"),))
        session.clear()
        return redirect(request)
    limited = ("setup", "login", "password", "begin", "disable", "regenerate", "require")
    if action in limited and not state.attempts.allow(ip):
        return redirect(request, "Demasiados intentos. Espera cinco minutos.", True)
    if action == "setup" and not admin:
        security.validate(user, password)
        if not db.create(user, await security.digest(password)):
            return redirect(request)
        login(request, 1)
        audit(db, user, "Cuenta creada")
    elif action == "login" and admin:
        if not await security.matches(admin[1], password) or user != admin[0] or db.admin() != admin:
            audit(db, "—", "Acceso rechazado")
            return redirect(request, "Usuario o contraseña incorrectos.", True)
        if db.account()["enabled"] and not twofa.trusted(db, state.signing, request.cookies.get("voz_device", "")):
            twofa.challenge(db, session, admin)
        else:
            login(request, admin[2])
            audit(db, user, "Inicio de sesión")
    elif action in ("setup", "login"):
        raise HTTPException(403)
    else:
        if action == "verify":
            if not twofa.valid_challenge(db, session, admin):
                return redirect(request, twofa.INVALID, True)
        elif not admin or session.get("revision") != admin[2]:
            raise HTTPException(403)
        if action not in ("verify", "confirm", "revoke") and (
            not await security.matches(admin[1], form.get("current", "")) or db.admin() != admin
        ):
            raise ValueError("Contraseña actual incorrecta.")
        if action == "password":
            security.validate(admin[0], password)
            encoded = await security.digest(password)
            with db.conn:
                twofa.invalidate(db, admin)
                db.conn.execute("UPDATE admin SET password=?", (encoded,))
                db.audit(admin[0], "Contraseña actualizada")
            login(request, admin[2] + 1)
        elif action == "begin":
            secret, qr = twofa.begin(db, session, admin[0])
            state.attempts.clear(ip)
            return render(request, "factor.html", secret=secret, qr=qr)
        elif action in ("require", "revoke"):
            with db.conn:
                if action == "require":
                    if not db.account()["enabled"]:
                        raise ValueError("Activa primero el segundo factor.")
                    required = "required" in form
                    db.conn.execute("UPDATE account SET required=?", (required,))
                    db.audit(admin[0], "2FA obligatorio" if required else "2FA opcional")
                else:
                    db.audit(admin[0], "Dispositivos revocados")
                twofa.invalidate(db, admin)
            login(request, admin[2] + 1)
        else:
            keys = ("user:" + admin[0], "ip:" + ip)
            if state.factors.blocked(keys):
                return redirect(request, twofa.INVALID, True)
            owner = session["csrf"] if action == "confirm" else None
            proof = await twofa.proof(db, form.get("code", "").strip(), action != "regenerate", owner)
            if not proof:
                state.factors.fail(keys)
                audit(db, admin[0], "Segundo factor rechazado")
                raise ValueError(twofa.INVALID)
            if action == "verify":
                twofa.finish_login(db, session, admin, proof)
                login(request, admin[2])
                response = redirect(request)
                if "trust" in form:
                    twofa.remember(db, state.signing, response, state.secure)
                state.factors.clear(keys)
                return response
            if action == "disable":
                twofa.disable(db, admin, proof)
            else:
                codes = await twofa.issue(db, admin, proof, owner)
            login(request, admin[2] + 1)
            state.factors.clear(keys)
            if action != "disable":
                state.attempts.clear(ip)
                return render(request, "factor.html", codes=codes)
    state.attempts.clear(ip)
    if action in ("disable", "require", "revoke"):
        return redirect(request, "Seguridad actualizada.", tab="security")
    return redirect(request, "Contraseña actualizada." if action == "password" else "")


@router.post("/{action}")
async def handle(action: str, request: Request):
    if request.headers.get("content-type", "").split(";")[0] != "application/x-www-form-urlencoded":
        raise HTTPException(415)
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > (4200000 if action == "profile" else 131072):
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
    tab = {"test": "connections", "profile": "profile", "password": "password",
           "verify": "", "login": "", "setup": ""}.get(action, "security")
    if action == "save":
        tab = form.get("group", "")
        if tab and tab not in config.GROUPS:
            raise HTTPException(400)
    try:
        if action in {"setup", "login", "cancel", "password", "begin", "confirm",
                      "regenerate", "disable", "verify", "require", "revoke"}:
            async with state.auth_lock:
                return await auth(request, action, form, request.client.host if request.client else "local")
        if not admin or request.session.get("revision") != admin[2]:
            raise HTTPException(403)
        user = admin[0]
        if action == "profile":
            display = form.get("display", "").strip()
            if len(display) > 64:
                raise ValueError("Nombre demasiado largo.")
            image = await asyncio.to_thread(security.avatar, form["avatar"]) if form.get("avatar") else None
            if db.admin() != admin:
                raise HTTPException(403)
            with db.conn:
                db.conn.execute("UPDATE account SET display=?", (display,))
                if image or "remove" in form:
                    db.conn.execute("UPDATE account SET avatar=?", (image,))
                db.audit(user, "Perfil actualizado" + (" · avatar" if image or "remove" in form else ""))
            return redirect(request, "Perfil actualizado.", tab=tab)
        if action == "logout":
            audit(db, user, "Cierre de sesión")
            request.session.clear()
            return redirect(request)
        if action == "save":
            updated = config.merge(db.config, form)
            changes = [k for k in updated if updated[k] != db.config.get(k)]
            db.save(updated)
            if changes:
                audit(db, user, "Configuración · " + ", ".join(changes))
            task = state.bot.task
            if "discord_token" in changes or (updated["discord_token"] and task is not None and task.done()):
                await state.bot.restart()
            return redirect(request, "Configuración guardada.", tab=tab)
        elif action == "updates":
            if not state.updates.locked:
                hours = form.get("hours", "")
                if hours not in {str(n) for n in INTERVALS}:
                    raise HTTPException(400, "Intervalo no válido.")
                state.updates.configure("enabled" in form, int(hours), "notify" in form)
                audit(db, user, "Actualizaciones · comprobación, intervalo y avisos")
                return redirect(request, "Preferencias guardadas.", tab="settings")
            return RedirectResponse("/#about", status_code=303)
        elif action == "check-version":
            error = await state.updates.check(manual=True)
            request.session["version_flash"] = error or "Comprobación completada."
            return RedirectResponse("/#about", status_code=303)
        elif action == "test":
            ok = await state.telegram.send(db.config, "test", "🔔 Prueba de voz · " + config.local_time(db.config))
            return redirect(request, "Prueba enviada." if ok else state.telegram.error or "Destino modificado.", not ok, tab)
        else:
            raise HTTPException(404)
    except ValueError as exc:
        return redirect(request, str(exc), True, tab)
