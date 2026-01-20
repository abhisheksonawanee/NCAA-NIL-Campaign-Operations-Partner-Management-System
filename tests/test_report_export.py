from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

from src.reporting import export_partner_update_pptx
from src.seed_data import seed_data


def test_export_partner_update_pptx(tmp_path: Path) -> None:
    db_path = tmp_path / "report.db"
    seed_data(seed=7, db_path=str(db_path))

    start = (date.today() - timedelta(days=30)).isoformat()
    end = (date.today() + timedelta(days=30)).isoformat()
    output = export_partner_update_pptx(
        university_id=1,
        campaign_id=1,
        period_start=start,
        period_end=end,
        summary="Summary for test export.",
        risks="Risks for test export.",
        next_steps="Next steps for test export.",
        db_path=str(db_path),
        output_dir=tmp_path / "exports",
    )

    assert output.exists()
    assert output.suffix == ".pptx"
    assert output.stat().st_size > 0


