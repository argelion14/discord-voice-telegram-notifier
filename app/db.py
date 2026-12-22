import json
import sqlite3
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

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
        self.migrate()
        row = self.conn.execute("SELECT body FROM settings").fetchone()
        if row:
            self.config = {"ignored_guilds": [], **json.loads(row[0])}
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

    def migrate(self):
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS account (
                id INTEGER PRIMARY KEY CHECK(id=1), display TEXT DEFAULT '', avatar BLOB,
                secret BLOB, enabled TEXT, last_step INTEGER DEFAULT -1,
                required INTEGER DEFAULT 0, pending BLOB, deadline INTEGER, owner TEXT);
            INSERT OR IGNORE INTO account(id) VALUES(1);
            CREATE TABLE IF NOT EXISTS recovery (hash TEXT PRIMARY KEY, used INTEGER DEFAULT 0);
            CREATE TABLE IF NOT EXISTS devices (digest TEXT PRIMARY KEY, expires INTEGER);
            CREATE TABLE IF NOT EXISTS challenges (nonce TEXT PRIMARY KEY, expires INTEGER);
            CREATE TABLE IF NOT EXISTS audit (id INTEGER PRIMARY KEY, at TEXT DEFAULT CURRENT_TIMESTAMP,
                actor TEXT, action TEXT);
            CREATE TABLE IF NOT EXISTS logs (id INTEGER PRIMARY KEY, at TEXT DEFAULT CURRENT_TIMESTAMP,
                level TEXT, message TEXT);
            CREATE TABLE IF NOT EXISTS deliveries (sent TEXT, event TEXT);
            CREATE INDEX IF NOT EXISTS deliveries_sent ON deliveries(sent);
        """)
        if "actor" not in {r[1] for r in self.conn.execute("PRAGMA table_info(history)")}:
            with self.conn:
                self.conn.execute("BEGIN")
                self.conn.execute("ALTER TABLE history ADD COLUMN actor TEXT DEFAULT ''")
                self.conn.execute("INSERT INTO deliveries SELECT sent,event FROM history")

    def account(self):
        cursor = self.conn.execute("""
            SELECT display,avatar IS NOT NULL AS avatar,enabled,required,
            (SELECT count(*) FROM recovery WHERE used=0) AS remaining,
            (SELECT count(*) FROM devices WHERE expires>unixepoch()) AS devices FROM account""")
        return dict(zip((col[0] for col in cursor.description), cursor.fetchone()))

    def audit(self, actor, action):
        self.conn.execute("INSERT INTO audit(actor,action) VALUES (?,?)", (actor, action))
        self.conn.execute("DELETE FROM audit WHERE id <= (SELECT max(id)-2000 FROM audit)")

    def log(self, level, message):
        with self.conn:
            self.conn.execute("INSERT INTO logs(level,message) VALUES (?,?)", (level, message))
            self.conn.execute("DELETE FROM logs WHERE id <= (SELECT max(id)-500 FROM logs)")

    def stats(self):
        now = datetime.now(ZoneInfo(self.config["timezone"]))
        midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
        today = midnight.astimezone(UTC).strftime("%Y-%m-%d %H:%M:%S")
        since = (now.astimezone(UTC) - timedelta(hours=24)).strftime("%Y-%m-%d %H:%M:%S")
        counts = dict(self.conn.execute(
            "SELECT event,count(*) FROM deliveries WHERE sent>=? GROUP BY event", (since,)
        ))
        counts["today"] = self.conn.execute(
            "SELECT count(*) FROM deliveries WHERE sent>=?", (today,)
        ).fetchone()[0]
        return counts

    def record(self, event, message, actor=""):
        with self.conn:
            self.conn.execute("INSERT INTO history(event,message,actor) VALUES (?,?,?)", (event, message, actor))
            self.conn.execute("INSERT INTO deliveries VALUES (CURRENT_TIMESTAMP,?)", (event,))
            self.conn.execute("DELETE FROM deliveries WHERE sent < datetime('now','-2 days')")
            self.conn.execute("DELETE FROM history WHERE id <= (SELECT max(id)-500 FROM history)")

    def history(self, limit):
        return self.conn.execute(
            "SELECT sent,event,message FROM history ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
