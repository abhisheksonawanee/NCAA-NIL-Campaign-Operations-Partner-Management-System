# NCAA NIL Campaign Operations & Partner Management System

Centralized, production-quality portfolio project simulating the Assistant Manager, NCAA Marketing (adidas) role. The app brings NIL campaign planning, athlete deliverables, shipments, budgets, vendors, and partner updates into a single system with reporting exports.

## Why this project
NIL activations involve multi-partner coordination, tight calendars, and budget tracking across universities and vendors. This system mirrors the operational rhythm of adidas NCAA marketing by organizing partner touchpoints and providing a bi-weekly update deck for stakeholders.

## Tech stack
- Python 3.11+
- SQLite (local file database)
- Streamlit (lightweight web app)
- pandas (data handling)
- python-pptx (report export)

## Repository structure
- `app/` Streamlit UI
- `src/` DB, services, reporting, utilities
- `data/` SQLite database file
- `exports/` Generated PPTX partner updates
- `docs/` Write-up and screenshots placeholders
- `tests/` Basic pytest coverage

## Setup
```bash
python -m venv .venv
.\.venv\Scripts\activate  # Windows
source .venv/bin/activate # macOS/Linux
pip install -r requirements.txt
```

## One-command run steps
```bash
python -m src.init_db
python -m src.seed_data --seed 42
streamlit run app/main.py
```

Optional Makefile shortcuts:
```bash
make init
make seed
make app
```

## Feature walkthrough
- Overview Dashboard: KPIs for active campaigns, on-time deliverables, shipments in transit, budget used, payments overdue.
- Campaign Planner: filter campaigns, assign universities, view timelines.
- Deliverables Tracker: filter and update deliverable statuses.
- Shipping Tracker: filter and update shipment statuses.
- Budget & Payments: budget vs actuals and overdue payments.
- University Partner Updates: create bi-weekly updates and export PPTX decks.

## Reporting export
Bi-weekly partner updates export to PPTX with campaign summary, deliverables status, shipment status, budget snapshot, risks, and next steps. Files save to `exports/` with timestamped names.

## Tests
```bash
pytest
```

## How this maps to adidas NCAA marketing responsibilities
- **Campaign planning**: manage multi-university activations with clear timelines and budgets.
- **Partner management**: maintain bi-weekly cadence updates and issue tracking.
- **Operational execution**: track athlete deliverables, content approvals, and shipments.
- **Vendor oversight**: monitor invoices, budget usage, and payment statuses.
- **Reporting**: deliver a structured partner update deck for stakeholders.

## Docs
See `docs/writeup.md` for the narrative and `docs/screenshots.md` for UI placeholders.


