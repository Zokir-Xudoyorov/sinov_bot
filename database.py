import sqlite3
from datetime import datetime

DB_NAME = "exchange.db"


def init_db() -> None:
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                telegram_id INTEGER PRIMARY KEY,
                full_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                registered_at TEXT NOT NULL
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS exchanges (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER NOT NULL,
                currency TEXT NOT NULL,
                direction TEXT NOT NULL,
                input_amount REAL NOT NULL,
                output_amount REAL NOT NULL,
                rate REAL NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (telegram_id) REFERENCES users (telegram_id)
            )
        """)
        conn.commit()


def get_user(telegram_id: int):
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT telegram_id, full_name, phone, registered_at FROM users WHERE telegram_id = ?",
            (telegram_id,),
        )
        return cursor.fetchone()


def add_user(telegram_id: int, full_name: str, phone: str) -> None:
    now = datetime.now().strftime("%d.%m.%Y %H:%M")
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT OR REPLACE INTO users (telegram_id, full_name, phone, registered_at)
            VALUES (?, ?, ?, ?)
            """,
            (telegram_id, full_name, phone, now),
        )
        conn.commit()


def update_user_name(telegram_id: int, full_name: str) -> None:
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            "UPDATE users SET full_name = ? WHERE telegram_id = ?",
            (full_name, telegram_id),
        )
        conn.commit()


def update_user_phone(telegram_id: int, phone: str) -> None:
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            "UPDATE users SET phone = ? WHERE telegram_id = ?",
            (phone, telegram_id),
        )
        conn.commit()


def add_exchange(
    telegram_id: int,
    currency: str,
    direction: str,
    input_amount: float,
    output_amount: float,
    rate: float,
) -> None:
    now = datetime.now().strftime("%d.%m.%Y %H:%M")
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO exchanges (
                telegram_id, currency, direction,
                input_amount, output_amount, rate, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (telegram_id, currency, direction, input_amount, output_amount, rate, now),
        )
        conn.commit()


def _period_pattern(period: str) -> str | None:
    now = datetime.now()
    if period == "today":
        return now.strftime("%d.%m.%Y") + "%"
    if period == "month":
        return "__." + now.strftime("%m.%Y") + "%"
    return None


def get_user_exchanges(
    telegram_id: int, period: str = "all", limit: int | None = 20
):
    pattern = _period_pattern(period)
    query = """
        SELECT currency, direction, input_amount, output_amount, rate, created_at
        FROM exchanges
        WHERE telegram_id = ?
    """
    params: list = [telegram_id]

    if pattern:
        query += " AND created_at LIKE ?"
        params.append(pattern)

    query += " ORDER BY id DESC"
    if limit is not None:
        query += " LIMIT ?"
        params.append(limit)

    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        return cursor.fetchall()


def calculate_currency_totals(rows) -> dict:
    """Har bir valyuta bo'yicha sotib olingan, sotilgan va jami hajmni hisoblaydi."""
    totals = {
        "USD": {"bought": 0.0, "sold": 0.0, "total": 0.0},
        "EUR": {"bought": 0.0, "sold": 0.0, "total": 0.0},
        "RUB": {"bought": 0.0, "sold": 0.0, "total": 0.0},
    }
    for row in rows:
        curr, direction, inp, out = row[0], row[1], row[2], row[3]
        if curr not in totals:
            totals[curr] = {"bought": 0.0, "sold": 0.0, "total": 0.0}
        if direction.startswith("UZS"):
            totals[curr]["bought"] += out
            totals[curr]["total"] += out
        else:
            totals[curr]["sold"] += inp
            totals[curr]["total"] += inp
    return totals


# --- Admin funksiyalari ---
def get_admin_stats() -> dict:
    today_pattern = _period_pattern("today")
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        users_count = cursor.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        total_exchanges = cursor.execute("SELECT COUNT(*) FROM exchanges").fetchone()[0]
        today_exchanges = cursor.execute(
            "SELECT COUNT(*) FROM exchanges WHERE created_at LIKE ?",
            (today_pattern,),
        ).fetchone()[0]
        all_rows = cursor.execute(
            "SELECT currency, direction, input_amount, output_amount FROM exchanges"
        ).fetchall()

    return {
        "users_count": users_count,
        "total_exchanges": total_exchanges,
        "today_exchanges": today_exchanges,
        "totals": calculate_currency_totals(all_rows),
    }


def get_all_users(limit: int = 50):
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT telegram_id, full_name, phone, registered_at
            FROM users
            ORDER BY registered_at DESC
            LIMIT ?
            """,
            (limit,),
        )
        return cursor.fetchall()


def get_all_exchanges_for_admin():
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT e.currency, e.direction, e.input_amount, e.output_amount,
                   e.rate, e.created_at, u.full_name, u.phone
            FROM exchanges e
            LEFT JOIN users u ON e.telegram_id = u.telegram_id
            ORDER BY e.id DESC
            """
        )
        return cursor.fetchall()