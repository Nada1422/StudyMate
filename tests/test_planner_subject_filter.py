import unittest

from planner import filter_schedule_by_subject


class TestPlannerSubjectFilter(unittest.TestCase):

    def setUp(self):
        self.schedule = [
            {"name": "Algebra", "subject": "Math", "hours": 2},
            {"name": "Physics Chapter", "subject": "Physics", "hours": 1},
            {"name": "Geometry", "subject": "Math", "hours": 1}
        ]

    def test_filter_math_tasks(self):
        result = filter_schedule_by_subject(
            self.schedule, "Math"
        )

        self.assertEqual(len(result), 2)
        self.assertTrue(
            all(task["subject"] == "Math" for task in result)
        )

    def test_filter_physics_tasks(self):
        result = filter_schedule_by_subject(
            self.schedule, "Physics"
        )

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["name"], "Physics Chapter")

    def test_all_subjects(self):
        result = filter_schedule_by_subject(
            self.schedule, "All Subjects"
        )

        self.assertEqual(len(result), 3)

    def test_unknown_subject(self):
        result = filter_schedule_by_subject(
            self.schedule, "Biology"
        )

        self.assertEqual(result, [])


if __name__ == "__main__":
    unittest.main()
