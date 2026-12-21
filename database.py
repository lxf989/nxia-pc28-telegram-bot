import sqlite3
from contextlib import contextmanager
from datetime import datetime

DB_NAME = "bot_data.sqlite3"


@contextmanager
def connect():
    conn = sqlite3.connect(DB_NAME, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 30000")

    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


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
            user_id INTEGER NOT NULL,
            period TEXT NOT NULL,
            bet_type TEXT NOT NULL,
            bet_value TEXT NOT NULL,
            amount INTEGER NOT NULL,
            odds REAL NOT NULL,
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

        conn.execute("""
        CREATE TABLE IF NOT EXISTS point_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            amount INTEGER NOT NULL,
            reason TEXT DEFAULT '',
            created_at TEXT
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

        conn.execute("""
        UPDATE users
        SET username=?, full_name=?
        WHERE user_id=?
        """, (
            username or "",
            full_name or "",
            user_id
        ))


def get_user(user_id):
    with connect() as conn:
        return conn.execute(
            "SELECT * FROM users WHERE user_id=?",
            (user_id,)
        ).fetchone()


def change_points(user_id, amount):
    if not isinstance(amount, int) or amount == 0:
        return False

    with connect() as conn:
        conn.execute("BEGIN IMMEDIATE")

        user = conn.execute(
            "SELECT points FROM users WHERE user_id=?",
            (user_id,)
        ).fetchone()

        if not user:
            return False

        new_points = user["points"] + amount

        if new_points < 0:
            return False

        conn.execute("""
        UPDATE users
        SET points=?
        WHERE user_id=?
        """, (new_points, user_id))

        conn.execute("""
        INSERT INTO point_logs
        (user_id, amount, reason, created_at)
        VALUES (?, ?, ?, ?)
        """, (
            user_id,
            amount,
            "管理员积分调整",
            datetime.now().isoformat()
        ))

        return new_points


def get_all_users():
    with connect() as conn:
        return conn.execute("""
        SELECT * FROM users
        ORDER BY created_at DESC
        """).fetchall()


def get_user_count():
    with connect() as conn:
        return conn.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]


def save_draw(period, n1, n2, n3, draw_time=""):
    total = n1 + n2 + n3

    with connect() as conn:
        conn.execute("""
        INSERT OR IGNORE INTO draws
        (period, n1, n2, n3, total, draw_time)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            str(period),
            n1,
            n2,
            n3,
            total,
            draw_time
        ))


def get_latest_draw():
    with connect() as conn:
        return conn.execute("""
        SELECT * FROM draws
        ORDER BY draw_time DESC, period DESC
        LIMIT 1
        """).fetchone()


def get_draw_history(limit=20):
    with connect() as conn:
        return conn.execute("""
        SELECT * FROM draws
        ORDER BY draw_time DESC, period DESC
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
    if amount <= 0:
        return False

    with connect() as conn:
        conn.execute("BEGIN IMMEDIATE")

        user = conn.execute(
            "SELECT points FROM users WHERE user_id=?",
            (user_id,)
        ).fetchone()

        if not user or user["points"] < amount:
            return False

        cursor = conn.execute("""
        UPDATE users
        SET points=points-?
        WHERE user_id=? AND points>=?
        """, (
            amount,
            user_id,
            amount
        ))

        if cursor.rowcount != 1:
            return False

        conn.execute("""
        INSERT INTO bets (
            user_id,
            period,
            bet_type,
            bet_value,
            amount,
            odds,
            status,
            payout,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, 'pending', 0, ?)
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
        """, (
            user_id,
            limit
        )).fetchall()


def get_pending_bets(period):
    with connect() as conn:
        return conn.execute("""
        SELECT * FROM bets
        WHERE period=? AND status='pending'
        """, (str(period),)).fetchall()