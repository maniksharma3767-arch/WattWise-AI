"""
database.py — WattWise Database Layer
Handles all SQLite database operations: creation, CRUD, and queries.
"""

import sqlite3
import pandas as pd
import os
from datetime import datetime

# Path to the SQLite database file (supports WATTWISE_DB_PATH env var for Render persistent disk)
DEFAULT_DB_PATH = os.path.join(os.path.dirname(__file__), "data", "wattwise.db")
DB_PATH = os.environ.get("WATTWISE_DB_PATH") or DEFAULT_DB_PATH


def get_connection():
    """Return a connection to the SQLite database."""
    db_dir = os.path.dirname(DB_PATH)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=30.0)
    conn.execute("PRAGMA busy_timeout = 5000")
    conn.row_factory = sqlite3.Row  # Return rows as dict-like objects
    return conn


def initialize_database():
    """Create all tables if they do not already exist."""
    conn = get_connection()
    cursor = conn.cursor()

    # Main consumption records table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS consumption (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            date        TEXT NOT NULL,
            month       TEXT NOT NULL,
            kwh         REAL NOT NULL CHECK(kwh >= 0),
            tariff      REAL NOT NULL CHECK(tariff > 0),
            category    TEXT DEFAULT 'General',
            notes       TEXT DEFAULT '',
            is_sample   INTEGER DEFAULT 0,
            created_at  TEXT DEFAULT (datetime('now'))
        )
    """)

    # Appliance records table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS appliances (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            power_watts REAL NOT NULL CHECK(power_watts > 0),
            quantity    INTEGER NOT NULL DEFAULT 1,
            hours_per_day REAL NOT NULL CHECK(hours_per_day >= 0),
            days_per_month INTEGER NOT NULL DEFAULT 30 CHECK(days_per_month >= 1 AND days_per_month <= 31),
            category    TEXT DEFAULT 'General',
            notes       TEXT DEFAULT '',
            is_sample   INTEGER DEFAULT 0,
            created_at  TEXT DEFAULT (datetime('now'))
        )
    """)

    # Safe migration: add days_per_month column to existing databases if missing
    cursor.execute("PRAGMA table_info(appliances)")
    columns = [col[1] for col in cursor.fetchall()]
    if "days_per_month" not in columns:
        try:
            cursor.execute("ALTER TABLE appliances ADD COLUMN days_per_month INTEGER DEFAULT 30")
        except Exception as e:
            print(f"[DB] Migration note: {e}")

    conn.commit()
    conn.close()


# ─── CONSUMPTION CRUD ────────────────────────────────────────────────────────

def insert_consumption(date: str, kwh: float, tariff: float,
                        category: str = "General", notes: str = "",
                        is_sample: int = 0) -> bool:
    """
    Insert a single consumption record.
    Returns True on success, False on failure (e.g. duplicate).
    """
    try:
        month = pd.to_datetime(date).strftime("%Y-%m")
        conn = get_connection()
        conn.execute(
            """INSERT INTO consumption (date, month, kwh, tariff, category, notes, is_sample)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (date, month, kwh, tariff, category, notes, is_sample)
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"[DB] insert_consumption error: {e}")
        return False


def get_all_consumption(include_sample: bool = True) -> pd.DataFrame:
    """Fetch all consumption records as a DataFrame."""
    conn = get_connection()
    query = "SELECT * FROM consumption ORDER BY date ASC"
    if not include_sample:
        query = "SELECT * FROM consumption WHERE is_sample=0 ORDER BY date ASC"
    df = pd.read_sql_query(query, conn)
    conn.close()
    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])
    return df


def update_consumption(record_id: int, date: str, kwh: float, tariff: float,
                        category: str, notes: str) -> bool:
    """Update an existing consumption record by ID."""
    try:
        month = pd.to_datetime(date).strftime("%Y-%m")
        conn = get_connection()
        conn.execute(
            """UPDATE consumption
               SET date=?, month=?, kwh=?, tariff=?, category=?, notes=?
               WHERE id=?""",
            (date, month, kwh, tariff, category, notes, record_id)
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"[DB] update_consumption error: {e}")
        return False


def delete_consumption(record_id: int) -> bool:
    """Delete a consumption record by ID."""
    try:
        conn = get_connection()
        conn.execute("DELETE FROM consumption WHERE id=?", (record_id,))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"[DB] delete_consumption error: {e}")
        return False


def delete_all_sample_data() -> bool:
    """Remove all sample/demo records from both tables."""
    try:
        conn = get_connection()
        conn.execute("DELETE FROM consumption WHERE is_sample=1")
        conn.execute("DELETE FROM appliances WHERE is_sample=1")
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"[DB] delete_all_sample_data error: {e}")
        return False


def has_sample_data() -> bool:
    """Return True if any sample records exist."""
    conn = get_connection()
    row = conn.execute(
        "SELECT COUNT(*) as cnt FROM consumption WHERE is_sample=1"
    ).fetchone()
    conn.close()
    return row["cnt"] > 0


# ─── APPLIANCE CRUD ──────────────────────────────────────────────────────────

def insert_appliance(name: str, power_watts: float, quantity: int,
                      hours_per_day: float, days_per_month: int = 30,
                      category: str = "General", notes: str = "",
                      is_sample: int = 0) -> bool:
    """Insert an appliance record."""
    try:
        conn = get_connection()
        conn.execute(
            """INSERT INTO appliances
               (name, power_watts, quantity, hours_per_day, days_per_month, category, notes, is_sample)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (name, power_watts, quantity, hours_per_day, days_per_month, category, notes, is_sample)
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"[DB] insert_appliance error: {e}")
        return False


