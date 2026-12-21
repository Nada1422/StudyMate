"""Integration tests: sign in, then use the real Streamlit app.

Every test uses a temporary data folder, so no real accounts or study data
are touched. The page list is read from the sidebar menu, so pages added by
other members are tested automatically.
"""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")
PASSWORD = "correct horse battery staple"


def click(at, label):
    matches = [b for b in at.button if b.label == label]
    assert len(matches) == 1, f"Expected one '{label}' button, got {len(matches)}"
    return matches[0].click().run(timeout=30)


def sign_in_new_user(monkeypatch, tmp_path, email="student@example.test"):
    monkeypatch.setenv("STUDYMATE_DATA_DIR", str(tmp_path / "private"))
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.text_input(key="register_name").set_value("Student")
    at.text_input(key="register_email").set_value(email)
    at.text_input(key="register_password").set_value(PASSWORD)
    at.text_input(key="register_confirm").set_value(PASSWORD)
    at = click(at, "Create Account")
    at.text_input(key="signin_email").set_value(email)
    at.text_input(key="signin_password").set_value(PASSWORD)
    return click(at, "Sign In")


def navigate(at, page):
    [menu] = [w for w in at.selectbox if w.label == "Navigation"]
    return menu.set_value(page).run(timeout=30)


def test_app_requires_sign_in():
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    assert not at.sidebar.selectbox  # no navigation before signing in


def test_every_page_opens_after_sign_in(monkeypatch, tmp_path):
    at = sign_in_new_user(monkeypatch, tmp_path)
    assert not at.exception

    [menu] = [w for w in at.selectbox if w.label == "Navigation"]
    pages = list(menu.options)
    assert "Home" in pages and "Study Planner" in pages

    for page in pages:
        at = navigate(at, page)
        assert not at.exception, f"Page '{page}' crashed"


def test_logging_a_study_session_updates_analytics(monkeypatch, tmp_path):
    at = sign_in_new_user(monkeypatch, tmp_path)

    [menu] = [w for w in at.selectbox if w.label == "Navigation"]
    if "Analytics" not in menu.options:
        pytest.skip("The Analytics page is not merged into this branch yet.")

    at = navigate(at, "Subject Management")
    [code] = [w for w in at.text_input if w.label == "Subject Code"]
    [name] = [w for w in at.text_input if w.label == "Subject Name"]
    code.set_value("CS101")
    name.set_value("Computer Science")
    at = click(at, "Add Subject")
    assert not at.exception

    at = navigate(at, "Analytics")
    assert not at.exception
    [hours] = [w for w in at.number_input if w.label == "Hours studied"]
    hours.set_value(2.5)
    at = click(at, "Save session")

    assert not at.exception
    assert any("Study session added" in s.value for s in at.success)
    metrics = {m.label: m.value for m in at.metric}
    assert metrics["Total Study Hours"] == "2.5"
