"""Automated API tests, run in the CI pipeline and locally.

Run:  python -m unittest discover -s backend/tests -v
Uses a throwaway SQLite file, so no database server is needed.
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ["SQLITE_PATH"] = os.path.join(tempfile.mkdtemp(), "test.db")
os.environ.pop("DATABASE_URL", None)

import app as backend  # noqa: E402


class TestTaskFlowAPI(unittest.TestCase):
    def setUp(self):
        self.client = backend.app.test_client()

    def test_health_reports_database_connected(self):
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json()["database"], "connected")

    def test_create_and_list_task(self):
        res = self.client.post("/api/tasks", json={
            "title": "CI test task", "course": "CSC418", "priority": "High"})
        self.assertEqual(res.status_code, 201)
        titles = [t["title"] for t in self.client.get("/api/tasks").get_json()["tasks"]]
        self.assertIn("CI test task", titles)

    def test_empty_title_rejected(self):
        res = self.client.post("/api/tasks", json={"title": "   "})
        self.assertEqual(res.status_code, 400)

    def test_invalid_priority_rejected(self):
        res = self.client.post("/api/tasks", json={"title": "X", "priority": "Urgent"})
        self.assertEqual(res.status_code, 400)

    def test_toggle_and_delete_task(self):
        task = self.client.post("/api/tasks", json={"title": "Toggle me"}).get_json()["task"]
        toggled = self.client.patch(f"/api/tasks/{task['id']}/toggle").get_json()["task"]
        self.assertTrue(toggled["completed"])
        self.assertEqual(self.client.delete(f"/api/tasks/{task['id']}").status_code, 200)
        self.assertEqual(self.client.delete(f"/api/tasks/{task['id']}").status_code, 404)

    def test_search_and_stats(self):
        self.client.post("/api/tasks", json={"title": "UniqueSearchToken task"})
        found = self.client.get("/api/tasks?search=UniqueSearchToken").get_json()["tasks"]
        self.assertEqual(len(found), 1)
        stats = self.client.get("/api/stats").get_json()
        self.assertEqual(stats["total"], stats["completed"] + stats["pending"])


if __name__ == "__main__":
    unittest.main()
