
import uuid
import pytest
import database as db


@pytest.fixture
def user_db(tmp_path, monkeypatch):
    monkeypatch.setenv("STUDYMATE_DATA_DIR", str(tmp_path))

    user_id = uuid.uuid4().hex

    with db.user_database(user_id):
        db.init_db()
        yield user_id


def test_add_and_get_planner_tasks(user_db):
    success, _ = db.add_planner_task(
        "Study Python", "Programming", "High", 2
    )

    assert success is True

    tasks = db.get_planner_tasks()

    assert len(tasks) == 1
    assert tasks[0]["name"] == "Study Python"
    assert tasks[0]["subject"] == "Programming"
    assert tasks[0]["priority"] == "High"
    assert tasks[0]["hours"] == 2


def test_invalid_planner_tasks(user_db):
    assert db.add_planner_task("", "Math", "High", 2)[0] is False
    assert db.add_planner_task("Study", "", "High", 2)[0] is False
    assert db.add_planner_task("Study", "Math", "Wrong", 2)[0] is False
    assert db.add_planner_task("Study", "Math", "High", -1)[0] is False
    assert db.add_planner_task("Study", "Math", "High", 0)[0] is False
    assert db.add_planner_task("Study", "Math", "High", "abc")[0] is False


def test_add_and_get_rescheduled_sessions(user_db):
    db.add_planner_task("Math Homework", "Math", "Medium", 2)

    task_id = db.get_planner_tasks()[0]["id"]

    success, _ = db.add_rescheduled_session(
        task_id, "2027-01-10", 2
    )

    assert success is True

    sessions = db.get_rescheduled_sessions()

    assert len(sessions) == 1
    assert sessions[0]["name"] == "Math Homework"
    assert sessions[0]["subject"] == "Math"
    assert sessions[0]["date"] == "2027-01-10"
    assert sessions[0]["hours"] == 2


def test_invalid_rescheduled_sessions(user_db):
    assert db.add_rescheduled_session(
        999, "2027-01-10", 2
    )[0] is False

    assert db.add_rescheduled_session(
        1, "invalid-date", 2
    )[0] is False

    assert db.add_rescheduled_session(
        1, "2027-01-10", -3
    )[0] is False


def test_user_data_isolation(tmp_path, monkeypatch):
    monkeypatch.setenv("STUDYMATE_DATA_DIR", str(tmp_path))

    user_a = uuid.uuid4().hex
    user_b = uuid.uuid4().hex

    with db.user_database(user_a):
        db.init_db()

        db.add_planner_task("Private Task", "CS", "High", 3)

        task_id = db.get_planner_tasks()[0]["id"]

        db.add_rescheduled_session(
            task_id, "2027-01-15", 3
        )

    with db.user_database(user_b):
        db.init_db()

        assert db.get_planner_tasks() == []
        assert db.get_rescheduled_sessions() == []

    with db.user_database(user_a):
        assert len(db.get_planner_tasks()) == 1
        assert len(db.get_rescheduled_sessions()) == 1
