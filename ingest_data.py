"""Build a fresh full snapshot. Keep the last published file on any error."""

import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

os.environ["RUNTIME__DLTHUB_TELEMETRY"] = "false"
os.environ["DO_NOT_TRACK"] = "1"

import dlt
import duckdb

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT / "logistics_dbt"


def publish(source=ROOT / "data", target=ROOT / "logistics.duckdb"):
    # One writer per dataset. Stage on the destination filesystem for atomic rename.
    with TemporaryDirectory(dir=target.parent, prefix=".build-") as tmp:
        candidate = Path(tmp) / "candidate.duckdb"
        resources = []
        for table in ("users", "orders", "shipments"):
            rows = json.loads((source / f"{table}.json").read_text())
            if not isinstance(rows, list) or not rows:
                raise ValueError(f"Expected a nonempty snapshot for {table}")
            resources.append(
                dlt.resource(rows, name=table, write_disposition="replace")
            )

        pipeline = dlt.pipeline(
            pipeline_name="logistics_ingestion",
            pipelines_dir=str(Path(tmp) / "state"),
            destination=dlt.destinations.duckdb(str(candidate)),
            dataset_name="raw_data",
        )
        pipeline.run(resources).raise_on_failed_jobs()

        subprocess.run(
            [
                "dbt",
                "build",
                "--profiles-dir",
                ".",
                "--target-path",
                str(Path(tmp) / "target"),
            ],
            cwd=PROJECT,
            check=True,
            env={
                **os.environ,
                "WRAPPED_BUILD_DB": str(candidate),
                "DBT_SEND_ANONYMOUS_USAGE_STATS": "false",
                "DBT_LOG_PATH": str(Path(tmp) / "logs"),
            },
        )
        with duckdb.connect(str(candidate)) as con:
            result = con.execute("""
                select (select count(*) from raw_data.orders) as input_orders,
                       (select count(*) from rejected_orders) as rejected,
                       count(*) as users, sum(total_orders) as deliveries,
                       sum(total_distance_km) as km from mart_user_wrapped
            """).fetchone()
            con.execute("checkpoint")
        os.replace(candidate, target)
        return dict(
            zip(
                ("input_orders", "rejected", "users", "deliveries", "km"),
                result,
                strict=True,
            )
        )


if __name__ == "__main__":
    print(json.dumps(publish(), sort_keys=True))
