"""Run after run_all.py:  python -m unittest discover -s tests -v"""
import sqlite3
import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from config import DB_PATH
from retention_analysis import compare


class TestStatistics(unittest.TestCase):
    def test_compare(self):
        df = pd.DataFrame({"adopted_key_feature": [1] * 100 + [0] * 100,
                           "retained_d30": [1] * 60 + [0] * 40 + [1] * 30 + [0] * 70})
        r = compare(df)
        self.assertAlmostEqual(r["difference"], 0.30)
        self.assertLess(r["p_value"], 0.001)


class TestData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.con = sqlite3.connect(DB_PATH)
        cls.users = pd.read_sql("SELECT * FROM user_metrics", cls.con)

    @classmethod
    def tearDownClass(cls):
        cls.con.close()

    def test_one_row_per_user(self):
        total = self.con.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        self.assertEqual(len(self.users), total)
        self.assertTrue(self.users["user_id"].is_unique)

    def test_funnel_only_narrows(self):
        sums = [self.users[c].sum() for c in
                ["email_verified", "workspace_created", "project_created", "teammate_invited"]]
        self.assertEqual(sums, sorted(sums, reverse=True))

    def test_recent_signups_have_no_d30_value(self):
        recent = self.users[self.users["signup_date"] > "2026-09-25"]
        self.assertTrue(recent["retained_d30"].isna().all())

    def test_dates_within_range(self):
        bad = self.con.execute(
            "SELECT COUNT(*) FROM events e JOIN users u USING (user_id) "
            "WHERE e.event_date < u.signup_date OR e.event_date > '2026-10-31'").fetchone()[0]
        self.assertEqual(bad, 0)


if __name__ == "__main__":
    unittest.main()
