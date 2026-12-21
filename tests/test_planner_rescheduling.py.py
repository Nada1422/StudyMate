import unittest
from datetime import date

from planner import reschedule_task


class TestPlannerRescheduling(unittest.TestCase):

    def test_reschedule_task_successfully(self):
        task = {
            "name": "Math Assignment",
            "subject": "Math",
            "priority": "High",
            "hours": 2
        }

        new_date = date(2026, 12, 25)

        result = reschedule_task(task, new_date, 3)

        self.assertEqual(result["name"], "Math Assignment")
        self.assertEqual(result["subject"], "Math")
        self.assertEqual(result["date"], "2026-12-25")
        self.assertEqual(result["hours"], 2)

    def test_not_enough_available_hours(self):
        task = {
            "name": "Physics",
            "subject": "Physics",
            "hours": 3
        }

        result = reschedule_task(
            task, date(2026, 12, 25), 2
        )

        self.assertIsNone(result)

    def test_exact_available_hours(self):
        task = {
            "name": "Programming",
            "subject": "CS",
            "hours": 2
        }

        result = reschedule_task(
            task, date(2026, 12, 25), 2
        )

        self.assertIsNotNone(result)
        self.assertEqual(result["hours"], 2)


if __name__ == "__main__":
    unittest.main()
