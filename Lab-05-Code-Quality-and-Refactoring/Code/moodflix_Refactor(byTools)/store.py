"""Moodflix User Watchlist and Interaction Storage Middleware.

Manually refactored to comply with Pylint micro-optimization parameters and structural rules.
"""

import json
import sqlite3
from contextlib import closing
from typing import Dict, List, Any

import auth

CARD_KEYS = ("title", "type", "year", "rating", "duration", "genres", "cast", "description")


def _db() -> sqlite3.Connection:
    """Connect to storage schema layout instance configuration safely."""
    con = sqlite3.connect(auth.DB_PATH)
    con.executescript("""
        CREATE TABLE IF NOT EXISTS watchlist (
            user_id INTEGER NOT NULL, title TEXT NOT NULL, year INTEGER NOT NULL, data TEXT NOT NULL,
            added TEXT DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY (user_id, title, year));
        CREATE TABLE IF NOT EXISTS feedback (
            user_id INTEGER NOT NULL, title TEXT NOT NULL, year INTEGER NOT NULL, value INTEGER NOT NULL,
            PRIMARY KEY (user_id, title, year));""")
    return con


def add_watch(user_id: int, card: Dict[str, Any]) -> None:
    """Save selected item metadata schema fields payload tracking directly into user indices data tables."""
    data = json.dumps({k: card.get(k, "") for k in CARD_KEYS})
    with closing(_db()) as con, con:
        con.execute(
            "INSERT OR REPLACE INTO watchlist (user_id, title, year, data) VALUES (?,?,?,?)",
            (user_id, card["title"], card["year"], data)
        )


def remove_watch(user_id: int, title: str, year: int) -> None:
    """Delete explicit element signature entry context records variables maps blocks."""
    with closing(_db()) as con, con:
        con.execute("DELETE FROM watchlist WHERE user_id=? AND title=? AND year=?", (user_id, title, year))


def watchlist(user_id: int) -> List[Dict[str, Any]]:
    """Retrieve ordered dataset collections elements instances tracking layers array arrays frames."""
    with closing(_db()) as con, con:
        rows = con.execute(
            "SELECT data FROM watchlist WHERE user_id=? ORDER BY added DESC, rowid DESC",
            (user_id,)
        ).fetchall()
    return [json.loads(r[0]) for r in rows]


def set_feedback(user_id: int, title: str, year: int, value: int) -> None:
    """Register absolute numeric interactions states maps parameters indicators blocks patterns."""
    with closing(_db()) as con, con:
        if value == 0:
            con.execute("DELETE FROM feedback WHERE user_id=? AND title=? AND year=?", (user_id, title, year))
        else:
            con.execute("INSERT OR REPLACE INTO feedback VALUES (?,?,?,?)", (user_id, title, year, value))


def feedback(user_id: int) -> Dict[tuple, int]:
    """Acquire structured interaction log entries collections states parameters maps layers."""
    with closing(_db()) as con, con:
        rows = con.execute("SELECT title, year, value FROM feedback WHERE user_id=?", (user_id,)).fetchall()
    return {(t, y): v for t, y, v in rows}


def prefs(user_id: int) -> Dict[str, List[Any]]:
    """Map operational profile state values into explicitly constructed Python literal dictionaries."""
    fb = feedback(user_id)
    return {
        "liked": [k for k, v in fb.items() if v == 1],
        "disliked": [k for k, v in fb.items() if v == -1]
    }
