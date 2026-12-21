import sqlite3
from datetime import datetime

DB_NAME = "bot_data.sqlite3"


def connect():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with connect() as conn:

        conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT DEFAULT '',
            full_name TEXT DEFAULT '',
            points INTEGER DEFAULT 1000,
            created_at TEXT
        )
        """)

        conn.execute("""
        CREATE TABLE IF NOT EXISTS bets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            period TEXT,
            bet_type TEXT,
            bet_value TEXT,
            amount INTEGER,
            odds REAL,
            status TEXT DEFAULT 'pending',
            payout INTEGER DEFAULT 0,
            created_at TEXT
        )
        """)

        conn.execute("""
        CREATE TABLE IF NOT EXISTS draws (
            period TEXT PRIMARY KEY,
            n1 INTEGER,
            n2 INTEGER,
            n3 INTEGER,
            total INTEGER,
            draw_time TEXT
        )
        """)


def register_user(user_id, username, full_name):

    with connect() as conn:
        conn.execute("""
        INSERT OR IGNORE INTO users
        (user_id, username, full_name, points, created_at)
        VALUES (?, ?, ?, 1000, ?)
        """, (
            user_id,
            username or "",
            full_name or "",
            datetime.now().isoformat()
        ))


def get_user(user_id):

    with connect() as conn:
        return conn.execute(
            "SELECT * FROM users WHERE user_id=?",
            (user_id,)
        ).fetchone()


def change_points(user_id, amount):

    with connect() as conn:
        user = conn.execute(
            "SELECT points FROM users WHERE user_id=?",
            (user_id,)
        ).fetchone()

        if not user:
            return False

        new_points = user["points"] + amount

        if new_points < 0:
            return False

        conn.execute(
            "UPDATE users SET points=? WHERE user_id=?",
            (new_points, user_id)
        )

        return new_points


def get_all_users():

    with connect() as conn:
        return conn.execute(
            "SELECT * FROM users ORDER BY created_at DESC"
        ).fetchall()


def get_user_count():

    with connect() as conn:
        return conn.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]


def save_draw(period, n1, n2, n3, draw_time=""):

    total = n1 + n2 + n3

    with connect() as conn:
        conn.execute("""
        INSERT OR REPLACE INTO draws
        (period, n1, n2, n3, total, draw_time)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            str(period), n1, n2, n3, total, draw_time
        ))


def get_latest_draw():

    with connect() as conn:
        return conn.execute("""
        SELECT * FROM draws
        ORDER BY period DESC
        LIMIT 1
        """).fetchone()


def get_draw_history(limit=20):

    with connect() as conn:
        return conn.execute("""
        SELECT * FROM draws
        ORDER BY period DESC
        LIMIT ?
        """, (limit,)).fetchall()


def create_bet(
    user_id,
    period,
    bet_type,
    bet_value,
    amount,
    odds
):

    with connect() as conn:

        user = conn.execute(
            "SELECT points FROM users WHERE user_id=?",
            (user_id,)
        ).fetchone()

        if not user or user["points"] < amount:
            return False

        conn.execute(
            "UPDATE users SET points=points-? WHERE user_id=?",
            (amount, user_id)
        )

        conn.execute("""
        INSERT INTO bets
        (user_id, period, bet_type, bet_value,
         amount, odds, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            str(period),
            bet_type,
            str(bet_value),
            amount,
            odds,
            datetime.now().isoformat()
        ))

        return True


def get_user_bets(user_id, limit=20):

    with connect() as conn:
        return conn.execute("""
        SELECT * FROM bets
        WHERE user_id=?
        ORDER BY id DESC
        LIMIT ?
        """, (user_id, limit)).fetchall()