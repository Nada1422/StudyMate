import sqlite3
from contextlib import contextmanager
from contextvars import ContextVar

from auth import user_database_path
from streamlit.runtime.scriptrunner import get_script_run_ctx

DB_NAME = "studymate.db"  # Legacy data / CLI and existing isolated tests only.
_active_db = ContextVar("studymate_active_db", default=None)


@contextmanager
def user_database(user_id):
    """Scope existing CRUD functions to this signed-in user's own SQLite file."""
    token = _active_db.set(str(user_database_path(user_id)))
    try:
        yield
    finally:
        _active_db.reset(token)


@contextmanager
def get_connection():
    active_path = _active_db.get()
    # Never fall back to the legacy shared file in a Streamlit callback.
    if active_path is None and get_script_run_ctx(suppress_warning=True) is not None:
        raise RuntimeError("Sign in to access your study database.")
    conn = sqlite3.connect(active_path or DB_NAME)
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        with conn:
            yield conn
    finally:
        conn.close()


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS subjects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL UNIQUE
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                subject_id INTEGER NOT NULL,
                deadline TEXT NOT NULL,

                priority TEXT NOT NULL
                    CHECK(priority IN ('Low', 'Medium', 'High')),

                status TEXT NOT NULL DEFAULT 'Pending'
                    CHECK(status IN (
                        'Pending',
                        'In Progress',
                        'Completed'
                    )),

                FOREIGN KEY (subject_id)
                    REFERENCES subjects(id)
                    ON DELETE RESTRICT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS study_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_id INTEGER NOT NULL,
                hours REAL NOT NULL CHECK(hours > 0),
                date TEXT NOT NULL,

                FOREIGN KEY (subject_id)
                    REFERENCES subjects(id)
                    ON DELETE RESTRICT
            )
        """)


# =========================
# SUBJECT MANAGEMENT
# =========================

def add_subject(code, name):
    code = code.strip().upper()
    name = name.strip()

    if not code or not name:
        return False, "Please enter both subject code and name."

    try:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO subjects (code, name)
                VALUES (?, ?)
                """,
                (code, name)
            )

        return True, f"{code} - {name} added successfully!"

    except sqlite3.IntegrityError:
        return False, "Subject code or name already exists!"


def get_subjects():
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, code, name
            FROM subjects
            ORDER BY code
            """
        ).fetchall()

    return rows


def update_subject(subject_id, code, name):
    code = code.strip().upper()
    name = name.strip()

    if not code or not name:
        return False, "Please enter both subject code and name."

    try:
        with get_connection() as conn:
            cursor = conn.execute(
                """
                UPDATE subjects
                SET code = ?, name = ?
                WHERE id = ?
                """,
                (code, name, subject_id)
            )

            if cursor.rowcount == 0:
                return False, "Subject not found."

        return True, "Subject updated successfully!"

    except sqlite3.IntegrityError:
        return False, "Subject code or name already exists!"


def delete_subject(subject_id):
    try:
        with get_connection() as conn:
            cursor = conn.execute(
                """
                DELETE FROM subjects
                WHERE id = ?
                """,
                (subject_id,)
            )

            if cursor.rowcount == 0:
                return False, "Subject not found."

        return True, "Subject deleted successfully!"

    except sqlite3.IntegrityError:
        return False, (
            "Cannot delete this subject because it has "
            "associated tasks. Delete its tasks first."
        )


# =========================
# TASK MANAGEMENT
# =========================

def add_task(title, description, subject_id, deadline, priority):
    title = title.strip()
    description = description.strip()

    if not title:
        return False, "Task title is required."

    if not deadline:
        return False, "Deadline is required."

    try:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO tasks
                (title, description, subject_id, deadline, priority)
                VALUES (?, ?, ?, ?, ?)
                """,
                (title, description, subject_id, deadline, priority)
            )

        return True, "Task added successfully!"

    except sqlite3.IntegrityError:
        return False, "Invalid subject or task data."


def get_tasks():
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT
                tasks.id,
                tasks.title,
                tasks.description,
                tasks.subject_id,
                subjects.code,
                subjects.name,
                tasks.deadline,
                tasks.priority,
                tasks.status

            FROM tasks

            JOIN subjects
                ON tasks.subject_id = subjects.id

            ORDER BY
                datetime(tasks.deadline) ASC,

                CASE tasks.priority
                    WHEN 'High' THEN 1
                    WHEN 'Medium' THEN 2
                    WHEN 'Low' THEN 3
                END ASC
            """
        ).fetchall()

    return rows


def update_task(
    task_id,
    title,
    description,
    subject_id,
    deadline,
    priority,
    status
):
    title = title.strip()
    description = description.strip()

    if not title:
        return False, "Task title is required."

    if not deadline:
        return False, "Deadline is required."

    try:
        with get_connection() as conn:
            cursor = conn.execute(
                """
                UPDATE tasks

                SET
                    title = ?,
                    description = ?,
                    subject_id = ?,
                    deadline = ?,
                    priority = ?,
                    status = ?

                WHERE id = ?
                """,
                (
                    title,
                    description,
                    subject_id,
                    deadline,
                    priority,
                    status,
                    task_id
                )
            )

            if cursor.rowcount == 0:
                return False, "Task not found."

        return True, "Task updated successfully!"

    except sqlite3.IntegrityError:
        return False, "Invalid task data."


def delete_task(task_id):
    with get_connection() as conn:
        cursor = conn.execute(
            """
            DELETE FROM tasks
            WHERE id = ?
            """,
            (task_id,)
        )

        if cursor.rowcount == 0:
            return False, "Task not found."

    return True, "Task deleted successfully!"


# =========================
# STUDY SESSIONS MANAGEMENT
# =========================

def add_study_session(subject_id, hours, date):
    try:
        hours = float(hours)

        if hours <= 0:
            return False, "Hours must be greater than zero."

        if not date:
            return False, "Date is required."

        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO study_sessions
                (subject_id, hours, date)
                VALUES (?, ?, ?)
                """,
                (subject_id, hours, date)
            )

        return True, "Study session added successfully!"

    except (ValueError, TypeError):
        return False, "Invalid hours value."

    except sqlite3.IntegrityError:
        return False, "Invalid subject or session data."


def get_study_sessions():
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT
                subjects.name AS subject,
                study_sessions.hours AS hours,
                study_sessions.date AS date

            FROM study_sessions

            JOIN subjects
                ON study_sessions.subject_id = subjects.id

            ORDER BY study_sessions.date ASC
            """
        ).fetchall()

    return [
        {
            "subject": row[0],
            "hours": row[1],
            "date": row[2]
        }
        for row in rows
    ]
