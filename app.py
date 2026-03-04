from flask import Flask, render_template, request, jsonify
import json
import os
from datetime import date, timedelta

app = Flask(__name__)
DATA_FILE = "tasks.json"


def load_tasks():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def save_tasks(tasks):
    with open(DATA_FILE, "w") as f:
        json.dump(tasks, f, indent=2)


def week_start(date_str=None):
    """Return the Monday of the week for a given date string (YYYY-MM-DD)."""
    if date_str:
        d = date.fromisoformat(date_str)
    else:
        d = date.today()
    return d - timedelta(days=d.weekday())


@app.route("/")
def index():
    today = date.today().isoformat()
    return render_template("index.html", today=today)


@app.route("/api/tasks")
def get_tasks():
    week_date = request.args.get("week", date.today().isoformat())
    monday = week_start(week_date)
    week_days = [(monday + timedelta(days=i)).isoformat() for i in range(7)]

    tasks = load_tasks()
    week_tasks = {day: tasks.get(day, []) for day in week_days}
    return jsonify({"week_start": monday.isoformat(), "tasks": week_tasks})


@app.route("/api/tasks", methods=["POST"])
def add_task():
    data = request.json
    day = data.get("day")
    task = {
        "id": data["id"],
        "title": data["title"],
        "time": data.get("time", ""),
        "description": data.get("description", ""),
        "color": data.get("color", "#3ecf6e"),
        "done": False,
    }
    tasks = load_tasks()
    tasks.setdefault(day, []).append(task)
    save_tasks(tasks)
    return jsonify(task), 201


@app.route("/api/tasks/<day>/<task_id>", methods=["PUT"])
def update_task(day, task_id):
    data = request.json
    tasks = load_tasks()
    for task in tasks.get(day, []):
        if task["id"] == task_id:
            task.update({k: v for k, v in data.items() if k != "id"})
            save_tasks(tasks)
            return jsonify(task)
    return jsonify({"error": "Not found"}), 404


@app.route("/api/tasks/<day>/<task_id>", methods=["DELETE"])
def delete_task(day, task_id):
    tasks = load_tasks()
    original = tasks.get(day, [])
    tasks[day] = [t for t in original if t["id"] != task_id]
    save_tasks(tasks)
    return jsonify({"ok": True})


if __name__ == "__main__":
    app.run(debug=True)
