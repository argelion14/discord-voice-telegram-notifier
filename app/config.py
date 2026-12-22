import os
import re
from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

EVENTS = {"join": "Entrada", "leave": "Salida", "move": "Traslado"}
TEMPLATES = {
    "join": "🟢 {user} entró en {channel} · {guild} · {time}",
    "leave": "🔴 {user} salió de {channel} · {guild} · {time}",
    "move": "🔀 {user} pasó de {from_channel} a {to_channel} · {guild} · {time}",
}
FILTERS = {
    "guilds": "Servidores vigilados",
    "ignored_guilds": "Servidores ignorados",
    "channels": "Canales vigilados",
    "excluded": "Canales ignorados",
    "users": "Usuarios ignorados",
}
FLAGS = [*EVENTS, "ignore_bots", "silent"]
TOKENS = ("discord_token", "telegram_token")
VARIABLES = ("user", "channel", "from_channel", "to_channel", "guild", "time")
SLOT = re.compile(r"\{(" + "|".join(VARIABLES) + r")\}")


def initial():
    return {
        "discord_token": os.getenv("DISCORD_TOKEN", "").strip(),
        "telegram_token": os.getenv("TELEGRAM_BOT_TOKEN", "").strip(),
        "chat": os.getenv("TELEGRAM_CHAT_ID", "").strip(),
        "timezone": "Europe/Madrid", "format": "%H:%M:%S", "cooldown": 10,
        "ignore_bots": True, "silent": False,
        **dict.fromkeys(EVENTS, True),
        **{k: [] for k in FILTERS},
        **{f"text_{k}": v for k, v in TEMPLATES.items()},
    }


def parse(form):
    c = {k: form.get(k, "").strip() for k in (*TOKENS, "chat", "timezone", "format")}
    if any(len(c[k]) > 512 or re.search(r"\s", c[k]) for k in TOKENS):
        raise ValueError("Revisa los tokens. No pueden contener espacios.")
    if c["telegram_token"] and not re.fullmatch(r"[0-9]+:[\w-]+", c["telegram_token"], re.ASCII):
        raise ValueError("El token de Telegram debe tener el formato número:clave.")
    if c["chat"] and not re.fullmatch(r"-?[1-9][0-9]{0,19}", c["chat"]):
        raise ValueError("El ID del chat debe ser un número entero distinto de cero.")
    try:
        ZoneInfo(c["timezone"])
    except (ValueError, ZoneInfoNotFoundError, OSError):
        raise ValueError("Zona horaria desconocida.") from None
    if not re.fullmatch(r"(?:[^%]|%[aAbBdHIjmMpSUwWxXyYZzf%]){1,64}", c["format"]):
        raise ValueError("Formato de hora no válido. Prueba %H:%M:%S.")
    seconds = form.get("cooldown", "")
    if not re.fullmatch("[0-9]{1,5}", seconds) or int(seconds) > 86400:
        raise ValueError("El intervalo debe estar entre 0 y 86400 segundos.")
    c["cooldown"] = int(seconds)
    c.update({k: k in form for k in FLAGS})
    for key, label in FILTERS.items():
        ids = form.get(key, "").replace(",", " ").split()
        if any(not re.fullmatch("[1-9][0-9]{0,19}", i) for i in ids):
            raise ValueError(f"{label} admite únicamente IDs numéricos.")
        c[key] = list(dict.fromkeys(ids))
    for key in EVENTS:
        template = form.get("text_" + key, "").strip()
        if not 1 <= len(template) <= 2000 or re.search("[{}]", SLOT.sub("", template)):
            raise ValueError("Revisa las variables y la longitud de las plantillas (1–2000).")
        c["text_" + key] = template
    return c


def local_time(c):
    return datetime.now(ZoneInfo(c["timezone"])).strftime(c["format"])


GROUPS = {
    "connections": (*TOKENS, "chat"),
    "events": (*EVENTS, *FILTERS, "ignore_bots", "cooldown"),
    "templates": tuple("text_" + k for k in EVENTS),
    "settings": ("timezone", "format", "silent"),
}


def merge(current, form):
    group = form.get("group")
    if not group:
        return parse(form)
    if group not in GROUPS:
        raise ValueError("Sección desconocida.")
    fields = {k: ", ".join(v) if isinstance(v, list) else str(v)
              for k, v in current.items() if k not in FLAGS or v}
    for key in GROUPS[group]:
        fields.pop(key, None)
        if key in form:
            fields[key] = form[key]
    return {**current, **parse(fields)}
