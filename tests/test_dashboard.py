from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

import auth
import dashboard as d
import database

APP = str(Path(__file__).resolve().parents[1] / "app.py")
PASSWORD = "correct horse battery staple"
NOW = datetime(2026, 12, 21, 12, 0)

# Neutral test accounts: the dashboard must show whatever name was registered.
USER_A = ("Test Student A", "student.a@example.test")
USER_B = ("Test Student B", "student.b@example.test")


def task(title, deadline, status="Pending", priority="High"):
    # (id, title, description, subject_id, code, subject, deadline, priority, status)
    return (1, title, "", 1, "CS101", "Computer Science", deadline, priority, status)


def sessions(*rows):
    return pd.DataFrame(
        [{"subject": "CS", "hours": h, "date": day} for day, h in rows]
    )


def test_summarize_tasks_counts_each_state():
    tasks = [
        task("done", "2026-12-01T10:00", "Completed"),
        task("late", "2026-12-20T10:00"),
        task("soon", "2026-12-23T10:00", "In Progress"),
        task("later", "2027-01-30T10:00"),
    ]
    s = d.summarize_tasks(tasks, now=NOW)
    assert s["total"] == 4
    assert s["completed"] == 1
    assert s["overdue"] == 1
    assert s["due_soon"] == 1
    assert s["in_progress"] == 1
    assert s["pending"] == 2
    assert s["progress"] == 25.0


def test_summarize_tasks_empty():
    s = d.summarize_tasks([], now=NOW)
    assert s["total"] == 0 and s["progress"] == 0.0


def test_completed_task_is_never_overdue():
    s = d.summarize_tasks([task("old", "2020-01-01T10:00", "Completed")], now=NOW)
    assert s["overdue"] == 0


def test_invalid_deadline_is_ignored():
    s = d.summarize_tasks([task("bad", "not a date")], now=NOW)
    assert s["overdue"] == 0 and s["due_soon"] == 0
    assert d.get_upcoming_tasks([task("bad", "not a date")], now=NOW) == []


def test_upcoming_tasks_sorted_limited_and_skip_completed():
    tasks = [
        task("c", "2026-12-30T09:00"),
        task("a", "2026-12-22T09:00"),
        task("done", "2026-12-21T09:00", "Completed"),
        task("b", "2026-12-25T09:00"),
    ]
    result = d.get_upcoming_tasks(tasks, limit=2, now=NOW)
    assert [r["Task"] for r in result] == ["a", "b"]
    assert result[0]["Days Left"] == 1
    assert result[0]["Subject"] == "CS101"
    assert result[0]["Deadline"] == "Dec 22, 09:00"


def test_hours_this_week_starts_on_monday():
    # 2026-12-21 is a Monday
    df = sessions(("2026-12-20", 5), ("2026-12-21", 2), ("2026-12-22", 1.5))
    assert d.get_hours_this_week(df, today=date(2026, 12, 23)) == 3.5
    assert d.get_hours_this_week(None, today=date(2026, 12, 23)) == 0.0


def test_current_streak():
    df = sessions(("2026-12-19", 1), ("2026-12-20", 1), ("2026-12-21", 1))
    assert d.get_current_streak(df, today=date(2026, 12, 21)) == 3
    # no session today yet: the streak that ended yesterday still counts
    assert d.get_current_streak(df, today=date(2026, 12, 22)) == 3
    assert d.get_current_streak(df, today=date(2026, 12, 24)) == 0
    assert d.get_current_streak(None, today=date(2026, 12, 24)) == 0


def test_recent_daily_hours_fills_missing_days():
    df = sessions(("2026-12-21", 2), ("2026-12-21", 1))
    out = d.get_recent_daily_hours(df, days=3, today=date(2026, 12, 21))
    assert list(out["hours"]) == [0.0, 0.0, 3.0]
    assert len(out) == 3


# ---------------------------------------------------------------------------
# Page tests: everything on the dashboard must come from the signed-in
# account's own database, never from hard-coded values.
# ---------------------------------------------------------------------------
def make_user(name, email):
    ok, _ = auth.register_user(name, email, PASSWORD, PASSWORD)
    assert ok
    return auth.authenticate_user(email, PASSWORD)


