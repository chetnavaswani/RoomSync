"""load_demo.py -- push the synthetic CSV into the DB through the real API (end-to-end test)."""
import pandas as pd, json
from app import app, init_db
from questionnaire import QUESTIONS
import os
if os.path.exists("roomsync.db"): os.remove("roomsync.db")
init_db()
c = app.test_client()
df = pd.read_csv("data/students.csv")
keys = ["student_id","name","gender","smoker","smoke_ok", *QUESTIONS]
ok = sum(c.post("/api/students", json=r[keys].to_dict()).status_code == 201 for _, r in df.iterrows())
print("Inserted students:", ok)
bad = c.post("/api/students", json={**df.iloc[0][keys].to_dict(), "cleanliness": 9})
print("Validation test (cleanliness=9):", bad.status_code, bad.get_json())
res = c.post("/api/allocate").get_json()
print("Average compatibility:", res["average_compatibility"], "| unpaired:", res["unpaired"], "| rooms:", len(res["rooms"]))
print(json.dumps(res["rooms"][:3], indent=2))
print("GET /api/allocations ->", len(c.get("/api/allocations").get_json()), "rows stored in SQLite")
