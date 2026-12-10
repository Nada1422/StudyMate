import unittest

from progress_tracker import calculate_progress


class TestProgressTracker(unittest.TestCase):

    def test_no_tasks_gives_zero(self):
        self.assertEqual(calculate_progress([]), 0)

    def test_all_completed_is_100(self):
        tasks = [{"status": "Completed"}, {"status": "Completed"}]
        self.assertEqual(calculate_progress(tasks), 100)

    def test_none_completed_is_0(self):
        tasks = [{"status": "Pending"}, {"status": "In Progress"}]
        self.assertEqual(calculate_progress(tasks), 0)

    def test_half_completed_is_50(self):
        tasks = [{"status": "Completed"}, {"status": "Pending"}]
        self.assertEqual(calculate_progress(tasks), 50)


if __name__ == "__main__":
    unittest.main()
