import dlt
import json
from pathlib import Path

# 🎓 Engineering Note:
# This is our "Extract & Load" (EL) pipeline.
# We use 'dlt' because it automatically infers the schema from our JSON data.
# If we added a new field to 'users.json' tomorrow, dlt would automatically 
# add a column to the DuckDB table. No manual 'ALTER TABLE' needed!

DATA_DIR = Path("data")

# 1. Define the Pipeline
# We tell dlt to use 'duckdb' as the destination and store data in 'logistics.duckdb'
pipeline = dlt.pipeline(
    pipeline_name="logistics_ingestion",
    destination=dlt.destinations.duckdb("logistics_wrapped/logistics.duckdb"),
    dataset_name="raw_data" # This will be the schema name in DuckDB
)

# 2. Define Resources (The "Extract" part)
# A 'resource' is just a function that yields data. 
# dlt handles the rest (buffering, batching, loading).

@dlt.resource(table_name="users", write_disposition="replace")
def load_users():
    with open(DATA_DIR / "users.json", "r") as f:
        data = json.load(f)
        yield data

@dlt.resource(table_name="orders", write_disposition="append")
def load_orders():
    with open(DATA_DIR / "orders.json", "r") as f:
        data = json.load(f)
        yield data

@dlt.resource(table_name="shipments", write_disposition="append")
def load_shipments():
    with open(DATA_DIR / "shipments.json", "r") as f:
        data = json.load(f)
        yield data

if __name__ == "__main__":
    print("🚀 Starting Ingestion Pipeline...")
    
    # 3. Run the Pipeline (The "Load" part)
    # We pass our resources to the pipeline.run() method.
    load_info = pipeline.run([load_users, load_orders, load_shipments])
    
    print(load_info)
    print("\n✅ Data successfully loaded into DuckDB!")
    print("Run 'dlt pipeline logistics_ingestion show' to see the load status.")
