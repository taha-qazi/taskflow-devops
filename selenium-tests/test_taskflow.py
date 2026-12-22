"""Selenium automated tests for TaskFlow (Section D — minimum 3, here 6).

Run locally (app must be up, e.g. docker compose up -d):
    pip install -r selenium-tests/requirements.txt
    BASE_URL=http://localhost:8080 python -m unittest discover -s selenium-tests -v

Screenshots are saved to selenium-tests/screenshots/.
Set CHROME_BINARY if Chrome is not on the default path.
"""

import os
import time
import unittest

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = os.environ.get("BASE_URL", "http://localhost:8080")
SHOT_DIR = os.path.join(os.path.dirname(__file__), "screenshots")
UNIQUE = f"Selenium task {int(time.time())}"


class TestTaskFlowUI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        options = Options()
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1280,900")
        if os.environ.get("CHROME_BINARY"):
            options.binary_location = os.environ["CHROME_BINARY"]
        cls.driver = webdriver.Chrome(options=options)
        cls.wait = WebDriverWait(cls.driver, 15)
        os.makedirs(SHOT_DIR, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        cls.driver.quit()

    def setUp(self):
        self.driver.get(BASE_URL)
        self.wait.until(EC.presence_of_element_located((By.ID, "task-list")))

    def shot(self, name):
        self.driver.save_screenshot(os.path.join(SHOT_DIR, name))

    def test_1_homepage_loads(self):
        self.assertIn("TaskFlow", self.driver.title)
        self.assertEqual(self.driver.find_element(By.ID, "app-title").text, "TaskFlow")
        status = self.wait.until(
            EC.text_to_be_present_in_element((By.ID, "api-status"), "Database: connected"))
        self.assertTrue(status)
        self.shot("01-homepage.png")

    def test_2_add_task_form(self):
        self.driver.find_element(By.ID, "task-title").send_keys(UNIQUE)
        self.driver.find_element(By.ID, "course").send_keys("CSC418 DevOps")
        self.driver.find_element(By.ID, "add-btn").click()
        self.wait.until(EC.text_to_be_present_in_element((By.ID, "task-list"), UNIQUE))
        self.shot("02-task-added.png")

    def test_3_empty_title_validation(self):
        self.driver.find_element(By.ID, "task-title").clear()
        self.driver.find_element(By.ID, "add-btn").click()
        msg = self.wait.until(
            EC.text_to_be_present_in_element((By.ID, "message"), "Task title is required."))
        self.assertTrue(msg)
        self.shot("03-validation.png")

    def test_4_complete_task_button(self):
        self.driver.find_element(By.ID, "task-title").send_keys(UNIQUE + " complete")
        self.driver.find_element(By.ID, "add-btn").click()
        self.wait.until(EC.text_to_be_present_in_element((By.ID, "task-list"), UNIQUE))
        # Click via JS, re-querying the DOM (list re-renders, elements go stale)
        self.wait.until(lambda d: d.execute_script("""
            const items = document.querySelectorAll('#task-list li');
            for (const li of items) {
              if (li.textContent.includes(arguments[0])) {
                li.querySelector('.toggle-btn').click();
                return true;
              }
            }
            return false;
        """, UNIQUE + " complete"))
        # Re-query the DOM each poll (the list re-renders after toggling)
        self.wait.until(lambda d: d.execute_script(
            "return document.querySelectorAll('#task-list li.completed').length") > 0)
        self.shot("04-task-completed.png")

    def test_5_search_filters_tasks(self):
        search = self.driver.find_element(By.ID, "search")
        search.send_keys("Prepare DevOps viva")
        self.wait.until(EC.text_to_be_present_in_element(
            (By.ID, "task-list"), "Prepare DevOps viva"))
        self.shot("05-search.png")

    def test_6_frontend_to_backend_api_response(self):
        result = self.driver.execute_async_script("""
            const done = arguments[arguments.length - 1];
            fetch('/api/health').then(r => r.json()).then(done)
                .catch(e => done({status: 'error', detail: String(e)}));
        """)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["database"], "connected")
        self.shot("06-api-health.png")


if __name__ == "__main__":
    unittest.main()
