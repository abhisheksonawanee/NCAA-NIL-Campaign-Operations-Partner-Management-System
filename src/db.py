from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable

from src.config import DATA_DIR, DB_PATH


SCHEMA_STATEMENTS: Iterable[str] = [
    """
    CREATE TABLE IF NOT EXISTS universities (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        conference TEXT NOT NULL,
        contact_name TEXT NOT NULL,
        contact_email TEXT NOT NULL,
        status_call_day TEXT NOT NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS athletes (
        id INTEGER PRIMARY KEY,
        university_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        sport TEXT NOT NULL,
        social_handle TEXT NOT NULL,
        follower_count INTEGER NOT NULL,
        FOREIGN KEY (university_id) REFERENCES universities(id)
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS campaigns (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        start_date TEXT NOT NULL,
        end_date TEXT NOT NULL,
        objective TEXT NOT NULL,
        budget_allocated REAL NOT NULL,
        status TEXT NOT NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS campaign_universities (
        campaign_id INTEGER NOT NULL,
        university_id INTEGER NOT NULL,
        PRIMARY KEY (campaign_id, university_id),
        FOREIGN KEY (campaign_id) REFERENCES campaigns(id),
        FOREIGN KEY (university_id) REFERENCES universities(id)
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS deliverables (
        id INTEGER PRIMARY KEY,
        campaign_id INTEGER NOT NULL,
        athlete_id INTEGER NOT NULL,
        type TEXT NOT NULL,
        due_date TEXT NOT NULL,
        planned_post_date TEXT NOT NULL,
        status TEXT NOT NULL,
        asset_url TEXT,
        FOREIGN KEY (campaign_id) REFERENCES campaigns(id),
        FOREIGN KEY (athlete_id) REFERENCES athletes(id)
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS shipments (
        id INTEGER PRIMARY KEY,
        campaign_id INTEGER NOT NULL,
        athlete_id INTEGER NOT NULL,
        items TEXT NOT NULL,
        ship_date TEXT NOT NULL,
        carrier TEXT NOT NULL,
        tracking_number TEXT NOT NULL,
        delivery_date TEXT,
        status TEXT NOT NULL,
        FOREIGN KEY (campaign_id) REFERENCES campaigns(id),
        FOREIGN KEY (athlete_id) REFERENCES athletes(id)
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS vendors (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        contact_email TEXT NOT NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY,
        vendor_id INTEGER NOT NULL,
        campaign_id INTEGER NOT NULL,
        invoice_number TEXT NOT NULL,
        amount REAL NOT NULL,
        due_date TEXT NOT NULL,
        paid_date TEXT,
        status TEXT NOT NULL,
        FOREIGN KEY (vendor_id) REFERENCES vendors(id),
        FOREIGN KEY (campaign_id) REFERENCES campaigns(id)
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS status_updates (
        id INTEGER PRIMARY KEY,
        university_id INTEGER NOT NULL,
        campaign_id INTEGER NOT NULL,
        period_start TEXT NOT NULL,
        period_end TEXT NOT NULL,
        summary TEXT NOT NULL,
        risks TEXT NOT NULL,
        next_steps TEXT NOT NULL,
        created_at TEXT NOT NULL,
        FOREIGN KEY (university_id) REFERENCES universities(id),
        FOREIGN KEY (campaign_id) REFERENCES campaigns(id)
    );
    """,
]


def get_connection(db_path: Path | str = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path | str = DB_PATH) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with get_connection(db_path) as conn:
        cur = conn.cursor()
        for statement in SCHEMA_STATEMENTS:
            cur.execute(statement)
        conn.commit()

