import sqlite3
import os
from datetime import datetime, date

# Resolve DB path relative to this file so it works from any working directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "showroom.db")


def connect() -> sqlite3.Connection:
    """Return a connection with row_factory set for dict-like access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables() -> None:
    """Create all required tables if they don't already exist."""
    conn = connect()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS customers (
            id                  INTEGER PRIMARY KEY AUTOINCREMENT,
            name                TEXT    NOT NULL,
            phone               TEXT    NOT NULL,
            car_name            TEXT    NOT NULL,
            total_price         REAL    NOT NULL,
            advance_payment     REAL    NOT NULL DEFAULT 0,
            installment_amount  REAL    NOT NULL,
            installments_total  INTEGER NOT NULL DEFAULT 1,
            installments_paid   INTEGER NOT NULL DEFAULT 0,
            next_due_date       TEXT,
            created_at          TEXT    DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS payments (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id  INTEGER NOT NULL,
            amount       REAL    NOT NULL,
            due_date     TEXT    NOT NULL,
            paid_date    TEXT,
            status       TEXT    NOT NULL DEFAULT 'Pending',
            notes        TEXT,
            FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE
        );
    """)

    _migrate_schema(conn)
    conn.commit()
    conn.close()


def _migrate_schema(conn: sqlite3.Connection) -> None:
    """Add columns introduced after the initial schema (safe for existing DBs)."""
    customer_columns = {
        row[1] for row in conn.execute("PRAGMA table_info(customers)").fetchall()
    }
    payment_columns = {
        row[1] for row in conn.execute("PRAGMA table_info(payments)").fetchall()
    }

    customer_additions = {
        "installments_total": "INTEGER NOT NULL DEFAULT 1",
        "installments_paid": "INTEGER NOT NULL DEFAULT 0",
        "created_at": "TEXT DEFAULT (datetime('now'))",
    }
    payment_additions = {
        "paid_date": "TEXT",
        "notes": "TEXT",
    }

    for column, definition in customer_additions.items():
        if column not in customer_columns:
            conn.execute(f"ALTER TABLE customers ADD COLUMN {column} {definition}")

    for column, definition in payment_additions.items():
        if column not in payment_columns:
            conn.execute(f"ALTER TABLE payments ADD COLUMN {column} {definition}")


# ─────────────────────────── CUSTOMERS ────────────────────────────────────────

def add_customer(
    name: str,
    phone: str,
    car: str,
    total_price: float,
    advance: float,
    installment: float,
    installments_total: int,
    due_date: str,
) -> int:
    """Insert a new customer and return the new row id."""
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO customers
            (name, phone, car_name, total_price, advance_payment,
             installment_amount, installments_total, next_due_date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (name, phone, car, total_price, advance, installment, installments_total, str(due_date)),
    )
    new_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return new_id


def get_customers() -> list[dict]:
    """Return all customers as a list of dicts."""
    conn = connect()
    rows = conn.execute("SELECT * FROM customers ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_customer_by_id(customer_id: int) -> dict | None:
    """Return a single customer dict or None."""
    conn = connect()
    row = conn.execute(
        "SELECT * FROM customers WHERE id = ?", (customer_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def delete_customer(customer_id: int) -> None:
    """Delete a customer and their payments."""
    conn = connect()
    conn.execute("DELETE FROM payments WHERE customer_id = ?", (customer_id,))
    conn.execute("DELETE FROM customers WHERE id = ?", (customer_id,))
    conn.commit()
    conn.close()


def update_customer(customer_id: int, **fields) -> None:
    """Update arbitrary fields on a customer row."""
    if not fields:
        return
    set_clause = ", ".join(f"{k} = ?" for k in fields)
    values = list(fields.values()) + [customer_id]
    conn = connect()
    conn.execute(f"UPDATE customers SET {set_clause} WHERE id = ?", values)
    conn.commit()
    conn.close()


# ─────────────────────────── PAYMENTS ─────────────────────────────────────────

def add_payment(
    customer_id: int,
    amount: float,
    due_date: str,
    status: str = "Pending",
    notes: str = "",
) -> None:
    """Insert a payment record."""
    conn = connect()
    conn.execute(
        """
        INSERT INTO payments (customer_id, amount, due_date, status, notes)
        VALUES (?, ?, ?, ?, ?)
        """,
        (customer_id, amount, str(due_date), status, notes),
    )
    conn.commit()
    conn.close()


def get_payments(customer_id: int | None = None) -> list[dict]:
    """Return payments, optionally filtered by customer."""
    conn = connect()
    if customer_id is not None:
        rows = conn.execute(
            "SELECT * FROM payments WHERE customer_id = ? ORDER BY due_date",
            (customer_id,),
        ).fetchall()
    else:
        rows = conn.execute(
            """
            SELECT p.*, c.name AS customer_name, c.car_name, c.phone
            FROM payments p
            JOIN customers c ON p.customer_id = c.id
            ORDER BY p.due_date
            """
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def mark_payment_paid(payment_id: int) -> None:
    """Mark a payment as Paid, record today's date, and increment installments_paid."""
    conn = connect()
    # 1. Update the payment row
    conn.execute(
        "UPDATE payments SET status = 'Paid', paid_date = ? WHERE id = ?",
        (str(date.today()), payment_id),
    )
    # 2. Increment the customer's paid counter in the same connection
    row = conn.execute(
        "SELECT customer_id FROM payments WHERE id = ?", (payment_id,)
    ).fetchone()
    if row:
        conn.execute(
            "UPDATE customers SET installments_paid = installments_paid + 1 WHERE id = ?",
            (row["customer_id"],),
        )
    conn.commit()
    conn.close()


def get_overdue_payments() -> list[dict]:
    """Return all pending payments whose due date is in the past."""
    today = str(date.today())
    conn = connect()
    rows = conn.execute(
        """
        SELECT p.*, c.name AS customer_name, c.car_name, c.phone
        FROM payments p
        JOIN customers c ON p.customer_id = c.id
        WHERE p.status = 'Pending' AND p.due_date < ?
        ORDER BY p.due_date
        """,
        (today,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_upcoming_payments(days: int = 30) -> list[dict]:
    """Return pending payments due within the next N days."""
    from datetime import timedelta
    today = date.today()
    future = str(today + timedelta(days=days))
    today_str = str(today)
    conn = connect()
    rows = conn.execute(
        """
        SELECT p.*, c.name AS customer_name, c.car_name, c.phone
        FROM payments p
        JOIN customers c ON p.customer_id = c.id
        WHERE p.status = 'Pending'
          AND p.due_date >= ?
          AND p.due_date <= ?
        ORDER BY p.due_date
        """,
        (today_str, future),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─────────────────────────── STATS ────────────────────────────────────────────

def get_stats() -> dict:
    """Return summary stats for the dashboard."""
    conn = connect()
    total_customers = conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
    total_revenue = conn.execute(
        "SELECT COALESCE(SUM(amount), 0) FROM payments WHERE status = 'Paid'"
    ).fetchone()[0]
    pending_amount = conn.execute(
        "SELECT COALESCE(SUM(amount), 0) FROM payments WHERE status = 'Pending'"
    ).fetchone()[0]
    overdue_count = conn.execute(
        "SELECT COUNT(*) FROM payments WHERE status = 'Pending' AND due_date < date('now')"
    ).fetchone()[0]
    conn.close()
    return {
        "total_customers": total_customers,
        "total_revenue": total_revenue,
        "pending_amount": pending_amount,
        "overdue_count": overdue_count,
    }


# Ensure tables exist whenever the database module is imported (pages or home).
create_tables()