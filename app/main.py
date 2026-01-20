from __future__ import annotations

from datetime import date
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path:
    sys.path.append(str(BASE_DIR))

import pandas as pd
import streamlit as st

from src.config import DB_PATH, EXPORTS_DIR
from src.reporting import export_partner_update_pptx
from src.services.queries import (
    fetch_budget_payments,
    fetch_budget_summary,
    fetch_campaign_overview,
    fetch_campaign_universities,
    fetch_campaigns,
    fetch_deliverables_detail,
    fetch_kpis,
    fetch_shipments_detail,
    fetch_status_updates,
    fetch_universities,
    latest_status_update,
    update_campaign_universities,
    update_status,
    write_status_update,
)
from src.utils.formatting import format_currency, format_percent


st.set_page_config(page_title="NCAA NIL Campaign Ops", layout="wide")


def _ensure_db_exists() -> None:
    if not Path(DB_PATH).exists():
        st.warning("Database not found. Run `python -m src.init_db` and `python -m src.seed_data`.")


def _render_kpi_card(label: str, value: str) -> None:
    st.metric(label, value)


def overview_dashboard() -> None:
    st.title("Overview Dashboard")
    kpis = fetch_kpis()
    cols = st.columns(5)
    with cols[0]:
        _render_kpi_card("Active Campaigns", f"{int(kpis['active_campaigns'])}")
    with cols[1]:
        _render_kpi_card("On-Time Deliverables", format_percent(kpis["on_time_pct"]))
    with cols[2]:
        _render_kpi_card("Shipments In Transit", f"{int(kpis['shipments_in_transit'])}")
    with cols[3]:
        _render_kpi_card("Budget Used", format_percent(kpis["budget_used_pct"]))
    with cols[4]:
        _render_kpi_card("Payments Overdue", f"{int(kpis['payments_overdue'])}")

    st.subheader("Campaigns Overview")
    st.dataframe(fetch_campaign_overview(), use_container_width=True)


def campaign_planner() -> None:
    st.title("Campaign Planner")
    campaigns = fetch_campaign_overview()
    campaigns["start_date"] = pd.to_datetime(campaigns["start_date"])
    campaigns["end_date"] = pd.to_datetime(campaigns["end_date"])

    status_filter = st.multiselect("Filter by status", sorted(campaigns["status"].unique()))
    if status_filter:
        campaigns = campaigns[campaigns["status"].isin(status_filter)]

    st.dataframe(campaigns, use_container_width=True)

    st.subheader("Assign Universities")
    universities = fetch_universities()
    campaign_options = campaigns[["id", "name"]].set_index("id")["name"].to_dict()
    selected_campaign_id = st.selectbox("Campaign", options=list(campaign_options.keys()), format_func=campaign_options.get)
    current_assignments = fetch_campaign_universities()
    assigned_ids = current_assignments[current_assignments["campaign_id"] == selected_campaign_id][
        "university_id"
    ].tolist()

    selection = st.multiselect(
        "Universities",
        options=universities["id"].tolist(),
        default=assigned_ids,
        format_func=lambda x: universities.loc[universities["id"] == x, "name"].iloc[0],
    )
    if st.button("Save assignments"):
        update_campaign_universities(selected_campaign_id, selection)
        st.success("Assignments updated.")


def deliverables_tracker() -> None:
    st.title("Deliverables Tracker")
    deliverables = fetch_deliverables_detail()

    university_filter = st.multiselect(
        "University",
        options=sorted(deliverables["university"].unique()),
    )
    campaign_filter = st.multiselect(
        "Campaign",
        options=sorted(deliverables["campaign"].unique()),
    )
    status_filter = st.multiselect("Status", options=sorted(deliverables["status"].unique()))

    if university_filter:
        deliverables = deliverables[deliverables["university"].isin(university_filter)]
    if campaign_filter:
        deliverables = deliverables[deliverables["campaign"].isin(campaign_filter)]
    if status_filter:
        deliverables = deliverables[deliverables["status"].isin(status_filter)]

    editable = deliverables.copy()
    editable["status"] = editable["status"].astype(str)
    edited = st.data_editor(
        editable,
        hide_index=True,
        use_container_width=True,
        disabled=["id", "campaign_id", "university_id", "campaign", "university", "athlete", "type", "due_date", "planned_post_date", "asset_url"],
    )

    if st.button("Save deliverable status updates"):
        changes = edited[["id", "status"]].merge(
            deliverables[["id", "status"]], on="id", suffixes=("_new", "_old")
        )
        for row in changes.itertuples(index=False):
            if row.status_new != row.status_old:
                update_status("deliverables", int(row.id), row.status_new)
        st.success("Deliverables updated.")


