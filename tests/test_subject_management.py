
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
import database as db


class TestSubjectManagement(unittest.TestCase):

    def setUp(self):
        self.temp = TemporaryDirectory()
        self.original_db = db.DB_NAME
        db.DB_NAME = str(
            Path(self.temp.name) / "test_subjects.db"
        )
        db.init_db()

    def tearDown(self):
        db.DB_NAME = self.original_db
        self.temp.cleanup()

    def create_subject(self):
        success, _ = db.add_subject(
            "CS101", "Computer Science"
        )
        self.assertTrue(success)
        return db.get_subjects()[0][0]

    def test_add_subject(self):
        subject_id = self.create_subject()

        self.assertEqual(
            db.get_subjects(),
            [(subject_id, "CS101", "Computer Science")]
        )

    def test_update_subject(self):
        subject_id = self.create_subject()

        success, _ = db.update_subject(
            subject_id, "CS102", "Software Engineering"
        )

        self.assertTrue(success)
        self.assertEqual(
            db.get_subjects()[0],
            (subject_id, "CS102", "Software Engineering")
        )

    def test_delete_subject(self):
        subject_id = self.create_subject()

        success, _ = db.delete_subject(subject_id)

        self.assertTrue(success)
        self.assertEqual(db.get_subjects(), [])

    def test_empty_subject_code(self):
        success, _ = db.add_subject("", "Computer Science")

        self.assertFalse(success)
        self.assertEqual(db.get_subjects(), [])

    def test_empty_subject_name(self):
        success, _ = db.add_subject("CS101", "")

        self.assertFalse(success)
        self.assertEqual(db.get_subjects(), [])

    def test_duplicate_subject_code(self):
        self.create_subject()

        success, _ = db.add_subject(
            "CS101", "Mathematics"
        )

        self.assertFalse(success)
        self.assertEqual(len(db.get_subjects()), 1)

    def test_duplicate_subject_name(self):
        self.create_subject()

        success, _ = db.add_subject(
            "CS102", "Computer Science"
        )

        self.assertFalse(success)
        self.assertEqual(len(db.get_subjects()), 1)

    def test_update_nonexistent_subject(self):
        success, _ = db.update_subject(
            999, "CS102", "Software Engineering"
        )

        self.assertFalse(success)

    def test_delete_nonexistent_subject(self):
        success, _ = db.delete_subject(999)

        self.assertFalse(success)

    def test_delete_subject_with_tasks(self):
        subject_id = self.create_subject()

        success, _ = db.add_task(
            "Study Python",
            "Chapter 1",
            subject_id,
            "2027-01-15",
            "High"
        )
        self.assertTrue(success)

        success, _ = db.delete_subject(subject_id)

        self.assertFalse(success)
        self.assertEqual(len(db.get_subjects()), 1)
        self.assertEqual(len(db.get_tasks()), 1)

    def test_delete_subject_with_study_sessions(self):
        subject_id = self.create_subject()

        success, _ = db.add_study_session(
            subject_id, 2.5, "2026-12-21"
        )
        self.assertTrue(success)

        success, _ = db.delete_subject(subject_id)

        self.assertFalse(success)
        self.assertEqual(len(db.get_subjects()), 1)
        self.assertEqual(len(db.get_study_sessions()), 1)

    def test_subject_code_normalization(self):
        success, _ = db.add_subject(
            " cs101 ", " Computer Science "
        )

        self.assertTrue(success)
        self.assertEqual(db.get_subjects()[0][1], "CS101")
        self.assertEqual(
            db.get_subjects()[0][2], "Computer Science"
        )

    def test_update_duplicate_subject(self):
        first_id = self.create_subject()

        success, _ = db.add_subject(
            "CS102", "Software Engineering"
        )
        self.assertTrue(success)

        success, _ = db.update_subject(
            first_id, "CS102", "Computer Science"
        )

        self.assertFalse(success)
        self.assertEqual(len(db.get_subjects()), 2)
        self.assertEqual(
            db.get_subjects()[0],
            (first_id, "CS101", "Computer Science")
        )


if __name__ == "__main__":
    unittest.main()
