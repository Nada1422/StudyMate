import sqlite3

import pytest

import auth
import database as db

PASSWORD = "correct horse battery staple"


@pytest.fixture(autouse=True)
def isolated_data(tmp_path, monkeypatch):
    monkeypatch.setenv("STUDYMATE_DATA_DIR", str(tmp_path / "private"))
    monkeypatch.setattr(db, "DB_NAME", str(tmp_path / "legacy.db"))


def create_account(name="Nada", email="nada@example.test"):
    success, message = auth.register_user(name, email, PASSWORD, PASSWORD)
    assert success, message
    return auth.authenticate_user(email, PASSWORD)


def test_register_and_sign_in():
    user = create_account()
    assert user["name"] == "Nada"
    assert user["email"] == "nada@example.test"
    assert set(user) == {"id", "name", "email"}
    assert auth.authenticate_user(" NADA@example.test ", PASSWORD) == user


def test_invalid_registration():
    for args in [
        ("", "valid@example.test", PASSWORD, PASSWORD),
        ("Nada", "not-an-email", PASSWORD, PASSWORD),
        ("Nada", "valid@example.test", "short", "short"),
        ("Nada", "valid@example.test", PASSWORD, "different password"),
        ("Nada", "valid@example.test", "x" * 129, "x" * 129),
    ]:
        assert not auth.register_user(*args)[0]


def test_duplicate_email_case_insensitive():
    create_account()
    assert not auth.register_user("Other", "NADA@example.test", PASSWORD, PASSWORD)[0]


def test_wrong_password_and_unknown_user():
    create_account()
    assert auth.authenticate_user("nada@example.test", "wrong password") is None
    assert auth.authenticate_user("unknown@example.test", PASSWORD) is None


def test_salted_hashes_not_plaintext():
    create_account()
    create_account("Other", "other@example.test")
    with sqlite3.connect(auth.data_directory() / "accounts.sqlite3") as conn:
        rows = conn.execute("SELECT salt, password_hash, iterations FROM users ORDER BY email").fetchall()
    assert len(rows) == 2
    assert rows[0][0] != rows[1][0]
    assert rows[0][1] != rows[1][1]
    for salt, digest, iterations in rows:
        assert len(salt) == 16
        assert digest != PASSWORD.encode()
        assert digest == auth.hash_password(PASSWORD, salt, iterations)
        assert iterations >= 600_000


def test_temporary_lockout_and_recovery(monkeypatch):
    create_account()
    monkeypatch.setattr(auth.time, "time", lambda: 1000.0)
    for _ in range(auth.MAX_FAILED_ATTEMPTS):
        assert auth.authenticate_user("nada@example.test", "wrong password") is None
    assert auth.authenticate_user("nada@example.test", PASSWORD) is None
    monkeypatch.setattr(auth.time, "time", lambda: 1000.0 + auth.LOCKOUT_SECONDS + 1)
    assert auth.authenticate_user("nada@example.test", PASSWORD) is not None


def test_sql_injection_like_email_is_not_interpreted():
    create_account()
    assert auth.authenticate_user("' OR 1=1 --", PASSWORD) is None


def test_per_user_database_isolation_and_persistence():
    first = create_account()
    second = create_account("Other", "other@example.test")
    db.init_db()
    assert db.add_subject("LEGACY", "Legacy shared subject")[0]
    with db.user_database(first["id"]):
        db.init_db()
        assert db.get_subjects() == []
        assert db.add_subject("CS101", "First student's course")[0]
        subject_id = db.get_subjects()[0][0]
        assert db.add_task("Private task", "", subject_id, "2027-01-01", "High")[0]
        assert db.add_study_session(subject_id, 2, "2026-12-21")[0]
    with db.user_database(second["id"]):
        db.init_db()
        assert db.get_subjects() == []
        assert db.get_tasks() == []
        assert db.get_study_sessions() == []
        assert db.add_subject("CS101", "Second student's course")[0]
    with db.user_database(first["id"]):
        assert db.get_subjects()[0][2] == "First student's course"
        assert db.get_tasks()[0][1] == "Private task"
        assert db.get_study_sessions()[0]["hours"] == 2
    assert db.get_subjects()[0][1] == "LEGACY"


def test_invalid_account_path_rejected():
    with pytest.raises(ValueError):
        auth.user_database_path("../../outside")


def test_streamlit_database_fails_closed_without_user_scope(monkeypatch):
    monkeypatch.setattr(db, "get_script_run_ctx", lambda **kwargs: object())
    with pytest.raises(RuntimeError, match="Sign in"):
        db.get_subjects()
