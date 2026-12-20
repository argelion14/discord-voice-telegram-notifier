import json
import sqlite3

from .config import TOKENS, initial


class Database:
    def __init__(self, path, cipher):
        self.cipher = cipher
        self.conn = sqlite3.connect(path)
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS settings (
                id INTEGER PRIMARY KEY CHECK(id=1), body TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS admin (
                id INTEGER PRIMARY KEY CHECK(id=1), name TEXT NOT NULL,
                password TEXT NOT NULL, revision INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY, sent TEXT DEFAULT CURRENT_TIMESTAMP,
                event TEXT NOT NULL, message TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS updates (
                scope TEXT PRIMARY KEY, body TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS update_notices (
                repo TEXT, version TEXT, PRIMARY KEY(repo, version));
        """)
        row = self.conn.execute("SELECT body FROM settings").fetchone()
        if row:
            self.config = json.loads(row[0])
            for key in TOKENS:
                self.config[key] = cipher.decrypt(self.config[key].encode()).decode()
        else:
            self.save(initial())

    def save(self, config):
        data = config.copy()
        for key in TOKENS:
            data[key] = self.cipher.encrypt(config[key].encode()).decode()
        with self.conn:
            self.conn.execute("REPLACE INTO settings VALUES (1, ?)", (json.dumps(data),))
        self.config = config

    def admin(self):
        return self.conn.execute("SELECT name, password, revision FROM admin").fetchone()

    def updates(self, scope):
        row = self.conn.execute("SELECT body FROM updates WHERE scope=?", (scope,)).fetchone()
        return json.loads(row[0]) if row else {}

    def save_updates(self, scope, data):
        with self.conn:
            self.conn.execute("REPLACE INTO updates VALUES (?, ?)", (scope, json.dumps(data)))

    def notified(self, repo, version):
        return self.conn.execute(
            "SELECT 1 FROM update_notices WHERE repo=? AND version=?", (repo, version)
        ).fetchone() is not None

    def mark_notified(self, repo, version):
        with self.conn:
            self.conn.execute("INSERT OR IGNORE INTO update_notices VALUES (?, ?)", (repo, version))

    def create(self, user, encoded):
        with self.conn:
            return self.conn.execute(
                "INSERT OR IGNORE INTO admin VALUES (1, ?, ?, 1)", (user, encoded)
            ).rowcount

    def change(self, encoded, revision):
        with self.conn:
            return self.conn.execute(
                "UPDATE admin SET password=?, revision=revision+1 WHERE revision=?",
                (encoded, revision),
            ).rowcount

    def record(self, event, message):
        with self.conn:
            self.conn.execute("INSERT INTO history(event,message) VALUES (?,?)", (event, message))
            self.conn.execute("DELETE FROM history WHERE id <= (SELECT max(id)-500 FROM history)")

    def history(self, limit):
        return self.conn.execute(
            "SELECT sent,event,message FROM history ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
