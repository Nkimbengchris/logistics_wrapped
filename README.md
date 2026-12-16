# Logistics Wrapped 📦

A "Spotify Wrapped" style experience for logistics data, built with the Modern Data Stack.

## Architecture

- **Ingestion** — `ingest_data.py` loads data with dlt into DuckDB
- **Transformation** — dbt models in `logistics_dbt/` (`dbt build`)
- **API** — backend in `api/` serving data from DuckDB
- **Web** — frontend dashboard in `web/`

## Tech stack

Python · dlt · DuckDB · dbt · TypeScript · React

## 🚀 Quick Start

The project is divided into two parts: the **API** (Backend) and the **Web** (Frontend).

### 1. Start the Backend API

This serves the data from DuckDB.

```bash
# Make sure you are in the project root (logistics_wrapped)
source .venv/bin/activate
python api/main.py
```

*API will run at [http://localhost:8000](http://localhost:8000)*

### 2. Start the Frontend

This is the user interface.

```bash
cd web
npm run dev
```

*Web app will run at [http://localhost:3000](http://localhost:3000)*

---

## 🛠️ Data Pipeline (Optional)

If you want to regenerate data or update the database:

**1. Generate Mock Data**
```bash
python generate_data.py
```

**2. Ingest Data (dlt)**
```bash
python ingest_data.py
```

**3. Transform Data (dbt)**
```bash
cd logistics_dbt
dbt build
```
