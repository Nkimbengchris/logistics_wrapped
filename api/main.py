from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import duckdb
import os

app = FastAPI(title="Logistics Wrapped API")

# 🎓 Engineering Note:
# Enable CORS (Cross-Origin Resource Sharing) so our Next.js frontend (running on a different port)
# can talk to this backend. In production, you'd restrict 'allow_origins' to your specific domain.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from pathlib import Path

# 🎓 Engineering Note:
# Use absolute paths or paths relative to this file to avoid "File Not Found" errors
# when running the script from different directories.
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = str(BASE_DIR / "logistics.duckdb")

def get_db_connection():
    # 🎓 Engineering Note:
    # DuckDB is thread-safe for reading, but we create a new connection per request 
    # or use a connection pool in larger apps. Here, a simple connect is fine.
    # We use read_only=True to prevent accidental writes from the API.
    return duckdb.connect(DB_PATH, read_only=True)

@app.get("/")
def read_root():
    return {"message": "Welcome to Logistics Wrapped API! Visit /wrapped/{user_id} to see stats."}

@app.get("/users")
def list_users():
    con = get_db_connection()
    try:
        rows = con.execute("SELECT user_id, name FROM mart_user_wrapped ORDER BY name").fetchall()
        return [{"user_id": r[0], "name": r[1]} for r in rows]
    finally:
        con.close()

@app.get("/wrapped/{user_id}")
def get_user_wrapped(user_id: str):
    con = get_db_connection()
    try:
        # 🎓 Engineering Note:
        # We query the 'Gold' layer (mart_user_wrapped).
        # Always use parameterized queries (though DuckDB python client handles binding safely)
        # to avoid SQL Injection.
        result = con.execute("SELECT * FROM mart_user_wrapped WHERE user_id = ?", [user_id]).fetchone()
        
        if not result:
            raise HTTPException(status_code=404, detail="User not found")
            
        # Map tuple to dictionary (DuckDB returns tuples by default)
        columns = ["user_id", "name", "email", "total_orders", "total_distance_km", 
                   "total_weight_kg", "total_carbon_saved_g", "avg_delivery_time", "favorite_carrier"]
        
        data = dict(zip(columns, result))
        return data
    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        con.close()

@app.get("/users")
def get_all_users_for_demo():
    """Helper endpoint to get a list of user IDs for the demo UI"""
    con = get_db_connection()
    try:
        result = con.sql("SELECT user_id, name FROM mart_user_wrapped LIMIT 10").fetchall()
        return [{"user_id": r[0], "name": r[1]} for r in result]
    finally:
        con.close()

if __name__ == "__main__":
    import uvicorn
    # Run on port 8000
    uvicorn.run(app, host="0.0.0.0", port=8000)
