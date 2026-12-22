"""Read-only, authenticated activity views."""
import csv
from datetime import UTC, datetime
from io import StringIO
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException, Request, Response

from . import config


async def authorized(request: Request):
    db = request.app.state.db
    admin = db.admin()
    if not admin or request.session.get("revision") != admin[2]:
        raise HTTPException(401, "Inicia sesión.")
    return db


api = APIRouter(prefix="/api")
authorized_db = Depends(authorized)


@api.get("/avatar")
async def avatar(db=authorized_db):
    data = db.conn.execute("SELECT avatar FROM account").fetchone()[0]
    if not data:
        raise HTTPException(404)
    return Response(data, media_type="image/png")


def local(db, sent):
    return datetime.fromisoformat(sent).replace(tzinfo=UTC).astimezone(
        ZoneInfo(db.config["timezone"])).strftime("%Y-%m-%d %H:%M:%S")


def page_of(rows, page):
    page = max(1, min(page, (len(rows) + 19) // 20))
    return {"rows": rows[(page - 1)*20:page*20], "total": len(rows), "page": page}


@api.get("/logs")
async def logs(level: str = "", page: int = 1, db=authorized_db):
    rows = db.conn.execute(
        "SELECT at,level,message FROM logs WHERE ?='' OR level=? ORDER BY id DESC", (level, level))
    return page_of([(local(db, t), level, msg) for t, level, msg in rows], page)


@api.get("/audit")
async def audit(page: int = 1, db=authorized_db):
    rows = db.conn.execute("SELECT at,actor,action FROM audit ORDER BY id DESC")
    return page_of([(local(db, t), actor, msg) for t, actor, msg in rows], page)


@api.get("/history")
async def history(event: str = "", user: str = "", date: str = "", page: int = 1,
                  export: bool = False, db=authorized_db):
    rows = []
    for sent, kind, actor, message in db.conn.execute(
        "SELECT sent,event,actor,message FROM history WHERE ?='' OR event=? ORDER BY id DESC", (event, event)
    ):
        stamp = local(db, sent)
        if date and stamp[:10] != date:
            continue
        if user.casefold() in (actor or message).casefold():
            rows.append([stamp, config.EVENTS.get(kind, kind), actor, message])
    if not export:
        return page_of(rows, page)
    out = StringIO()
    writer = csv.writer(out, quoting=csv.QUOTE_ALL)
    writer.writerow(["Fecha", "Evento", "Usuario", "Mensaje"])
    for row in rows:
        writer.writerow(["'" + s if s.lstrip().startswith(("=", "+", "-", "@")) else s for s in row])
    return Response(out.getvalue().encode("utf-8-sig"), media_type="text/csv",
                    headers={"Content-Disposition": "attachment; filename=voz.csv"})
