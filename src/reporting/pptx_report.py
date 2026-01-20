from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd
from pptx import Presentation
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

from src.config import DB_PATH, EXPORTS_DIR
from src.services.queries import (
    fetch_budget_summary,
    fetch_campaigns,
    fetch_deliverables_detail,
    fetch_shipments_detail,
    fetch_universities,
)


def _add_title_slide(prs: Presentation, title: str, subtitle: str) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = title
    slide.placeholders[1].text = subtitle


def _add_text_slide(prs: Presentation, title: str, body: str) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = title
    body_shape = slide.shapes.placeholders[1]
    body_shape.text = body


def _add_table_slide(prs: Presentation, title: str, df: pd.DataFrame) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    slide.shapes.title.text = title
    if df.empty:
        df = pd.DataFrame({"Message": ["No data available for this period."]})
    rows = len(df) + 1
    cols = len(df.columns)
    table = slide.shapes.add_table(rows, cols, Inches(0.5), Inches(1.5), Inches(9), Inches(4.5)).table

    for col_idx, column in enumerate(df.columns):
        cell = table.cell(0, col_idx)
        cell.text = str(column)
        cell.text_frame.paragraphs[0].font.bold = True

    for row_idx, row in enumerate(df.itertuples(index=False), start=1):
        for col_idx, value in enumerate(row):
            cell = table.cell(row_idx, col_idx)
            cell.text = str(value)
            cell.text_frame.paragraphs[0].font.size = Pt(10)
            cell.text_frame.paragraphs[0].alignment = PP_ALIGN.LEFT


def export_partner_update_pptx(
    university_id: int,
    campaign_id: int,
    period_start: str,
    period_end: str,
    summary: str,
    risks: str,
    next_steps: str,
    db_path: str = str(DB_PATH),
    output_dir: Path | str = EXPORTS_DIR,
) -> Path:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    universities = fetch_universities(db_path=db_path)
    campaigns = fetch_campaigns(db_path=db_path)
    university_name = universities.loc[universities["id"] == university_id, "name"].iloc[0]
    campaign_name = campaigns.loc[campaigns["id"] == campaign_id, "name"].iloc[0]

    deliverables = fetch_deliverables_detail(db_path=db_path)
    deliverables["due_date"] = pd.to_datetime(deliverables["due_date"])
    deliverables = deliverables[
        (deliverables["university_id"] == university_id)
        & (deliverables["campaign_id"] == campaign_id)
        & (deliverables["due_date"] >= pd.to_datetime(period_start))
        & (deliverables["due_date"] <= pd.to_datetime(period_end))
    ][["athlete", "type", "due_date", "status"]].head(12)
    deliverables["due_date"] = deliverables["due_date"].dt.date.astype(str)

    shipments = fetch_shipments_detail(db_path=db_path)
    shipments["ship_date"] = pd.to_datetime(shipments["ship_date"])
    shipments = shipments[
        (shipments["university_id"] == university_id)
        & (shipments["campaign_id"] == campaign_id)
        & (shipments["ship_date"] >= pd.to_datetime(period_start))
        & (shipments["ship_date"] <= pd.to_datetime(period_end))
    ][["athlete", "items", "ship_date", "status"]].head(12)
    shipments["ship_date"] = shipments["ship_date"].dt.date.astype(str)

    budget = fetch_budget_summary(db_path=db_path)
    budget_row = budget.loc[budget["id"] == campaign_id].iloc[0]
    budget_snapshot = pd.DataFrame(
        [
            {
                "Budget Allocated": f"${budget_row['budget_allocated']:,.0f}",
                "Actuals (Payments)": f"${budget_row['actuals']:,.0f}",
            }
        ]
    )

    prs = Presentation()
    _add_title_slide(
        prs,
        f"{campaign_name} | Partner Update",
        f"{university_name} • {period_start} to {period_end}",
    )
    _add_text_slide(
        prs,
        "Campaign Summary",
        summary,
    )
    _add_table_slide(prs, "Deliverables Status", deliverables)
    _add_table_slide(prs, "Shipment Status", shipments)
    _add_table_slide(prs, "Budget Snapshot", budget_snapshot)
    _add_text_slide(prs, "Risks", risks)
    _add_text_slide(prs, "Next Steps", next_steps)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"partner_update_{university_id}_{campaign_id}_{timestamp}.pptx"
    file_path = output_path / filename
    prs.save(file_path)
    return file_path


