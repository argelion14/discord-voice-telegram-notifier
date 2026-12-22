"""Second factor for the single administrator, with atomic replay protection."""
import base64
import hashlib
import re
import secrets
import time
from io import BytesIO

import pyotp
import qrcode
from itsdangerous import BadSignature, URLSafeTimedSerializer

from . import security

MONTH = 30 * 86400
INVALID = "No se pudo verificar el código."


def fingerprint(value):
    return hashlib.sha256(value.encode()).hexdigest()


def signer(key):
    return URLSafeTimedSerializer(key, salt="voz-device-v1")


def trusted(db, key, cookie):
    try:
        device = signer(key).loads(cookie, max_age=MONTH)
    except BadSignature:
        return False
    return bool(db.conn.execute(
        "SELECT 1 FROM devices WHERE digest=? AND expires>unixepoch()", (fingerprint(device),)
    ).fetchone())


def remember(db, key, response, secure):
    device = secrets.token_urlsafe(32)
    with db.conn:
        db.conn.execute("DELETE FROM devices WHERE expires<=unixepoch()")
        db.conn.execute("INSERT INTO devices VALUES (?,unixepoch()+?)", (fingerprint(device), MONTH))
    response.set_cookie("voz_device", signer(key).dumps(device), max_age=MONTH,
                        secure=secure, httponly=True, samesite="strict")


def challenge(db, session, admin):
    nonce = secrets.token_urlsafe(32)
    with db.conn:
        db.conn.execute("DELETE FROM challenges WHERE expires<=unixepoch()")
        db.conn.execute("INSERT INTO challenges VALUES (?,unixepoch()+300)", (nonce,))
    session.clear()
    session.update(pending=nonce, account=admin[0], generation=admin[2], csrf=secrets.token_urlsafe(32))


def valid_challenge(db, session, admin):
    return (admin and session.get("account") == admin[0] and session.get("generation") == admin[2]
            and db.conn.execute("SELECT 1 FROM challenges WHERE nonce=? AND expires>unixepoch()",
                                (session.get("pending"),)).fetchone())


def begin(db, session, user):
    secret = pyotp.random_base32()
    uri = pyotp.TOTP(secret).provisioning_uri(name=user, issuer_name="Voz")
    buffer = BytesIO()
    qrcode.make(uri).save(buffer, format="PNG")
    with db.conn:
        if not db.conn.execute(
            "UPDATE account SET pending=?,deadline=unixepoch()+600,owner=? WHERE enabled IS NULL",
            (db.cipher.encrypt(secret.encode()), fingerprint(session["csrf"])),
        ).rowcount:
            raise ValueError(INVALID)
    return secret, base64.b64encode(buffer.getvalue()).decode()


def step_for(secret, code, last, now=None):
    if not re.fullmatch("[0-9]{6}", code):
        return None
    step = int(time.time() if now is None else now) // 30
    totp = pyotp.TOTP(secret)
    for candidate in (step, step - 1, step + 1):
        if candidate > last and secrets.compare_digest(totp.at(candidate * 30), code):
            return candidate
    return None


async def proof(db, code, recovery=True, owner=None):
    if owner:
        row = db.conn.execute(
            "SELECT pending,-1 FROM account WHERE owner=? AND deadline>unixepoch() AND enabled IS NULL",
            (fingerprint(owner),),
        ).fetchone()
    else:
        row = db.conn.execute("SELECT secret,last_step FROM account WHERE enabled IS NOT NULL").fetchone()
    if not row:
        return None
    step = step_for(db.cipher.decrypt(row[0]).decode(), code, row[1])
    if step is not None:
        return ("step", step)
    if recovery and not owner and re.fullmatch("[a-z0-9]{5}-[a-z0-9]{5}", code.lower()):
        for (encoded,) in db.conn.execute("SELECT hash FROM recovery WHERE used=0").fetchall():
            if await security.matches(encoded, code.lower()):
                return ("recovery", encoded)
    return None


def consume(conn, proof):
    kind, value = proof
    if kind == "step":
        cursor = conn.execute("UPDATE account SET last_step=? WHERE last_step<? AND enabled IS NOT NULL",
                              (value, value))
    else:
        cursor = conn.execute("UPDATE recovery SET used=1 WHERE hash=? AND used=0", (value,))
    if not cursor.rowcount:
        raise ValueError(INVALID)


def finish_login(db, session, admin, proof):
    with db.conn:
        if not db.conn.execute("DELETE FROM challenges WHERE nonce=? AND expires>unixepoch()",
                               (session["pending"],)).rowcount or db.admin() != admin:
            raise ValueError(INVALID)
        consume(db.conn, proof)
        db.audit(admin[0], "Acceso con " + ("TOTP" if proof[0] == "step" else "recuperación"))


def invalidate(db, admin):
    if not db.conn.execute("UPDATE admin SET revision=revision+1 WHERE revision=?", (admin[2],)).rowcount:
        raise ValueError(INVALID)
    db.conn.execute("DELETE FROM devices")
    db.conn.execute("DELETE FROM challenges")
    db.conn.execute("UPDATE account SET pending=NULL,deadline=NULL,owner=NULL")


async def issue(db, admin, proof, owner=None):
    def group():
        return "".join(secrets.choice("abcdefghijkmnpqrstuvwxyz23456789") for _ in range(5))

    codes = [group() + "-" + group() for _ in range(10)]
    hashes = [(await security.digest(code),) for code in codes]
    with db.conn:
        if owner:
            if not db.conn.execute(
                """UPDATE account SET secret=pending,enabled=CURRENT_TIMESTAMP,last_step=?
                   WHERE enabled IS NULL AND deadline>unixepoch() AND owner=?""",
                (proof[1], fingerprint(owner)),
            ).rowcount:
                raise ValueError(INVALID)
        else:
            consume(db.conn, proof)
        invalidate(db, admin)
        db.conn.execute("DELETE FROM recovery")
        db.conn.executemany("INSERT INTO recovery(hash) VALUES (?)", hashes)
        db.audit(admin[0], "2FA activado" if owner else "Códigos regenerados")
    return codes


def disable(db, admin, proof=None, *, emergency=False):
    with db.conn:
        if not emergency:
            if db.account()["required"]:
                raise ValueError("Desmarca primero la exigencia de 2FA.")
            consume(db.conn, proof)
        invalidate(db, admin)
        db.conn.execute("DELETE FROM recovery")
        db.conn.execute("UPDATE account SET secret=NULL,enabled=NULL,required=0,last_step=-1")
        db.audit(admin[0], "2FA desactivado por CLI" if emergency else "2FA desactivado")
