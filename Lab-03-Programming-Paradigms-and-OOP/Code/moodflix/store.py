"""Per-user data: watchlist and like/dislike feedback (same SQLite file as the accounts)."""
import json
import sqlite3

import auth

CARD_KEYS = ("title", "type", "year", "rating", "duration", "genres", "cast", "description")


def _db():
    con = sqlite3.connect(auth.DB_PATH)
    con.executescript("""
        CREATE TABLE IF NOT EXISTS watchlist (
            user_id INTEGER NOT NULL, title TEXT NOT NULL, year INTEGER NOT NULL, data TEXT NOT NULL,
            added TEXT DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY (user_id, title, year));
        CREATE TABLE IF NOT EXISTS feedback (
            user_id INTEGER NOT NULL, title TEXT NOT NULL, year INTEGER NOT NULL, value INTEGER NOT NULL,
            PRIMARY KEY (user_id, title, year));""")
    return con


def add_watch(user_id, card):
    data = json.dumps({k: card.get(k, "") for k in CARD_KEYS})
    with _db() as con:
        con.execute("INSERT OR REPLACE INTO watchlist (user_id, title, year, data) VALUES (?,?,?,?)",
                    (user_id, card["title"], card["year"], data))


def remove_watch(user_id, title, year):
    with _db() as con:
        con.execute("DELETE FROM watchlist WHERE user_id=? AND title=? AND year=?", (user_id, title, year))


def watchlist(user_id):
    with _db() as con:
        rows = con.execute("SELECT data FROM watchlist WHERE user_id=? ORDER BY added DESC, rowid DESC",
                           (user_id,)).fetchall()
    return [json.loads(r[0]) for r in rows]


def set_feedback(user_id, title, year, value):
    """value: 1 = like, -1 = dislike, 0 = clear."""
    with _db() as con:
        if value == 0:
            con.execute("DELETE FROM feedback WHERE user_id=? AND title=? AND year=?", (user_id, title, year))
        else:
            con.execute("INSERT OR REPLACE INTO feedback VALUES (?,?,?,?)", (user_id, title, year, value))


def feedback(user_id):
    with _db() as con:
        rows = con.execute("SELECT title, year, value FROM feedback WHERE user_id=?", (user_id,)).fetchall()
    return {(t, y): v for t, y, v in rows}


def prefs(user_id):
    fb = feedback(user_id)
    return dict(liked=[k for k, v in fb.items() if v == 1], disliked=[k for k, v in fb.items() if v == -1])
