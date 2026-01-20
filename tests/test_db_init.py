from __future__ import annotations

import sqlite3
from pathlib import Path

from src.db import init_db


def test_init_db_creates_tables(tmp_path: Path) -> None:
    db_path = tmp_path / "test.db"
    init_db(db_path)

    with sqlite3.connect(db_path) as conn:
        cur = conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = {row[0] for row in cur.fetchall()}

    expected = {
        "universities",
        "athletes",
        "campaigns",
        "campaign_universities",
        "deliverables",
        "shipments",
        "vendors",
        "payments",
        "status_updates",
    }
    assert expected.issubset(tables)


