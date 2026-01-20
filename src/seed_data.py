from __future__ import annotations

import argparse
import random
from datetime import date, timedelta
from typing import Iterable

from src.config import DB_PATH
from src.db import get_connection, init_db


UNIVERSITY_NAMES = [
    "University of Alabama",
    "Ohio State University",
    "University of Michigan",
    "University of Georgia",
    "University of Texas",
    "University of Oregon",
    "University of Florida",
    "University of Southern California",
    "Clemson University",
    "Penn State University",
]

CONFERENCES = [
    "SEC",
    "Big Ten",
    "Big 12",
    "Pac-12",
    "ACC",
]

STATUS_CALL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]

SPORTS = [
    "Football",
    "Men's Basketball",
    "Women's Basketball",
    "Baseball",
    "Softball",
    "Soccer",
    "Track & Field",
    "Gymnastics",
]

DELIVERABLE_TYPES = [
    "Instagram Post",
    "Instagram Story",
    "TikTok Video",
    "Campus Appearance",
    "Photo Shoot",
    "Training Session",
]

DELIVERABLE_STATUS = ["Planned", "In Progress", "Submitted", "Approved", "Posted", "Delayed"]

SHIPMENT_STATUS = ["Preparing", "In Transit", "Delivered", "Delayed"]

PAYMENT_STATUS = ["Scheduled", "Paid", "Overdue"]

VENDOR_CATEGORIES = ["Production", "Creative", "Logistics", "Media Buying", "Photography"]

OBJECTIVES = [
    "Drive brand awareness for adidas NIL program",
    "Launch athlete performance product line",
    "Boost back-to-school engagement",
    "Promote campus activations",
    "Support playoff momentum campaign",
    "Highlight women in sports initiative",
]


def random_date(rng: random.Random, start: date, end: date) -> date:
    delta = (end - start).days
    return start + timedelta(days=rng.randint(0, max(delta, 0)))


def daterange(start: date, end: date, step_days: int) -> Iterable[date]:
    current = start
    while current <= end:
        yield current
        current += timedelta(days=step_days)


