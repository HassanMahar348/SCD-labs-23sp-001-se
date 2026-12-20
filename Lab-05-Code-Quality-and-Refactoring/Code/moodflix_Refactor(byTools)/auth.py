"""Moodflix Access Identity Authorization Processing Middleware.

Handles parameter mapping validation thresholds and SQLite user registrations securely.
"""

import hashlib
import hmac
import os
import re
import secrets
import sqlite3
import time
from contextlib import closing
from datetime import date
from typing import Dict, Tuple, Any

DB_PATH: str = os.path.join(os.path.dirname(os.path.abspath(__file__)), "moodflix_users.db")
ITERATIONS: int = 200_000
MAX_TRIES: int = 5
LOCK_SECONDS: int = 60

# Fixed Mypy validation assignment metrics constraint footprint
_failed: Dict[str, Tuple[int, float]] = {}


class AuthError(Exception):
    """Exception class identifying authentication execution flow bounds issues."""


def _db() -> sqlite3.Connection:
    """Instantiate a local platform schema container workspace configuration."""
    con = sqlite3.connect(DB_PATH)
    con.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE COLLATE NOCASE,
        email TEXT NOT NULL UNIQUE COLLATE NOCASE,
        salt BLOB NOT NULL, pw_hash BLOB NOT NULL, birth_date TEXT NOT NULL,
        created TEXT DEFAULT CURRENT_TIMESTAMP)""")
    return con


def _hash(password: str, salt: bytes) -> bytes:
    """Calculate the underlying pbkdf2 validation checksum footprint."""
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)


def age_from(birth_date: str) -> int:
    """Process absolute system date distance variables accurately."""
    b = date.fromisoformat(birth_date)
    t = date.today()
    return t.year - b.year - ((t.month, t.day) < (b.month, b.day))


def signup(username: str, email: str, birth_date: str, password: str, confirm: str) -> Dict[str, Any]:
    """Register verified candidate attributes profiles data subsets into local system indices."""
    username, email, birth_date = username.strip(), email.strip(), birth_date.strip()
    if not re.fullmatch(r"[A-Za-z0-9_]{3,20}", username):
        raise AuthError("Username must be 3-20 characters: letters, digits or _ only.")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise AuthError("Please enter a valid email address.")
    try:
        age = age_from(birth_date)
    except ValueError as exc:
        raise AuthError("Date of birth must look like 2005-08-21 (year-month-day).") from exc
    if not 5 <= age <= 120:
        raise AuthError("Please enter a real date of birth.")
    if len(password) < 8 or not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        raise AuthError("Password needs at least 8 characters, with a letter and a digit.")
    if password != confirm:
        raise AuthError("Passwords do not match.")

    salt = secrets.token_bytes(16)
    with _db() as con:
        try:
            cur = con.execute(
                "INSERT INTO users (username, email, salt, pw_hash, birth_date) VALUES (?,?,?,?,?)",
                (username, email, salt, _hash(password, salt), birth_date)
            )
        except sqlite3.IntegrityError as exc:
            taken = con.execute("SELECT 1 FROM users WHERE username = ?", (username,)).fetchone()
            msg = "That username is already taken." if taken else "That email is already registered."
            raise AuthError(msg) from exc
            
    return {"id": cur.lastrowid, "username": username, "email": email, "age": age}


def login(identifier: str, password: str) -> Dict[str, Any]:
    """Execute authenticated profile context match mapping checks routines safely."""
    key = identifier.strip().lower()
    count, last = _failed.get(key, (0, 0.0))
    if count >= MAX_TRIES and time.time() - last < LOCK_SECONDS:
        rem = int(LOCK_SECONDS - (time.time() - last)) + 1
        raise AuthError(f"Too many wrong attempts. Try again in {rem} seconds.")
    if not key or not password:
        raise AuthError("Please enter your username/email and password.")

    with closing(_db()) as con, con:
        row = con.execute(
            "SELECT id, username, email, salt, pw_hash, birth_date FROM users "
            "WHERE username = ? OR email = ?", (key, key)
        ).fetchone()
        
    salt = row[3] if row else b"\x00" * 16
    ok = hmac.compare_digest(_hash(password, salt), row[4] if row else b"\x00" * 32) and row is not None
    
    if not ok:
        _failed[key] = (count + 1 if time.time() - last < LOCK_SECONDS or count < MAX_TRIES else 1, time.time())
        raise AuthError("Wrong username/email or password.")
        
    _failed.pop(key, None)
    return {"id": row[0], "username": row[1], "email": row[2], "age": age_from(row[5])}