def update_appliance(record_id: int, name: str, power_watts: float, quantity: int,
                     hours_per_day: float, days_per_month: int = 30,
                     category: str = "General", notes: str = "") -> bool:
    """Update an existing appliance record by ID."""
    try:
        conn = get_connection()
        conn.execute(
            """UPDATE appliances
               SET name=?, power_watts=?, quantity=?, hours_per_day=?, days_per_month=?, category=?, notes=?
               WHERE id=?""",
            (name, power_watts, quantity, hours_per_day, days_per_month, category, notes, record_id)
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"[DB] update_appliance error: {e}")
        return False


def get_all_appliances(include_sample: bool = True) -> pd.DataFrame:
    """Fetch all appliance records as a DataFrame."""
    conn = get_connection()
    query = "SELECT * FROM appliances ORDER BY created_at DESC"
    if not include_sample:
        query = "SELECT * FROM appliances WHERE is_sample=0 ORDER BY created_at DESC"
    df = pd.read_sql_query(query, conn)
    conn.close()
    if not df.empty and "days_per_month" not in df.columns:
        df["days_per_month"] = 30
    elif not df.empty:
        df["days_per_month"] = df["days_per_month"].fillna(30).astype(int)
    return df


def delete_appliance(record_id: int) -> bool:
    """Delete an appliance record by ID."""
    try:
        conn = get_connection()
        conn.execute("DELETE FROM appliances WHERE id=?", (record_id,))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"[DB] delete_appliance error: {e}")
        return False


# ─── SUMMARY QUERIES ─────────────────────────────────────────────────────────

def get_monthly_summary() -> pd.DataFrame:
    """Return monthly aggregated consumption and estimated bill."""
    conn = get_connection()
    df = pd.read_sql_query(
        """SELECT
               month,
               SUM(kwh) as total_kwh,
               AVG(tariff) as avg_tariff,
               COUNT(*) as records,
               SUM(kwh * tariff) as estimated_bill,
               MAX(kwh) as max_kwh,
               MIN(kwh) as min_kwh
           FROM consumption
           GROUP BY month
           ORDER BY month ASC""",
        conn
    )
    conn.close()
    return df


# ─── BULK INSERT (CSV / SAMPLE DATA) ─────────────────────────────────────────

def bulk_insert_consumption(records: list[dict], is_sample: int = 0) -> tuple[int, int]:
    """
    Insert multiple consumption records.
    Returns (success_count, failure_count).
    """
    success, failure = 0, 0
    for r in records:
        ok = insert_consumption(
            date=r.get("date", ""),
            kwh=float(r.get("kwh", 0)),
            tariff=float(r.get("tariff", 6.0)),
            category=r.get("category", "General"),
            notes=r.get("notes", ""),
            is_sample=is_sample
        )
        if ok:
            success += 1
        else:
            failure += 1
    return success, failure


def bulk_insert_appliances(records: list[dict], is_sample: int = 0) -> tuple[int, int]:
    """
    Insert multiple appliance records.
    Returns (success_count, failure_count).
    """
    success, failure = 0, 0
    for r in records:
        ok = insert_appliance(
            name=r.get("name", ""),
            power_watts=float(r.get("power_watts", 0)),
            quantity=int(r.get("quantity", 1)),
            hours_per_day=float(r.get("hours_per_day", 0)),
            days_per_month=int(r.get("days_per_month", 30)),
            category=r.get("category", "General"),
            notes=r.get("notes", ""),
            is_sample=is_sample
        )
        if ok:
            success += 1
        else:
            failure += 1
    return success, failure
