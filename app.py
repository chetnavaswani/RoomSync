"""
app.py -- STEP 8: Flask REST API + SQLite database + web page.

Endpoints
  GET  /                   -> questionnaire web page
  GET  /api/questions      -> questionnaire definition (JSON)
  POST /api/students       -> a student submits answers
  GET  /api/students       -> list all students (warden)
  POST /api/allocate       -> run the matcher, store rooms, return them
  GET  /api/allocations    -> read stored rooms
"""
import sqlite3, pandas as pd
from flask import Flask, jsonify, request, render_template
from questionnaire import QUESTIONS
from compat import compatibility_matrix
from matcher import optimal_matching

DB = "roomsync.db"
app = Flask(__name__)

def db():
    con = sqlite3.connect(DB); con.row_factory = sqlite3.Row; return con

def init_db():
    cols = ", ".join(f"{c} REAL" for c in QUESTIONS)
    with db() as con:
        con.execute(f"""CREATE TABLE IF NOT EXISTS students(
            student_id TEXT PRIMARY KEY, name TEXT, gender TEXT,
            smoker INTEGER, smoke_ok INTEGER, {cols})""")
        con.execute("""CREATE TABLE IF NOT EXISTS allocations(
            room_no INTEGER, block TEXT, student_a TEXT, student_b TEXT, score REAL)""")

@app.get("/")
def home():
    return render_template("index.html", questions=QUESTIONS)

@app.get("/api/questions")
def questions():
    return jsonify(QUESTIONS)

@app.post("/api/students")
def add_student():
    d = request.get_json(force=True)
    missing = [k for k in ["student_id", "name", "gender", "smoker", "smoke_ok", *QUESTIONS] if k not in d]
    if missing:
        return jsonify(error=f"missing fields: {missing}"), 400
    for c, q in QUESTIONS.items():                         # server-side validation
        if not (q["min"] <= float(d[c]) <= q["max"]):
            return jsonify(error=f"{c} must be between {q['min']} and {q['max']}"), 400
    keys = ["student_id", "name", "gender", "smoker", "smoke_ok", *QUESTIONS]
    with db() as con:
        con.execute(f"INSERT OR REPLACE INTO students({','.join(keys)}) VALUES({','.join('?'*len(keys))})",
                    [d[k] for k in keys])
    return jsonify(ok=True), 201

@app.get("/api/students")
def students():
    with db() as con:
        return jsonify([dict(r) for r in con.execute("SELECT * FROM students")])

@app.post("/api/allocate")
def allocate():
    df = pd.read_sql_query("SELECT * FROM students", db())
    if len(df) < 2:
        return jsonify(error="need at least 2 students"), 400
    rooms, room_no, unpaired = [], 1, []
    for g, block in df.groupby("gender"):
        block = block.reset_index(drop=True)
        S = compatibility_matrix(block)
        pairs = optimal_matching(S)
        matched = {x for p in pairs for x in p}
        unpaired += [block.student_id[i] for i in range(len(block)) if i not in matched]
        for i, j in pairs:
            rooms.append(dict(room_no=room_no, block=g, student_a=block.student_id[i],
                              student_b=block.student_id[j], score=round(float(S[i, j]), 3)))
            room_no += 1
    with db() as con:
        con.execute("DELETE FROM allocations")
        con.executemany("INSERT INTO allocations VALUES(:room_no,:block,:student_a,:student_b,:score)", rooms)
    avg = round(sum(r["score"] for r in rooms) / len(rooms), 3) if rooms else 0
    return jsonify(rooms=rooms, unpaired=unpaired, average_compatibility=avg)

@app.get("/api/allocations")
def allocations():
    with db() as con:
        return jsonify([dict(r) for r in con.execute("SELECT * FROM allocations ORDER BY room_no")])

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
