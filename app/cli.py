"""Emergency recovery using local volume access."""
import argparse
import os
from pathlib import Path

from . import security, twofa
from .db import Database


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["disable-2fa"])
    parser.add_argument("user")
    args = parser.parse_args()
    folder = Path(os.getenv("DATA_DIR") or "/data")
    path = folder / "config.db"
    if not path.is_file():
        parser.error("No se encontró la base de datos.")
    db = Database(path, security.keys(folder)[0])
    try:
        admin = db.admin()
        if not admin or admin[0] != args.user:
            parser.error("Usuario desconocido.")
        twofa.disable(db, admin, emergency=True)
        print("2FA y exigencia desactivados. Sesiones y dispositivos revocados.")
    finally:
        db.conn.close()


if __name__ == "__main__":
    main()
