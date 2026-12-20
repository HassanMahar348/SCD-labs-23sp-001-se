"""Moodflix accounts: sign-up, login and password hashing.

Uses SQLite from the standard library.
"""
from __future__ import annotations

import hashlib
import hmac
import os
import re
import secrets
import sqlite3
import time
from datetime import date

DB_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "moodflix_users.db"
)
ITERATIONS = 200_000
MAX_TRIES, LOCK_SECONDS = 5, 60
MIN_AGE, MAX_AGE = 5, 120
SALT_BYTES, HASH_BYTES = 16, 32
USERNAME_RE = re.compile(r"[A-Za-z0-9_]{3,20}")
EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")

# login name -> (failed count, time of last failure)
_failed: dict[str, tuple[int, float]] = {}


class AuthError(Exception):
    """A problem the user can fix; its message is shown on screen."""


def _db():
    """Open the user database, creating the users table if needed."""
    con = sqlite3.connect(DB_PATH)
    con.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE COLLATE NOCASE,
        email TEXT NOT NULL UNIQUE COLLATE NOCASE,
        salt BLOB NOT NULL, pw_hash BLOB NOT NULL, birth_date TEXT NOT NULL,
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")
    return con


def _hash(password, salt):
    """Return the PBKDF2-SHA256 hash of a password."""
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, ITERATIONS
    )


def age_from(birth_date):
    """Return the age in whole years for a YYYY-MM-DD birth date."""
    born, today = date.fromisoformat(birth_date), date.today()
    return (
        today.year - born.year
        - ((today.month, today.day) < (born.month, born.day))
    )


def _validate_signup(username, email, birth_date, password, confirm):
    """Check every sign-up field; return the age or raise AuthError."""
    if not USERNAME_RE.fullmatch(username):
        raise AuthError(
            "Username must be 3-20 characters: letters, digits or _ only."
        )
    if not EMAIL_RE.fullmatch(email):
        raise AuthError("Please enter a valid email address.")
    try:
        age = age_from(birth_date)
    except ValueError as exc:
        raise AuthError(
            "Date of birth must look like 2005-08-21 (year-month-day)."
        ) from exc
    if not MIN_AGE <= age <= MAX_AGE:
        raise AuthError("Please enter a real date of birth.")
    if (len(password) < 8 or not re.search(r"[A-Za-z]", password)
            or not re.search(r"\d", password)):
        raise AuthError(
            "Password needs at least 8 characters, with a letter and a digit."
        )
    if password != confirm:
        raise AuthError("Passwords do not match.")
    return age


def signup(username, email, birth_date, password, confirm):
    """Create an account and return its public details as a dict."""
    username, email = username.strip(), email.strip()
    birth_date = birth_date.strip()
    age = _validate_signup(username, email, birth_date, password, confirm)

    salt = secrets.token_bytes(SALT_BYTES)
    with _db() as con:
        try:
            cur = con.execute(
                "INSERT INTO users (username, email, salt, pw_hash, "
                "birth_date) VALUES (?,?,?,?,?)",
                (username, email, salt, _hash(password, salt), birth_date),
            )
        except sqlite3.IntegrityError as exc:
            taken = con.execute(
                "SELECT 1 FROM users WHERE username = ?", (username,)
            ).fetchone()
            raise AuthError(
                "That username is already taken." if taken
                else "That email is already registered."
            ) from exc
    return {
        "id": cur.lastrowid, "username": username, "email": email,
        "age": age,
    }


def _check_lockout(key):
    """Raise AuthError while a login name is locked; return its fail count."""
    count, last = _failed.get(key, (0, 0))
    if count >= MAX_TRIES and time.time() - last < LOCK_SECONDS:
        wait = int(LOCK_SECONDS - (time.time() - last)) + 1
        raise AuthError(
            f"Too many wrong attempts. Try again in {wait} seconds."
        )
    return count


def _record_failure(key, count):
    """Remember one more failed login for this name."""
    last = _failed.get(key, (0, 0))[1]
    recent = time.time() - last < LOCK_SECONDS
    _failed[key] = (count + 1 if recent or count < MAX_TRIES else 1,
                    time.time())


def login(identifier, password):
    """Check a login and return the user's public details as a dict."""
    key = identifier.strip().lower()
    count = _check_lockout(key)
    if not key or not password:
        raise AuthError("Please enter your username/email and password.")

    with _db() as con:
        row = con.execute(
            "SELECT id, username, email, salt, pw_hash, birth_date "
            "FROM users WHERE username = ? OR email = ?", (key, key),
        ).fetchone()
    # Hash anyway so timing does not reveal which names exist.
    salt = row[3] if row else b"\x00" * SALT_BYTES
    expected = row[4] if row else b"\x00" * HASH_BYTES
    ok = hmac.compare_digest(_hash(password, salt), expected) and row
    if not ok:
        _record_failure(key, count)
        raise AuthError("Wrong username/email or password.")
    _failed.pop(key, None)
    return {
        "id": row[0], "username": row[1], "email": row[2],
        "age": age_from(row[5]),
    }
