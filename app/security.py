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
