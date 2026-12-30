# Logistics Wrapped

[![Run checks](https://github.com/Nkimbengchris/logistics_wrapped/actions/workflows/ci.yml/badge.svg)](https://github.com/Nkimbengchris/logistics_wrapped/actions/workflows/ci.yml)

**How many deliveries did each customer receive in 2025?** A customer can place an order without receiving a package. This pipeline checks a full export, publishes one summary per user and serves it to a searchable dashboard.

| 500 synthetic orders | 8 rejected | 492 valid | 133 delivered |
|---|---|---|---|
| Seed 42, 100 customers | Missing or nonpositive weight | 110 cancelled, 117 processing, 132 in transit, 133 delivered | 323,544 km across all completed shipments |

[Publication code](ingest_data.py) · [Reconciliation SQL](logistics_dbt/tests/reconcile_deliveries.sql) · [Replay and failure test](tests/test_snapshot.py)

```mermaid
flowchart LR
  A[JSON snapshots] -->|dlt| B[(Candidate DuckDB)]
  B --> C[dbt staging]
  C --> D[Rejected weights]
  C --> E[Delivery mart]
  E --> F{Checks pass?}
  F -->|Yes| G[(Published snapshot)]
  F -->|No| H[Discard candidate]
  G --> I[FastAPI] --> J[Next.js]
```

## Run locally

From the repository root on macOS or Linux with Python 3.12 and Node 22 or 24, use a fresh virtual environment. The generator writes synthetic JSON under `data/`. The loader publishes to `logistics.duckdb`.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python generate_data.py
python ingest_data.py
python -m pytest -q
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

In another terminal, run `cd web && npm ci && npm run dev`. Open [the dashboard](http://localhost:3000) or [the API docs](http://localhost:8000/docs). Select a customer and advance with a click or Enter.

## What can go wrong?

- **Replayed export.** Appending the same orders multiplies both sides of a join. Each run builds an isolated database from a complete export and checks it before replacing the published file. The integration test compares every result row across two runs.
- **Multiple shipments.** This sample assumes at most one shipment per order. A second shipment stops publication. To support split fulfillment, aggregate parcel distance by order first and count the order weight only once.
- **Missing or invalid data.** Invalid weights remain queryable in `rejected_orders`. Unknown users, duplicate keys and missing shipments for shipped or delivered orders block the snapshot. Users with no deliveries still receive a summary.
- **Metric limits.** Transit time is a distance estimate at 500 km per day. Offsets sum supplied values only. The API excludes email and street address. This is an unauthenticated local demo for synthetic data.

## Why a full snapshot?

At 500 orders, rebuilding makes corrections and deletions straightforward. The file swap assumes one writer and a local filesystem. Start a new API request after publishing. At larger volumes I would version inputs, rebuild affected users and reconcile each changed partition before updating the serving pointer.
