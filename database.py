import sqlite3
from datetime import datetime, timezone

DB_PATH = "bot_data.sqlite3"

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL")
    return conn

def init_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                full_name TEXT,
                joined_at TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS draws (
                period TEXT PRIMARY KEY,
                numbers TEXT NOT NULL,
                total INTEGER NOT NULL,
                draw_time TEXT
            )
        """)

def register_user(user_id, username, full_name):
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with connect() as conn:
        conn.execute("""
            INSERT INTO users(user_id, username, full_name, joined_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                username=excluded.username,
                full_name=excluded.full_name
        """, (user_id, username, full_name, now))

def get_user(user_id):
    with connect() as conn:
        return conn.execute(
            "SELECT user_id, username, full_name, joined_at FROM users WHERE user_id=?",
            (user_id,)
        ).fetchone()

def get_user_count():
    with connect() as conn:
        return conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]

def save_draw(period, numbers, total, draw_time):
    numbers_text = ",".join(str(int(n)) for n in numbers)
    with connect() as conn:
        conn.execute("""
            INSERT INTO draws(period, numbers, total, draw_time)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(period) DO UPDATE SET
                numbers=excluded.numbers,
                total=excluded.total,
                draw_time=excluded.draw_time
        """, (str(period), numbers_text, int(total), str(draw_time or "")))

def get_latest_draw():
    with connect() as conn:
        return conn.execute(
            "SELECT period, numbers, total, draw_time FROM draws ORDER BY period DESC LIMIT 1"
        ).fetchone()

def get_draws(limit=10):
    with connect() as conn:
        return conn.execute(
            "SELECT period, numbers, total, draw_time FROM draws ORDER BY period DESC LIMIT ?",
            (int(limit),)
        ).fetchall()

def get_draw_by_period(period):
    with connect() as conn:
        return conn.execute(
            "SELECT period, numbers, total, draw_time FROM draws WHERE period=?",
            (str(period),)
        ).fetchone()
