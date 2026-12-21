"""Exercise the actual Streamlit app with temporary databases (no real users)."""
from pathlib import Path
from streamlit.testing.v1 import AppTest
import auth

APP = str(Path(__file__).resolve().parents[1] / "app.py")
PASSWORD = "correct horse battery staple"


def click(at, label):
    matches = [b for b in at.button if b.label == label]
    assert len(matches) == 1, f"Expected one {label} button; got {len(matches)}"
    return matches[0].click().run(timeout=30)


def register(at, name, email):
    at.text_input(key="register_name").set_value(name)
    at.text_input(key="register_email").set_value(email)
    at.text_input(key="register_password").set_value(PASSWORD)
    at.text_input(key="register_confirm").set_value(PASSWORD)
    return click(at, "Create Account")


def sign_in(at, email, password=PASSWORD):
    at.text_input(key="signin_email").set_value(email)
    at.text_input(key="signin_password").set_value(password)
    return click(at, "Sign In")


def nav(at, page):
    [widget] = [w for w in at.selectbox if w.label == "Navigation"]
    return widget.set_value(page).run(timeout=30)


def test_registration_signin_private_pages_and_logout(tmp_path, monkeypatch):
    monkeypatch.setenv("STUDYMATE_DATA_DIR", str(tmp_path / "private"))
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    assert not at.sidebar.selectbox
    at = register(at, "Nada", "nada@example.test")
    assert any("Account created" in s.value for s in at.success)
    at = sign_in(at, "nada@example.test", "wrong password")
    assert at.error and not at.sidebar.selectbox
    at = sign_in(at, "nada@example.test")
    assert not at.exception
    assert at.session_state[auth.AUTH_SESSION_KEY]["name"] == "Nada"
    assert at.sidebar.selectbox[0].value == "Home"
    for page in ("Subject Management", "Task Management", "Study Planner", "Home"):
        at = nav(at, page)
        assert not at.exception, f"Error on {page}"
    at.session_state["planner_tasks"] = [{"name": "private task"}]
    at = click(at, "Sign Out")
    assert not at.exception
    assert not at.sidebar.selectbox
    assert auth.AUTH_SESSION_KEY not in at.session_state
    assert "planner_tasks" not in at.session_state
    assert at.text_input(key="signin_email") is not None


def test_two_signed_in_users_do_not_share_subjects(tmp_path, monkeypatch):
    monkeypatch.setenv("STUDYMATE_DATA_DIR", str(tmp_path / "private"))
    first = AppTest.from_file(APP, default_timeout=30).run()
    first = register(first, "First", "first@example.test")
    first = sign_in(first, "first@example.test")
    first = nav(first, "Subject Management")
    for label, value in [("Subject Code", "CS101"), ("Subject Name", "First private course")]:
        [widget] = [w for w in first.text_input if w.label == label]
        widget.set_value(value)
    first = click(first, "Add Subject")
    assert not first.exception
    assert any("First private course" in element.value for element in first.markdown)
    second = AppTest.from_file(APP, default_timeout=30).run()
    second = register(second, "Second", "second@example.test")
    second = sign_in(second, "second@example.test")
    second = nav(second, "Subject Management")
    assert not second.exception
    assert any("No subjects yet" in msg.value for msg in second.info)
    assert not any("First private course" in element.value for element in second.markdown)
    first = first.run(timeout=30)
    assert any("First private course" in element.value for element in first.markdown)
