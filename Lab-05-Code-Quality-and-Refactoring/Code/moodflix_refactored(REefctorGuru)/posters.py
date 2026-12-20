"""Poster images from TMDB (free key from themoviedb.org).

Without a key the app shows placeholders.  Set the key as an environment
variable:  TMDB_API_KEY  (either the short v3 key or the long v4 token).
"""
import http.client
import json
import os
import sqlite3
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

import auth

API_HOST = "api.themoviedb.org"
IMG = "https://image.tmdb.org/t/p/w342"
V4_TOKEN_MIN_LENGTH = 40
TIMEOUT_SECONDS = 8
MAX_WORKERS = 5


def enabled():
    """Return True when a TMDB key is configured."""
    return bool(os.environ.get("TMDB_API_KEY"))


def _db():
    """Open the database, creating the poster cache table."""
    con = sqlite3.connect(auth.DB_PATH)
    con.execute(
        "CREATE TABLE IF NOT EXISTS posters (title TEXT, year INTEGER, "
        "kind TEXT, url TEXT, PRIMARY KEY (title, year, kind))"
    )
    return con


def _get_json(path, params, headers):
    """GET a TMDB path over HTTPS and return the decoded JSON.

    http.client.HTTPSConnection can only speak HTTPS to a fixed host, so
    unlike urlopen it can never be pointed at a file:/ or custom scheme.
    """
    conn = http.client.HTTPSConnection(API_HOST, timeout=TIMEOUT_SECONDS)
    try:
        query = urllib.parse.urlencode(params)
        conn.request("GET", f"/3/{path}?{query}", headers=headers)
        response = conn.getresponse()
        if response.status != http.client.OK:
            raise OSError(f"TMDB returned HTTP {response.status}")
        return json.load(response)
    finally:
        conn.close()


def _lookup(title, year, kind):
    """Ask TMDB for one poster URL; return '' when there is none."""
    key = os.environ["TMDB_API_KEY"]
    endpoint = "tv" if kind == "TV Show" else "movie"
    params = {"query": title}
    year_field = "first_air_date_year" if endpoint == "tv" else "year"
    params[year_field] = year
    headers = {"Accept": "application/json"}
    if len(key) > V4_TOKEN_MIN_LENGTH:          # long v4 read token
        headers["Authorization"] = f"Bearer {key}"
    else:
        params["api_key"] = key
    results = _get_json(f"search/{endpoint}", params, headers).get(
        "results", []
    )
    path = next(
        (item["poster_path"] for item in results if item.get("poster_path")),
        None,
    )
    return IMG + path if path else ""


def _fetch(card):
    """Look up one card; return (card, url, succeeded)."""
    try:
        return card, _lookup(card["title"], card["year"], card["type"]), True
    except (OSError, http.client.HTTPException, ValueError):
        # Network / key problem: show a placeholder, try again next time.
        return card, "", False


def get_posters(cards):
    """Return {(title, year): url or ''} for cards with title/year/type.

    Results are cached in SQLite.
    """
    out, todo = {}, []
    with _db() as con:
        for card in cards:
            row = con.execute(
                "SELECT url FROM posters WHERE title=? AND year=? AND kind=?",
                (card["title"], card["year"], card["type"]),
            ).fetchone()
            if row is not None:
                out[(card["title"], card["year"])] = row[0]
            else:
                todo.append(card)
    if not todo or not enabled():
        return {**out, **{(c["title"], c["year"]): "" for c in todo}}

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        fetched = list(pool.map(_fetch, todo))
    with _db() as con:
        for card, url, succeeded in fetched:
            out[(card["title"], card["year"])] = url
            if succeeded:
                con.execute(
                    "INSERT OR REPLACE INTO posters VALUES (?,?,?,?)",
                    (card["title"], card["year"], card["type"], url),
                )
    return out
