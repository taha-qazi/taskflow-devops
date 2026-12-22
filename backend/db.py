"""Database layer for TaskFlow.

Production (Docker Compose / Kubernetes) uses PostgreSQL through
DATABASE_URL. When DATABASE_URL is not set (local run and unit tests)
it falls back to a local SQLite file, so the same code runs everywhere.
"""

import os
import sqlite3

DATABASE_URL = os.environ.get("DATABASE_URL", "")
SQLITE_PATH = os.environ.get("SQLITE_PATH", "taskflow.db")
IS_POSTGRES = DATABASE_URL.startswith("postgres")


def _connect():
    if IS_POSTGRES:
        import psycopg2
        import psycopg2.extras

        conn = psycopg2.connect(DATABASE_URL)
        return conn, psycopg2.extras.RealDictCursor, "%s"
    conn = sqlite3.connect(SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    return conn, None, "?"


def _run(sql, params=(), fetch=None):
    """Run one statement. fetch='one'|'all'|None. Returns rows as dicts."""
    conn, cursor_factory, ph = _connect()
    sql = sql.replace("?", ph)
    try:
        cur = conn.cursor(cursor_factory=cursor_factory) if cursor_factory else conn.cursor()
        cur.execute(sql, params)
        result = None
        if fetch == "one":
            row = cur.fetchone()
            result = dict(row) if row else None
        elif fetch == "all":
            result = [dict(r) for r in cur.fetchall()]
        elif fetch == "id":
            if IS_POSTGRES:
                result = cur.fetchone()["id"]
            else:
                result = cur.lastrowid
        conn.commit()
        return result
    finally:
        conn.close()


def init_db():
    if IS_POSTGRES:
        _run(
            """CREATE TABLE IF NOT EXISTS tasks (
                   id SERIAL PRIMARY KEY,
                   title VARCHAR(200) NOT NULL,
                   course VARCHAR(100) NOT NULL DEFAULT '',
                   priority VARCHAR(10) NOT NULL DEFAULT 'Medium',
                   due_date VARCHAR(20) NOT NULL DEFAULT '',
                   completed BOOLEAN NOT NULL DEFAULT FALSE,
                   created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
               )"""
        )
    else:
        _run(
            """CREATE TABLE IF NOT EXISTS tasks (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   title TEXT NOT NULL,
                   course TEXT NOT NULL DEFAULT '',
                   priority TEXT NOT NULL DEFAULT 'Medium',
                   due_date TEXT NOT NULL DEFAULT '',
                   completed INTEGER NOT NULL DEFAULT 0,
                   created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
               )"""
        )
    if not list_tasks():
        seed = [
            ("Prepare DevOps viva", "CSC418 DevOps", "High", ""),
            ("Submit FYP-I report", "Final Year Project", "High", ""),
            ("Revise Docker and Kubernetes notes", "CSC418 DevOps", "Medium", ""),
        ]
        for title, course, priority, due in seed:
            create_task(title, course, priority, due)


def health():
    row = _run("SELECT 1 AS ok", fetch="one")
    return bool(row and row["ok"] == 1)


def list_tasks(search="", status="all"):
    rows = _run("SELECT * FROM tasks ORDER BY completed ASC, id DESC", fetch="all")
    for r in rows:
        r["completed"] = bool(r["completed"])
        r["created_at"] = str(r["created_at"])
    if search:
        s = search.lower()
        rows = [r for r in rows if s in r["title"].lower() or s in r["course"].lower()]
    if status == "completed":
        rows = [r for r in rows if r["completed"]]
    elif status == "pending":
        rows = [r for r in rows if not r["completed"]]
    return rows


def create_task(title, course, priority, due_date):
    if IS_POSTGRES:
        new_id = _run(
            "INSERT INTO tasks (title, course, priority, due_date) VALUES (?, ?, ?, ?) RETURNING id",
            (title, course, priority, due_date),
            fetch="id",
        )
    else:
        new_id = _run(
            "INSERT INTO tasks (title, course, priority, due_date) VALUES (?, ?, ?, ?)",
            (title, course, priority, due_date),
            fetch="id",
        )
    return get_task(new_id)


def get_task(task_id):
    row = _run("SELECT * FROM tasks WHERE id = ?", (task_id,), fetch="one")
    if row:
        row["completed"] = bool(row["completed"])
        row["created_at"] = str(row["created_at"])
    return row


def toggle_task(task_id):
    task = get_task(task_id)
    if not task:
        return None
    _run("UPDATE tasks SET completed = ? WHERE id = ?",
         (not task["completed"] if IS_POSTGRES else int(not task["completed"]), task_id))
    return get_task(task_id)


def delete_task(task_id):
    if not get_task(task_id):
        return False
    _run("DELETE FROM tasks WHERE id = ?", (task_id,))
    return True


def stats():
    tasks = list_tasks()
    done = sum(1 for t in tasks if t["completed"])
    return {"total": len(tasks), "completed": done, "pending": len(tasks) - done}
