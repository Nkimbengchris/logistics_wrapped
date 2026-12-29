# Logistics Wrapped

An end-to-end logistics data platform: raw operational JSON in, a governed gold-layer mart out, served through an API to a "year in review" style dashboard. Built to show the full path a data engineer owns — ingestion, transformation, modelling, and serving — in one small, readable system.

**Stack:** Python · dlt · DuckDB · dbt · FastAPI · Next.js (TypeScript)
**Pattern:** ELT — land raw, transform in the warehouse, serve one contract table

```mermaid
flowchart LR
    A[Operational JSON<br/>users · orders · shipments] -->|dlt ingestion| B[(DuckDB<br/>raw_data schema)]
    B -->|dbt staging views<br/>clean + conform| C[stg_users · stg_orders<br/>stg_shipments]
    C -->|dbt marts| D[int_orders_enriched]
    D --> E[(mart_user_wrapped<br/>gold contract)]
    E -->|FastAPI| F[Next.js dashboard]
```

## What this demonstrates

- **Ingestion with schema evolution** — `ingest_data.py` uses dlt resources with explicit write dispositions (`replace` for users, `append` for orders/shipments), so new source fields land without manual DDL.
- **Layered dbt modelling** — staging models rename, cast, and enforce quality rules (for example, orders with non-positive weight are filtered in `stg_orders`); marts build one enriched order model and one user-level gold mart.
- **A gold contract, not dashboard SQL** — `mart_user_wrapped` is the single table the API reads: total orders, distance, weight, carbon saved, average delivery time, and favourite carrier per user.
- **Serving layer** — FastAPI reads DuckDB read-only and exposes `/users` and `/wrapped/{user_id}`; the Next.js frontend renders the wrapped experience from that contract.
- **Reproducible synthetic data** — `generate_data.py` seeds Faker (100 users, 500 orders) and deliberately injects dirty data so the quality rules have something real to catch. No production data, no PII.

## Repository structure

```
├── generate_data.py        # Seeded synthetic data (users, orders, shipments)
├── ingest_data.py          # dlt EL pipeline into DuckDB (raw_data schema)
├── logistics_dbt/          # dbt project: staging views → marts (tables)
│   └── models/
│       ├── staging/        # stg_users, stg_orders, stg_shipments
│       └── marts/          # int_orders_enriched, mart_user_wrapped
├── api/main.py             # FastAPI service over the gold mart
└── web/                    # Next.js dashboard
```

## Run it

```bash
# 1. Python environment
python3 -m venv .venv && source .venv/bin/activate
pip install "dlt[duckdb]" dbt-duckdb fastapi uvicorn duckdb faker

# 2. Generate + ingest + transform
python generate_data.py
python ingest_data.py
cd logistics_dbt && dbt build && cd ..

# 3. API (http://localhost:8000)
python api/main.py

# 4. Frontend (http://localhost:3000)
cd web && npm install && npm run dev
```

## Design decisions

- **DuckDB as the warehouse** keeps the whole platform runnable on a laptop while preserving real ELT semantics; the dbt models port directly to Snowflake or Databricks.
- **Quality rules live in staging**, closest to the source, so marts can assume clean inputs.
- **The API never writes** and never queries raw tables — it serves the gold contract only, which keeps metric definitions in one place.

## Status

Portfolio project, runnable end to end locally. Next steps: dbt tests (unique / not-null / relationships) in CI, incremental ingestion, and containerised deployment.
