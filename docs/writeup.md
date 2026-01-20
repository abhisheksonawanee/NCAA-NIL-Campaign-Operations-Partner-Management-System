# NCAA NIL Campaign Operations & Partner Management System

## Problem
NIL activations require coordination across multiple university partners, athletes, vendors, budgets, and shipping timelines. adidas NCAA marketing teams need a consolidated view of campaign progress and a repeatable cadence for partner updates.

## Approach
This project creates a local, production-quality operations hub with a lightweight Streamlit UI and a SQLite database. The system is designed to be easy to run on any machine while still modeling realistic NIL workflows. Synthetic data enables complete functionality without external datasets.

## Schema highlights
- Universities, athletes, campaigns, and a junction table for campaign-university assignments.
- Deliverables and shipments tied to athletes and campaigns.
- Vendors and payments to track budget usage.
- Status updates for bi-weekly partner communication.

## UI design
The Streamlit app mirrors a marketing operations flow:
- **Overview Dashboard** to quickly assess campaign health.
- **Campaign Planner** for staffing and university assignments.
- **Deliverables and Shipping Trackers** for day-to-day execution.
- **Budget & Payments** for financial visibility.
- **Partner Updates** for bi-weekly reporting and export.

## Reporting
The export flow produces a PPTX deck per partner update with campaign summary, deliverables and shipment status, budget snapshot, and risk/next-step narratives. Exports are saved with timestamps for traceability.

## What I would improve next
- Add role-based access (campaign managers vs. finance).
- Add richer timeline visualization for deliverables and shipments.
- Expand vendor invoice management and approvals.
- Add alerts for late deliverables and delayed shipments.
- Integrate email export and shareable update links.


