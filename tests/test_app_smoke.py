"""Smoke test: the Streamlit app starts and every page opens without errors.

It reads the page names from the sidebar menu, so new pages added by other
members are tested automatically.
"""
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from streamlit.testing.v1 import AppTest

import database as db

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")


class TestAppSmoke(unittest.TestCase):

    def setUp(self):
        self.temp = TemporaryDirectory()
        self.original_db = db.DB_NAME
        db.DB_NAME = os.path.join(self.temp.name, "test.db")

    def tearDown(self):
        db.DB_NAME = self.original_db
        self.temp.cleanup()

    def test_app_starts(self):
        at = AppTest.from_file(APP_PATH, default_timeout=30).run()
        self.assertFalse(at.exception)

    def test_every_page_opens(self):
        at = AppTest.from_file(APP_PATH, default_timeout=30).run()
        menu = at.sidebar.selectbox[0]
        for page in menu.options:
            with self.subTest(page=page):
                at.sidebar.selectbox[0].select(page).run()
                self.assertFalse(at.exception, f"Page '{page}' crashed")


if __name__ == "__main__":
    unittest.main()
