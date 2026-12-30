"""Local, read-only API for synthetic delivery summaries."""

from contextlib import closing
from pathlib import Path

import duckdb
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

DB_PATH = Path(__file__).resolve().parents[1] / "logistics.duckdb"
app = FastAPI(title="Logistics Wrapped")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_methods=["GET"],
)


def query(sql, params=()):
    try:
        with closing(duckdb.connect(str(DB_PATH), read_only=True)) as con:
            rows = con.execute(sql, list(params))
            columns = [item[0] for item in rows.description]
            return [dict(zip(columns, row, strict=True)) for row in rows.fetchall()]
    except duckdb.Error as exc:
        raise HTTPException(status_code=503, detail="Snapshot unavailable") from exc


@app.get("/")
def read_root():
    return {"message": "See /users and /wrapped/{user_id}"}


@app.get("/users")
def list_users():
    return query("select user_id, name from mart_user_wrapped order by name, user_id")


@app.get("/wrapped/{user_id}")
def get_user_wrapped(user_id: str):
    rows = query(
        """
        select user_id, name, total_orders, total_distance_km, total_weight_kg,
               total_carbon_saved_g, avg_delivery_time, favorite_carrier
        from mart_user_wrapped where user_id = ?
    """,
        (user_id,),
    )
    if not rows:
        raise HTTPException(status_code=404, detail="User not found")
    return rows[0]
