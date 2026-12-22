"""TaskFlow backend API (Flask).

Endpoints:
  GET    /api/health            service + database health
  GET    /api/tasks             list tasks (?search= & ?status=all|pending|completed)
  POST   /api/tasks             create a task {title, course, priority, due_date}
  PATCH  /api/tasks/<id>/toggle mark complete / pending
  DELETE /api/tasks/<id>        delete a task
  GET    /api/stats             total / completed / pending counts
"""

from flask import Flask, jsonify, request

import db

app = Flask(__name__)
PRIORITIES = {"Low", "Medium", "High"}


@app.get("/api/health")
def health():
    try:
        db_ok = db.health()
    except Exception as exc:  # database unreachable
        return jsonify(status="error", service="taskflow-backend",
                       database="disconnected", detail=str(exc)), 503
    return jsonify(status="ok", service="taskflow-backend",
                   database="connected" if db_ok else "disconnected")


@app.get("/api/tasks")
def get_tasks():
    return jsonify(tasks=db.list_tasks(request.args.get("search", ""),
                                        request.args.get("status", "all")))


@app.post("/api/tasks")
def post_task():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify(error="Task title is required."), 400
    priority = data.get("priority") or "Medium"
    if priority not in PRIORITIES:
        return jsonify(error="Priority must be Low, Medium or High."), 400
    task = db.create_task(title, (data.get("course") or "").strip(),
                          priority, (data.get("due_date") or "").strip())
    return jsonify(task=task), 201


@app.patch("/api/tasks/<int:task_id>/toggle")
def toggle(task_id):
    task = db.toggle_task(task_id)
    if not task:
        return jsonify(error="Task not found."), 404
    return jsonify(task=task)


@app.delete("/api/tasks/<int:task_id>")
def delete(task_id):
    if not db.delete_task(task_id):
        return jsonify(error="Task not found."), 404
    return jsonify(deleted=task_id)


@app.get("/api/stats")
def get_stats():
    return jsonify(db.stats())


db.init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
