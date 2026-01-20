from __future__ import annotations

import sqlite3
from typing import Iterable

import pandas as pd

from datetime import date
from typing import Sequence

from src.config import DB_PATH
from src.db import get_connection


def fetch_df(query: str, params: Iterable | None = None, db_path: str = str(DB_PATH)) -> pd.DataFrame:
    with get_connection(db_path) as conn:
        return pd.read_sql_query(query, conn, params=params)


def fetch_table(table: str, db_path: str = str(DB_PATH)) -> pd.DataFrame:
    return fetch_df(f"SELECT * FROM {table};", db_path=db_path)


def update_status(
    table: str, row_id: int, status: str, db_path: str = str(DB_PATH)
) -> None:
    with get_connection(db_path) as conn:
        cur = conn.cursor()
        cur.execute(f"UPDATE {table} SET status = ? WHERE id = ?;", (status, row_id))
        conn.commit()


def write_status_update(
    university_id: int,
    campaign_id: int,
    period_start: str,
    period_end: str,
    summary: str,
    risks: str,
    next_steps: str,
    created_at: str,
    db_path: str = str(DB_PATH),
) -> None:
    with get_connection(db_path) as conn:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO status_updates (
                university_id, campaign_id, period_start, period_end, summary, risks, next_steps, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?);
            """,
            (
                university_id,
                campaign_id,
                period_start,
                period_end,
                summary,
                risks,
                next_steps,
                created_at,
            ),
        )
        conn.commit()


def fetch_campaign_overview(db_path: str = str(DB_PATH)) -> pd.DataFrame:
    query = """
        SELECT
            c.id,
            c.name,
            c.start_date,
            c.end_date,
            c.objective,
            c.budget_allocated,
            c.status,
            COUNT(DISTINCT cu.university_id) AS university_count
        FROM campaigns c
        LEFT JOIN campaign_universities cu ON cu.campaign_id = c.id
        GROUP BY c.id;
    """
    return fetch_df(query, db_path=db_path)


def fetch_deliverables_detail(db_path: str = str(DB_PATH)) -> pd.DataFrame:
    query = """
        SELECT
            d.id,
            d.campaign_id,
            c.name AS campaign,
            a.university_id,
            u.name AS university,
            a.name AS athlete,
            d.type,
            d.due_date,
            d.planned_post_date,
            d.status,
            d.asset_url
        FROM deliverables d
        LEFT JOIN athletes a ON a.id = d.athlete_id
        LEFT JOIN universities u ON u.id = a.university_id
        LEFT JOIN campaigns c ON c.id = d.campaign_id;
    """
    return fetch_df(query, db_path=db_path)


def fetch_shipments_detail(db_path: str = str(DB_PATH)) -> pd.DataFrame:
    query = """
        SELECT
            s.id,
            s.campaign_id,
            c.name AS campaign,
            a.university_id,
            u.name AS university,
            a.name AS athlete,
            s.items,
            s.ship_date,
            s.carrier,
            s.tracking_number,
            s.delivery_date,
            s.status
        FROM shipments s
        LEFT JOIN athletes a ON a.id = s.athlete_id
        LEFT JOIN universities u ON u.id = a.university_id
        LEFT JOIN campaigns c ON c.id = s.campaign_id;
    """
    return fetch_df(query, db_path=db_path)


def fetch_budget_payments(db_path: str = str(DB_PATH)) -> pd.DataFrame:
    query = """
        SELECT
            p.id,
            p.campaign_id,
            c.name AS campaign,
            p.vendor_id,
            v.name AS vendor,
            p.invoice_number,
            p.amount,
            p.due_date,
            p.paid_date,
            p.status
        FROM payments p
        LEFT JOIN campaigns c ON c.id = p.campaign_id
        LEFT JOIN vendors v ON v.id = p.vendor_id;
    """
    return fetch_df(query, db_path=db_path)


def fetch_campaign_universities(db_path: str = str(DB_PATH)) -> pd.DataFrame:
    query = """
        SELECT
            cu.campaign_id,
            c.name AS campaign,
            cu.university_id,
            u.name AS university
        FROM campaign_universities cu
        LEFT JOIN campaigns c ON c.id = cu.campaign_id
        LEFT JOIN universities u ON u.id = cu.university_id;
    """
    return fetch_df(query, db_path=db_path)


def fetch_status_updates(db_path: str = str(DB_PATH)) -> pd.DataFrame:
    return fetch_df("SELECT * FROM status_updates;", db_path=db_path)


def fetch_universities(db_path: str = str(DB_PATH)) -> pd.DataFrame:
    return fetch_df("SELECT * FROM universities;", db_path=db_path)


def fetch_campaigns(db_path: str = str(DB_PATH)) -> pd.DataFrame:
    return fetch_df("SELECT * FROM campaigns;", db_path=db_path)


def fetch_kpis(db_path: str = str(DB_PATH)) -> dict[str, float]:
    campaigns = fetch_campaigns(db_path=db_path)
    deliverables = fetch_deliverables_detail(db_path=db_path)
    shipments = fetch_shipments_detail(db_path=db_path)
    payments = fetch_budget_payments(db_path=db_path)

    active_campaigns = float((campaigns["status"] == "Active").sum())

    on_time_pct = 0.0
    if not deliverables.empty:
        deliverables["due_date"] = pd.to_datetime(deliverables["due_date"])
        deliverables["planned_post_date"] = pd.to_datetime(deliverables["planned_post_date"])
        on_time_pct = (
            (deliverables["planned_post_date"] <= deliverables["due_date"]).mean() * 100.0
        )

    shipments_in_transit = float((shipments["status"] == "In Transit").sum())

    budget_used_pct = 0.0
    if not payments.empty and not campaigns.empty:
        total_budget = float(campaigns["budget_allocated"].sum())
        total_actuals = float(payments["amount"].sum())
        if total_budget > 0:
            budget_used_pct = (total_actuals / total_budget) * 100.0

    payments_overdue = float((payments["status"] == "Overdue").sum())

    return {
        "active_campaigns": active_campaigns,
        "on_time_pct": on_time_pct,
        "shipments_in_transit": shipments_in_transit,
        "budget_used_pct": budget_used_pct,
        "payments_overdue": payments_overdue,
    }


def fetch_budget_summary(db_path: str = str(DB_PATH)) -> pd.DataFrame:
    query = """
        SELECT
            c.id,
            c.name,
            c.budget_allocated,
            COALESCE(SUM(p.amount), 0) AS actuals
        FROM campaigns c
        LEFT JOIN payments p ON p.campaign_id = c.id
        GROUP BY c.id, c.name, c.budget_allocated;
    """
    return fetch_df(query, db_path=db_path)


def update_campaign_universities(
    campaign_id: int, university_ids: Sequence[int], db_path: str = str(DB_PATH)
) -> None:
    with get_connection(db_path) as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM campaign_universities WHERE campaign_id = ?;", (campaign_id,))
        cur.executemany(
            "INSERT INTO campaign_universities (campaign_id, university_id) VALUES (?, ?);",
            [(campaign_id, university_id) for university_id in university_ids],
        )
        conn.commit()


def latest_status_update(
    university_id: int,
    campaign_id: int,
    period_start: date,
    period_end: date,
    db_path: str = str(DB_PATH),
) -> pd.Series | None:
    updates = fetch_df(
        """
        SELECT *
        FROM status_updates
        WHERE university_id = ?
          AND campaign_id = ?
          AND period_start >= ?
          AND period_end <= ?
        ORDER BY created_at DESC
        LIMIT 1;
        """,
        params=(university_id, campaign_id, period_start.isoformat(), period_end.isoformat()),
        db_path=db_path,
    )
    if updates.empty:
        return None
    return updates.iloc[0]

