"""Local authentication for StudyMate (SQLite + salted password hashes)."""
import hashlib
import hmac
import os
import re
import secrets
import sqlite3
import time
import uuid
from contextlib import closing
from pathlib import Path

PASSWORD_ITERATIONS = 600_000
MIN_PASSWORD_LENGTH = 15
MAX_PASSWORD_LENGTH = 128
MAX_FAILED_ATTEMPTS = 5
LOCKOUT_SECONDS = 60
EMAIL_PATTERN = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
AUTH_SESSION_KEY = "studymate_user"


def data_directory():
    # Production must configure a private persistent location.
    path = Path(os.environ.get("STUDYMATE_DATA_DIR", Path(__file__).resolve().parent / ".studymate_data"))
    path.mkdir(parents=True, exist_ok=True, mode=0o700)
    return path


def account_connection():
    conn = sqlite3.connect(data_directory() / "accounts.sqlite3", timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def init_auth_db():
    with closing(account_connection()) as conn, conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                salt BLOB NOT NULL,
                password_hash BLOB NOT NULL,
                iterations INTEGER NOT NULL,
                failed_attempts INTEGER NOT NULL DEFAULT 0,
                locked_until REAL NOT NULL DEFAULT 0
            )
        """)


def normalize_email(email):
    return email.strip().lower()


def hash_password(password, salt, iterations=PASSWORD_ITERATIONS):
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)


def register_user(name, email, password, confirm_password):
    """Return (success, message); never return or store a plaintext password."""
    name = name.strip()
    email = normalize_email(email)
    if not (1 <= len(name) <= 100):
        return False, "Enter a name (1–100 characters)."
    if len(email) > 254 or not EMAIL_PATTERN.fullmatch(email):
        return False, "Enter a valid email address."
    if not MIN_PASSWORD_LENGTH <= len(password) <= MAX_PASSWORD_LENGTH:
        return False, f"Use a password with {MIN_PASSWORD_LENGTH}–{MAX_PASSWORD_LENGTH} characters."
    if password != confirm_password:
        return False, "Passwords do not match."
    salt = secrets.token_bytes(16)
    digest = hash_password(password, salt)
    init_auth_db()
    try:
        with closing(account_connection()) as conn, conn:
            conn.execute(
                "INSERT INTO users (id, name, email, salt, password_hash, iterations) VALUES (?, ?, ?, ?, ?, ?)",
                (uuid.uuid4().hex, name, email, salt, digest, PASSWORD_ITERATIONS),
            )
    except sqlite3.IntegrityError:
        return False, "Unable to create an account with this email. Try signing in."
    return True, "Account created. Please sign in."


def authenticate_user(email, password):
    """Return a safe user dict on success; otherwise None."""
    email = normalize_email(email)
    if len(email) > 254 or not (1 <= len(password) <= MAX_PASSWORD_LENGTH):
        return None
    init_auth_db()
    now = time.time()
    # Serialize attempt updates for a single small local SQLite deployment.
    with closing(account_connection()) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if row is None:
            # Spend comparable hashing time for unknown accounts.
            hash_password(password, bytes(16))
            return None
        if row["locked_until"] > now:
            return None
        digest = hash_password(password, row["salt"], row["iterations"])
        if not hmac.compare_digest(digest, row["password_hash"]):
            attempts = 1 if row["locked_until"] else row["failed_attempts"] + 1
            locked_until = now + LOCKOUT_SECONDS if attempts >= MAX_FAILED_ATTEMPTS else 0
            conn.execute("UPDATE users SET failed_attempts = ?, locked_until = ? WHERE id = ?",
                         (attempts, locked_until, row["id"]))
            return None
        conn.execute("UPDATE users SET failed_attempts = 0, locked_until = 0 WHERE id = ?", (row["id"],))
        return {"id": row["id"], "name": row["name"], "email": row["email"]}


def user_database_path(user_id):
    """Only server-generated UUIDs may choose a database file."""
    if not isinstance(user_id, str) or not re.fullmatch(r"[0-9a-f]{32}", user_id):
        raise ValueError("Invalid account identifier.")
    directory = data_directory() / "users"
    directory.mkdir(exist_ok=True, mode=0o700)
    return directory / f"{user_id}.sqlite3"
