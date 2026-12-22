
import unittest
import csv
import io

from task_export import export_tasks_to_csv


class TestTaskExport(unittest.TestCase):

    def read_csv(self, tasks):
        data = export_tasks_to_csv(tasks)
        text = data.decode("utf-8-sig")
        return list(csv.reader(io.StringIO(text)))

    def test_csv_headers(self):
        rows = self.read_csv([])
        self.assertEqual(rows[0], [
            "Task Title", "Description",
            "Subject Code", "Subject Name",
            "Deadline", "Priority", "Status"
        ])

    def test_export_task(self):
        task = (
            1, "Study Python", "Chapter 1",
            2, "CS101", "Programming",
            "2026-12-25", "High", "Pending"
        )

        rows = self.read_csv([task])

        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1][0], "Study Python")
        self.assertEqual(rows[1][5], "High")
        self.assertEqual(rows[1][6], "Pending")

    def test_empty_tasks(self):
        rows = self.read_csv([])
        self.assertEqual(len(rows), 1)

    def test_special_characters(self):
        task = (
            1, "Python, SQL", 'Read "Chapter 2"',
            2, "CS101", "Programming",
            "2026-12-25", "High", "Pending"
        )

        rows = self.read_csv([task])

        self.assertEqual(rows[1][0], "Python, SQL")
        self.assertEqual(rows[1][1], 'Read "Chapter 2"')


if __name__ == "__main__":
    unittest.main()
