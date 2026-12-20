"""Per-user data: watchlist and like/dislike feedback.

Stored in the same SQLite file as the accounts.
"""
import json
import sqlite3
from contextlib import closing

import auth

CARD_KEYS = (
    "title", "type", "year", "rating", "duration", "genres", "cast",
    "description",
)
LIKE, DISLIKE, CLEAR = 1, -1, 0     # values stored in the feedback table

SCHEMA = """
    CREATE TABLE IF NOT EXISTS watchlist (
        user_id INTEGER NOT NULL, title TEXT NOT NULL,
        year INTEGER NOT NULL, data TEXT NOT NULL,
        added TEXT DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (user_id, title, year));
    CREATE TABLE IF NOT EXISTS feedback (
        user_id INTEGER NOT NULL, title TEXT NOT NULL,
        year INTEGER NOT NULL, value INTEGER NOT NULL,
        PRIMARY KEY (user_id, title, year));"""
SQL_ADD_WATCH = (
    "INSERT OR REPLACE INTO watchlist (user_id, title, year, data) "
    "VALUES (?,?,?,?)"
)
SQL_REMOVE_WATCH = (
    "DELETE FROM watchlist WHERE user_id=? AND title=? AND year=?"
)
SQL_WATCHLIST = (
    "SELECT data FROM watchlist WHERE user_id=? "
    "ORDER BY added DESC, rowid DESC"
)
SQL_SET_FEEDBACK = "INSERT OR REPLACE INTO feedback VALUES (?,?,?,?)"
SQL_CLEAR_FEEDBACK = (
    "DELETE FROM feedback WHERE user_id=? AND title=? AND year=?"
)
SQL_FEEDBACK = "SELECT title, year, value FROM feedback WHERE user_id=?"


def _db():
    """Open the database, creating the watchlist and feedback tables."""
    con = sqlite3.connect(auth.DB_PATH)
    con.executescript(SCHEMA)
    return con


def _execute(sql, params):
    """Run one write statement, commit it and close the connection."""
    with closing(_db()) as con:
        with con:                   # commits, or rolls back on an error
            con.execute(sql, params)


def _fetch_all(sql, params):
    """Run one query and return all rows."""
    with closing(_db()) as con:
        return con.execute(sql, params).fetchall()


def add_watch(user_id, card):
    """Save a result card to the user's watchlist (once per title)."""
    data = json.dumps({key: card.get(key, "") for key in CARD_KEYS})
    _execute(SQL_ADD_WATCH, (user_id, card["title"], card["year"], data))


def remove_watch(user_id, title, year):
    """Remove one title from the user's watchlist."""
    _execute(SQL_REMOVE_WATCH, (user_id, title, year))


def watchlist(user_id):
    """Return the user's saved cards, newest first."""
    return [json.loads(row[0])
            for row in _fetch_all(SQL_WATCHLIST, (user_id,))]


def set_feedback(user_id, title, year, value):
    """Store feedback: LIKE (1), DISLIKE (-1) or CLEAR (0)."""
    if value == CLEAR:
        _execute(SQL_CLEAR_FEEDBACK, (user_id, title, year))
    else:
        _execute(SQL_SET_FEEDBACK, (user_id, title, year, value))


def feedback(user_id):
    """Return {(title, year): value} for the user."""
    rows = _fetch_all(SQL_FEEDBACK, (user_id,))
    return {(title, year): value for title, year, value in rows}


def prefs(user_id):
    """Return the liked and disliked (title, year) lists for the user."""
    fb = feedback(user_id)
    return {
        "liked": [key for key, value in fb.items() if value == LIKE],
        "disliked": [key for key, value in fb.items() if value == DISLIKE],
    }
