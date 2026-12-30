"""Exercise the actual loader, dbt tests, publication boundary and HTTP contract."""

import json
import subprocess
from hashlib import sha256

import duckdb
import pytest
from fastapi.testclient import TestClient

from api import main
from ingest_data import publish


def test_replay_and_failed_publish(tmp_path, monkeypatch):
    target = tmp_path / "published.duckdb"
    monkeypatch.setattr(main, "DB_PATH", target)
    client = TestClient(main.app)
    assert client.get("/users").status_code == 503
    users = [{"user_id": "a", "name": "Ali"}, {"user_id": "b", "name": "Bea"}]
    orders = [
        dict(
            user_id="a",
            order_id=str(i),
            status=status,
            total_weight_kg=kg,
            order_date="2025-10-01",
        )
        for i, (status, kg) in enumerate(
            [("DELIVERED", 2), ("SHIPPED", 4), ("CANCELLED", 1), ("DELIVERED", -2)]
        )
    ]
    shipments = [
        dict(
            shipment_id=f"s{i}",
            order_id=str(i),
            carrier="UPS",
            distance_km=500,
            shipping_method="Standard",
            carbon_offset_g=10,
        )
        for i in (0, 1, 3)
    ]

    def save(table, rows):
        (tmp_path / f"{table}.json").write_text(json.dumps(rows))

    save("users", users)
    save("orders", orders)
    save("shipments", shipments)

    def rows():
        with duckdb.connect(str(target), read_only=True) as con:
            return con.execute(
                "select * from mart_user_wrapped order by user_id"
            ).fetchall()

    first = publish(tmp_path, target)
    assert first == dict(input_orders=4, users=2, rejected=1, deliveries=1, km=500)
    before = rows()
    assert publish(tmp_path, target) == first
    assert rows() == before
    assert client.get("/users").json() == users
    assert client.get("/wrapped/unknown").status_code == 404
    assert client.get("/wrapped/a").json() == {
        "user_id": "a",
        "name": "Ali",
        "total_orders": 1,
        "total_distance_km": 500,
        "total_weight_kg": 2,
        "total_carbon_saved_g": 10,
        "avg_delivery_time": 1,
        "favorite_carrier": "UPS",
    }
    assert client.get("/wrapped/b").json()["avg_delivery_time"] is None
    digest = sha256(target.read_bytes()).digest()
    save("shipments", shipments + [dict(shipments[0], shipment_id="extra")])
    with pytest.raises(subprocess.CalledProcessError) as error:
        publish(tmp_path, target)
    assert error.value.returncode == 1
    assert sha256(target.read_bytes()).digest() == digest
    assert rows() == before
