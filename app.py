from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3
from datetime import date, timedelta, datetime

app = Flask(__name__)
CORS(app)

# ✅ Create DB
def init_db():
    conn = sqlite3.connect("tasks.db")
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            status TEXT,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()

init_db()

@app.route("/")
def home():
    return "Flask API is running 🚀"

# ✅ Add Task
@app.route("/add-task", methods=["POST"])
def add_task():
    data = request.get_json()

    title = data.get("title")
    status = "pending"
    created_at = datetime.now().isoformat()

    if not title:
        return jsonify({"error": "Title required"}), 400

    conn = sqlite3.connect("tasks.db")
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO tasks (title, status, created_at) VALUES (?, ?, ?)",
        (title, status, created_at)
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "Task added successfully"})

    def get_priority(title):
    title = title.lower()

    if "urgent" in title or "asap" in title:
        return "High"
    elif "later" in title or "optional" in title:
        return "Low"
    else:
        return "Medium"

        @app.route("/add-task", methods=["POST"])
def add_task():
    data = request.json
    title = data.get("title")

    priority = get_priority(title)

    conn = sqlite3.connect("tasks.db")
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO tasks (title, status, created_at) VALUES (?, ?, ?)",
        (f"{title} ({priority})", "pending", datetime.now().isoformat())
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "Task added", "priority": priority})

# ✅ Get All Tasks
@app.route("/tasks")
def get_tasks():
    conn = sqlite3.connect("tasks.db")
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cur.execute("SELECT * FROM tasks ORDER BY id DESC")
    rows = cur.fetchall()

    tasks = [dict(row) for row in rows]

    conn.close()
    return jsonify(tasks)

# ✅ Toggle Status
@app.route("/toggle/<int:id>", methods=["PUT"])
def toggle_task(id):
    conn = sqlite3.connect("tasks.db")
    cur = conn.cursor()

    cur.execute("SELECT status FROM tasks WHERE id=?", (id,))
    row = cur.fetchone()

    if not row:
        return jsonify({"error": "Task not found"}), 404

    new_status = "completed" if row[0] == "pending" else "pending"

    cur.execute("UPDATE tasks SET status=? WHERE id=?", (new_status, id))
    conn.commit()
    conn.close()

    return jsonify({"message": "Updated"})

# ✅ Delete Task
@app.route("/delete/<int:id>", methods=["DELETE"])
def delete_task(id):
    conn = sqlite3.connect("tasks.db")
    cur = conn.cursor()

    cur.execute("DELETE FROM tasks WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return jsonify({"message": "Deleted"})

# ✅ Analytics
@app.route("/analytics")
def analytics():
    conn = sqlite3.connect("tasks.db")
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    today = date.today()
    last7 = today - timedelta(days=6)

    cur.execute("""
        SELECT DATE(created_at) AS day,
               COUNT(*) AS total,
               SUM(status='completed') AS completed
        FROM tasks
        WHERE DATE(created_at) BETWEEN ? AND ?
        GROUP BY day
    """, (last7, today))

    data = []
    for row in cur.fetchall():
        total = row["total"]
        completed = row["completed"] or 0

        data.append({
            "date": row["day"],
            "total": total,
            "completed": completed,
            "rate": round((completed / total) * 100, 2) if total else 0
        })

    conn.close()
    return jsonify(data)

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
