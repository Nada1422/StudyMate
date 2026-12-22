import csv
import io

import auth
import database as db

from task_export import export_tasks_to_csv


def test_csv_export_user_isolation(tmp_path, monkeypatch):
    monkeypatch.setenv("STUDYMATE_DATA_DIR", str(tmp_path))

    password = "test-password-12345"

    assert auth.register_user(
        "Student A", "a@example.test", password, password
    )[0]

    assert auth.register_user(
        "Student B", "b@example.test", password, password
    )[0]

    user_a = auth.authenticate_user("a@example.test", password)
    user_b = auth.authenticate_user("b@example.test", password)

    assert user_a is not None
    assert user_b is not None

    with db.user_database(user_a["id"]):
        db.init_db()
        assert db.add_subject("CS101", "Computer Science")[0]

        subject_id = db.get_subjects()[0][0]

        assert db.add_task(
            "Student A Task", "",
            subject_id, "2027-01-01", "High"
        )[0]

        data = export_tasks_to_csv(db.get_tasks())
        rows = list(csv.reader(io.StringIO(data.decode("utf-8-sig"))))

        assert len(rows) == 2
        assert rows[1][0] == "Student A Task"

    with db.user_database(user_b["id"]):
        db.init_db()

        data = export_tasks_to_csv(db.get_tasks())
        rows = list(csv.reader(io.StringIO(data.decode("utf-8-sig"))))

        assert len(rows) == 1
        assert "Student A Task" not in data.decode("utf-8-sig")
