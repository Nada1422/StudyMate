import unittest

from planner import sort_tasks, create_schedule


def make_tasks():
    return [
        {"name": "Read", "subject": "History", "priority": "Low", "hours": 1},
        {"name": "Exam", "subject": "Math", "priority": "High", "hours": 3},
        {"name": "Essay", "subject": "English", "priority": "Medium", "hours": 2},
    ]


class TestPlanner(unittest.TestCase):

    def test_sort_tasks_orders_by_priority(self):
        names = [t["name"] for t in sort_tasks(make_tasks())]
        self.assertEqual(names, ["Exam", "Essay", "Read"])

    def test_schedule_fits_in_available_hours(self):
        schedule = create_schedule(make_tasks(), 10)
        self.assertEqual(sum(t["hours"] for t in schedule), 6)
        self.assertEqual(len(schedule), 3)

    def test_schedule_stops_when_hours_run_out(self):
        schedule = create_schedule(make_tasks(), 4)
        self.assertEqual(sum(t["hours"] for t in schedule), 4)
        self.assertEqual(schedule[0]["name"], "Exam")
        self.assertEqual(schedule[-1]["hours"], 1)

    def test_zero_hours_gives_empty_schedule(self):
        self.assertEqual(create_schedule(make_tasks(), 0), [])


if __name__ == "__main__":
    unittest.main()