def seed_data(seed: int | None = None, db_path: str = str(DB_PATH)) -> None:
    rng = random.Random(seed)
    init_db(db_path)

    with get_connection(db_path) as conn:
        cur = conn.cursor()
        tables = [
            "status_updates",
            "payments",
            "vendors",
            "shipments",
            "deliverables",
            "campaign_universities",
            "campaigns",
            "athletes",
            "universities",
        ]
        for table in tables:
            cur.execute(f"DELETE FROM {table};")

        universities = []
        for idx, name in enumerate(UNIVERSITY_NAMES, start=1):
            contact_name = f"Director {name.split()[-1]}"
            contact_email = f"nil_{idx}@{name.split()[-1].lower()}.edu"
            universities.append(
                (
                    idx,
                    name,
                    rng.choice(CONFERENCES),
                    contact_name,
                    contact_email,
                    rng.choice(STATUS_CALL_DAYS),
                )
            )
        cur.executemany(
            """
            INSERT INTO universities (id, name, conference, contact_name, contact_email, status_call_day)
            VALUES (?, ?, ?, ?, ?, ?);
            """,
            universities,
        )

        athletes = []
        for idx in range(1, 31):
            university_id = rng.randint(1, 10)
            athlete_name = f"Athlete {idx}"
            social_handle = f"@athlete{idx}"
            athletes.append(
                (
                    idx,
                    university_id,
                    athlete_name,
                    rng.choice(SPORTS),
                    social_handle,
                    rng.randint(8_000, 450_000),
                )
            )
        cur.executemany(
            """
            INSERT INTO athletes (id, university_id, name, sport, social_handle, follower_count)
            VALUES (?, ?, ?, ?, ?, ?);
            """,
            athletes,
        )

        campaigns = []
        today = date.today()
        for idx in range(1, 7):
            start = today - timedelta(days=45 - idx * 5)
            end = start + timedelta(days=90)
            campaigns.append(
                (
                    idx,
                    f"Adidas NIL Campaign {idx}",
                    start.isoformat(),
                    end.isoformat(),
                    OBJECTIVES[idx - 1],
                    float(rng.randint(150_000, 500_000)),
                    rng.choice(["Planning", "Active", "Completed"]),
                )
            )
        cur.executemany(
            """
            INSERT INTO campaigns (id, name, start_date, end_date, objective, budget_allocated, status)
            VALUES (?, ?, ?, ?, ?, ?, ?);
            """,
            campaigns,
        )

        campaign_universities = []
        for campaign_id in range(1, 7):
            universities_for_campaign = rng.sample(range(1, 11), rng.randint(3, 6))
            for university_id in universities_for_campaign:
                campaign_universities.append((campaign_id, university_id))
        cur.executemany(
            """
            INSERT INTO campaign_universities (campaign_id, university_id)
            VALUES (?, ?);
            """,
            campaign_universities,
        )

        deliverables = []
        for idx in range(1, 151):
            campaign_id = rng.randint(1, 6)
            athlete_id = rng.randint(1, 30)
            due = today + timedelta(days=rng.randint(-30, 60))
            planned_post = due + timedelta(days=rng.randint(-5, 5))
            deliverables.append(
                (
                    idx,
                    campaign_id,
                    athlete_id,
                    rng.choice(DELIVERABLE_TYPES),
                    due.isoformat(),
                    planned_post.isoformat(),
                    rng.choice(DELIVERABLE_STATUS),
                    f"https://assets.adidas.com/deliverable/{idx}",
                )
            )
        cur.executemany(
            """
            INSERT INTO deliverables (
                id, campaign_id, athlete_id, type, due_date, planned_post_date, status, asset_url
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?);
            """,
            deliverables,
        )

        shipments = []
        for idx in range(1, 61):
            campaign_id = rng.randint(1, 6)
            athlete_id = rng.randint(1, 30)
            ship_date = today + timedelta(days=rng.randint(-20, 20))
            status = rng.choice(SHIPMENT_STATUS)
            delivery_date = None
            if status == "Delivered":
                delivery_date = (ship_date + timedelta(days=rng.randint(2, 7))).isoformat()
            shipments.append(
                (
                    idx,
                    campaign_id,
                    athlete_id,
                    rng.choice(["Footwear pack", "Training kit", "Lifestyle apparel", "Performance gear"]),
                    ship_date.isoformat(),
                    rng.choice(["UPS", "FedEx", "DHL"]),
                    f"TRK{rng.randint(100000, 999999)}",
                    delivery_date,
                    status,
                )
            )
        cur.executemany(
            """
            INSERT INTO shipments (
                id, campaign_id, athlete_id, items, ship_date, carrier, tracking_number, delivery_date, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
            """,
            shipments,
        )

        vendors = []
        for idx in range(1, 21):
            vendors.append(
                (
                    idx,
                    f"Vendor {idx}",
                    rng.choice(VENDOR_CATEGORIES),
                    f"vendor{idx}@partners.com",
                )
            )
        cur.executemany(
            """
            INSERT INTO vendors (id, name, category, contact_email)
            VALUES (?, ?, ?, ?);
            """,
            vendors,
        )

        payments = []
        for idx in range(1, 41):
            campaign_id = rng.randint(1, 6)
            vendor_id = rng.randint(1, 20)
            due_date = today + timedelta(days=rng.randint(-25, 40))
            status = rng.choice(PAYMENT_STATUS)
            paid_date = None
            if status == "Paid":
                paid_date = (due_date - timedelta(days=rng.randint(0, 5))).isoformat()
            payments.append(
                (
                    idx,
                    vendor_id,
                    campaign_id,
                    f"INV-{campaign_id}-{idx:03d}",
                    float(rng.randint(5_000, 40_000)),
                    due_date.isoformat(),
                    paid_date,
                    status,
                )
            )
        cur.executemany(
            """
            INSERT INTO payments (
                id, vendor_id, campaign_id, invoice_number, amount, due_date, paid_date, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?);
            """,
            payments,
        )

        status_updates = []
        update_id = 1
        for campaign_id in range(1, 7):
            for university_id in rng.sample(range(1, 11), rng.randint(2, 5)):
                for period_start in daterange(today - timedelta(days=42), today, 14):
                    period_end = period_start + timedelta(days=13)
                    status_updates.append(
                        (
                            update_id,
                            university_id,
                            campaign_id,
                            period_start.isoformat(),
                            period_end.isoformat(),
                            "Deliverables on track with minor adjustments.",
                            "Potential scheduling conflicts with finals.",
                            "Confirm next athlete content batch and shipping ETA.",
                            date.today().isoformat(),
                        )
                    )
                    update_id += 1
        cur.executemany(
            """
            INSERT INTO status_updates (
                id, university_id, campaign_id, period_start, period_end, summary, risks, next_steps, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
            """,
            status_updates,
        )

        conn.commit()

    print("Seed data generated.")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Seed NIL campaign operations database.")
    parser.add_argument("--seed", type=int, default=None, help="Random seed for deterministic data.")
    parser.add_argument("--db-path", type=str, default=str(DB_PATH), help="SQLite database path.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    seed_data(seed=args.seed, db_path=args.db_path)


if __name__ == "__main__":
    main()

