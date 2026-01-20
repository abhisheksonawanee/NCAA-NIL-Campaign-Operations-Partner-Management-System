from __future__ import annotations

import sqlite3
from pathlib import Path

from src.seed_data import seed_data


def _table_count(db_path: Path, table: str) -> int:
    with sqlite3.connect(db_path) as conn:
        cur = conn.cursor()
        cur.execute(f"SELECT COUNT(*) FROM {table};")
        return int(cur.fetchone()[0])


def test_seed_data_counts(tmp_path: Path) -> None:
    db_path = tmp_path / "seed.db"
    seed_data(seed=42, db_path=str(db_path))

    assert _table_count(db_path, "universities") == 10
    assert _table_count(db_path, "athletes") == 30
    assert _table_count(db_path, "campaigns") == 6
    assert _table_count(db_path, "deliverables") == 150
    assert _table_count(db_path, "shipments") == 60
    assert _table_count(db_path, "vendors") == 20
    assert _table_count(db_path, "payments") == 40


