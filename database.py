import sqlite3
from datetime import datetime, timedelta, timezone

DB_PATH = "bot.db"
TZ = timezone(timedelta(hours=8))

def connect():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c

def init_db():
    with connect() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY, username TEXT, full_name TEXT,
            created_at TEXT NOT NULL
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS draws (
            period TEXT PRIMARY KEY, numbers TEXT NOT NULL,
            source_time TEXT NOT NULL, saved_at TEXT NOT NULL
        )""")

def register_user(user_id, username, full_name):
    with connect() as c:
        c.execute(
            "INSERT OR IGNORE INTO users(user_id, username, full_name, created_at) VALUES(?,?,?,?)",
            (user_id, username, full_name, datetime.now(TZ).isoformat(timespec="seconds"))
        )
        c.execute("UPDATE users SET username=?, full_name=? WHERE user_id=?",
                  (username, full_name, user_id))

def get_user(user_id):
    with connect() as c:
        row = c.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone()
        return dict(row) if row else None

def list_users(limit=100):
    with connect() as c:
        rows = c.execute("SELECT * FROM users ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) for r in rows]

def save_draw(period, numbers, source_time):
    import json
    with connect() as c:
        c.execute(
            "INSERT OR REPLACE INTO draws(period,numbers,source_time,saved_at) VALUES(?,?,?,?)",
            (str(period), json.dumps(numbers), str(source_time),
             datetime.now(TZ).isoformat(timespec="seconds"))
        )

def get_recent_draws(days=3, limit=100):
    import json
    cutoff = (datetime.now(TZ) - timedelta(days=days)).isoformat(timespec="seconds")
    with connect() as c:
        rows = c.execute(
            "SELECT * FROM draws WHERE saved_at>=? ORDER BY saved_at DESC LIMIT ?",
            (cutoff, limit)
        ).fetchall()
        result = []
        for r in rows:
            d = dict(r)
            d["numbers"] = json.loads(d["numbers"])
            result.append(d)
        return result

def get_draw_by_period(period):
    import json
    with connect() as c:
        r = c.execute("SELECT * FROM draws WHERE period=?", (str(period),)).fetchone()
        if not r:
            return None
        d = dict(r)
        d["numbers"] = json.loads(d["numbers"])
        return d