def iso(day, hour=10):
    return datetime.combine(day, datetime.min.time()).replace(hour=hour).isoformat(
        timespec="minutes"
    )


def seed_study_data(user):
    """Write real rows into this user's own database (via the app's own functions)."""
    today = date.today()
    with database.user_database(user["id"]):
        database.init_db()
        database.add_subject("CS101", "Computer Science")
        sid = database.get_subjects()[0][0]
        database.add_task("Finished", "", sid, iso(today - timedelta(days=5)), "Low")
        database.add_task("Late", "", sid, iso(today - timedelta(days=1)), "High")
        database.add_task("Soon", "", sid, iso(today + timedelta(days=2)), "Medium")
        done = [t for t in database.get_tasks() if t[1] == "Finished"][0]
        database.update_task(done[0], done[1], done[2], done[3], done[6], done[7], "Completed")
        database.add_study_session(sid, 2.5, today.isoformat())


def open_home(user):
    at = AppTest.from_file(APP, default_timeout=30)
    at.session_state[auth.AUTH_SESSION_KEY] = user
    return at.run(timeout=30)


def metrics(at):
    return {m.label: m.value for m in at.metric}


def test_home_greets_the_signed_in_user_by_their_registered_name(tmp_path, monkeypatch):
    monkeypatch.setenv("STUDYMATE_DATA_DIR", str(tmp_path / "private"))
    user = make_user(*USER_A)
    at = open_home(user)
    assert not at.exception
    assert any(f"Welcome back, {USER_A[0]}" in h.value for h in at.header)


def test_home_numbers_come_from_the_users_database(tmp_path, monkeypatch):
    monkeypatch.setenv("STUDYMATE_DATA_DIR", str(tmp_path / "private"))
    user = make_user(*USER_A)
    seed_study_data(user)

    at = open_home(user)
    assert not at.exception
    m = metrics(at)
    assert m["Overall Completion Progress"] == "33.3%"   # 1 of 3 tasks completed
    assert m["Overdue Tasks"] == "1"
    assert m[f"Due in {d.DUE_SOON_DAYS} Days"] == "1"
    assert m["Hours This Week"] == "2.5"
    assert m["Study Streak (days)"] == "1"


def test_each_user_sees_only_their_own_dashboard(tmp_path, monkeypatch):
    monkeypatch.setenv("STUDYMATE_DATA_DIR", str(tmp_path / "private"))
    user_a = make_user(*USER_A)
    user_b = make_user(*USER_B)
    seed_study_data(user_a)          # only A has data

    at_b = open_home(user_b)
    assert not at_b.exception
    assert any(f"Welcome back, {USER_B[0]}" in h.value for h in at_b.header)
    m = metrics(at_b)
    assert m["Overall Completion Progress"] == "0.0%"
    assert m["Overdue Tasks"] == "0"
    assert m["Hours This Week"] == "0.0"


def test_home_page_after_real_register_and_sign_in(tmp_path, monkeypatch):
    """Full flow through the real forms, as a new user would do it."""
    monkeypatch.setenv("STUDYMATE_DATA_DIR", str(tmp_path / "private"))
    name, email = USER_A
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.text_input(key="register_name").set_value(name)
    at.text_input(key="register_email").set_value(email)
    at.text_input(key="register_password").set_value(PASSWORD)
    at.text_input(key="register_confirm").set_value(PASSWORD)
    [b] = [b for b in at.button if b.label == "Create Account"]
    at = b.click().run(timeout=30)
    at.text_input(key="signin_email").set_value(email)
    at.text_input(key="signin_password").set_value(PASSWORD)
    [b] = [b for b in at.button if b.label == "Sign In"]
    at = b.click().run(timeout=30)

    assert not at.exception
    assert any(f"Welcome back, {name}" in h.value for h in at.header)
    # a brand-new account has no data yet, so the page must show empty states, not samples
    assert metrics(at)["Overall Completion Progress"] == "0.0%"
    assert any("Start by adding a subject" in i.value for i in at.info)