def shipping_tracker() -> None:
    st.title("Shipping Tracker")
    shipments = fetch_shipments_detail()

    university_filter = st.multiselect(
        "University",
        options=sorted(shipments["university"].unique()),
    )
    campaign_filter = st.multiselect(
        "Campaign",
        options=sorted(shipments["campaign"].unique()),
    )
    status_filter = st.multiselect("Status", options=sorted(shipments["status"].unique()))

    if university_filter:
        shipments = shipments[shipments["university"].isin(university_filter)]
    if campaign_filter:
        shipments = shipments[shipments["campaign"].isin(campaign_filter)]
    if status_filter:
        shipments = shipments[shipments["status"].isin(status_filter)]

    editable = shipments.copy()
    edited = st.data_editor(
        editable,
        hide_index=True,
        use_container_width=True,
        disabled=[
            "id",
            "campaign_id",
            "university_id",
            "campaign",
            "university",
            "athlete",
            "items",
            "ship_date",
            "carrier",
            "tracking_number",
            "delivery_date",
        ],
    )

    if st.button("Save shipment status updates"):
        changes = edited[["id", "status"]].merge(
            shipments[["id", "status"]], on="id", suffixes=("_new", "_old")
        )
        for row in changes.itertuples(index=False):
            if row.status_new != row.status_old:
                update_status("shipments", int(row.id), row.status_new)
        st.success("Shipments updated.")


def budget_payments() -> None:
    st.title("Budget & Payments")
    summary = fetch_budget_summary()
    summary["budget_allocated"] = summary["budget_allocated"].apply(format_currency)
    summary["actuals"] = summary["actuals"].apply(format_currency)
    st.dataframe(summary, use_container_width=True)

    st.subheader("Budget vs Actuals (USD)")
    chart_data = fetch_budget_summary().set_index("name")[["budget_allocated", "actuals"]]
    st.bar_chart(chart_data)

    payments = fetch_budget_payments()
    overdue = payments[payments["status"] == "Overdue"].copy()
    overdue["amount"] = overdue["amount"].apply(format_currency)
    st.subheader("Overdue Payments")
    st.dataframe(overdue, use_container_width=True)


def partner_updates() -> None:
    st.title("University Partner Updates")
    universities = fetch_universities()
    campaigns = fetch_campaigns()

    university_id = st.selectbox(
        "University",
        options=universities["id"].tolist(),
        format_func=lambda x: universities.loc[universities["id"] == x, "name"].iloc[0],
    )
    campaign_id = st.selectbox(
        "Campaign",
        options=campaigns["id"].tolist(),
        format_func=lambda x: campaigns.loc[campaigns["id"] == x, "name"].iloc[0],
    )

    period_start = st.date_input("Period start", date.today() - pd.Timedelta(days=13))
    period_end = st.date_input("Period end", date.today())

    latest = latest_status_update(university_id, campaign_id, period_start, period_end)
    if latest is not None:
        st.info("Loaded latest update for this period range.")

    summary = st.text_area("Summary", value=latest["summary"] if latest is not None else "")
    risks = st.text_area("Risks", value=latest["risks"] if latest is not None else "")
    next_steps = st.text_area("Next steps", value=latest["next_steps"] if latest is not None else "")

    if st.button("Save bi-weekly update"):
        write_status_update(
            university_id=university_id,
            campaign_id=campaign_id,
            period_start=period_start.isoformat(),
            period_end=period_end.isoformat(),
            summary=summary,
            risks=risks,
            next_steps=next_steps,
            created_at=date.today().isoformat(),
        )
        st.success("Update saved.")

    if st.button("Export update deck (PPTX)"):
        output = export_partner_update_pptx(
            university_id=university_id,
            campaign_id=campaign_id,
            period_start=period_start.isoformat(),
            period_end=period_end.isoformat(),
            summary=summary,
            risks=risks,
            next_steps=next_steps,
        )
        st.success(f"Exported deck to {output}")
        st.caption(f"Saved in {Path(EXPORTS_DIR).resolve()}")

    st.subheader("Recent Updates")
    updates = fetch_status_updates()
    updates = updates[
        (updates["university_id"] == university_id) & (updates["campaign_id"] == campaign_id)
    ]
    st.dataframe(updates, use_container_width=True)


def main() -> None:
    _ensure_db_exists()
    pages = {
        "Overview Dashboard": overview_dashboard,
        "Campaign Planner": campaign_planner,
        "Deliverables Tracker": deliverables_tracker,
        "Shipping Tracker": shipping_tracker,
        "Budget & Payments": budget_payments,
        "University Partner Updates": partner_updates,
    }
    selection = st.sidebar.radio("Navigate", list(pages.keys()))
    pages[selection]()


if __name__ == "__main__":
    main()


