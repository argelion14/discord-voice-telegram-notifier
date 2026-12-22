import asyncio
import hashlib
import hmac
import os
import time
from collections import deque

from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from cryptography.fernet import Fernet

hasher = PasswordHasher()
hash_slots = asyncio.Semaphore(2)


def keys(folder):
    key = os.getenv("SECRET_KEY", "").encode()
    if not key:
        path = folder / "secret.key"
        if not path.exists():
            if (folder / "config.db").exists():
                raise RuntimeError("Falta la clave original de la base de datos.")
            with path.open("xb") as file:
                file.write(Fernet.generate_key())
        key = path.read_bytes().strip()
    return Fernet(key), hmac.digest(key, b"panel-session-v1", hashlib.sha256).hex()


def validate(user, password):
    if not 1 <= len(user) <= 64 or not 12 <= len(password) <= 256:
        raise ValueError("Usa un usuario de 1 a 64 caracteres y una contraseña de 12 a 256.")


async def digest(password):
    async with hash_slots:
        return await asyncio.to_thread(hasher.hash, password)


async def matches(encoded, password):
    if len(password) > 256:
        return False
    async with hash_slots:
        try:
            return await asyncio.to_thread(hasher.verify, encoded, password)
        except VerificationError:
            return False


class Attempts:
    def __init__(self):
        self.recent = deque()

    def allow(self, ip):
        now = time.monotonic()
        while self.recent and self.recent[0][0] <= now - 300:
            self.recent.popleft()
        if len(self.recent) >= 50 or sum(addr == ip for _, addr in self.recent) >= 5:
            return False
        self.recent.append((now, ip))
        return True

    def clear(self, ip):
        self.recent = deque(item for item in self.recent if item[1] != ip)


class FactorAttempts:
    """Independent account and address limits. Called under the factor lock."""

    def __init__(self):
        self.failures = {}

    def blocked(self, keys):
        now = time.monotonic()
        self.failures = {k: v for k, v in self.failures.items() if v[1] > now - 900}
        return any(self.failures.get(k, (0, 0))[1] > now for k in keys)

    def fail(self, keys):
        for key in keys:
            count = self.failures.get(key, (0, 0))[0] + 1
            delay = 0 if count < 5 else min(900, 30 * 2 ** min(count - 5, 5))
            self.failures[key] = count, time.monotonic() + delay

    def clear(self, keys):
        for key in keys:
            self.failures.pop(key, None)


def avatar(data):
    import base64
    from io import BytesIO

    from PIL import Image, ImageOps

    try:
        if len(data) > 1398104:
            raise ValueError
        raw = base64.b64decode(data, validate=True)
        if len(raw) > 1024 * 1024:
            raise ValueError
        with Image.open(BytesIO(raw), formats=["PNG", "JPEG", "WEBP"]) as img:
            if img.width * img.height > 12_000_000 or getattr(img, "is_animated", False):
                raise ValueError
            thumb = ImageOps.fit(ImageOps.exif_transpose(img).convert("RGB"), (160, 160))
            thumb.info.clear()
            out = BytesIO()
            thumb.save(out, "PNG")
            return out.getvalue()
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
        raise ValueError("Sube una imagen PNG, JPG o WebP de hasta 1 MB y 12 megapíxeles.") from None
