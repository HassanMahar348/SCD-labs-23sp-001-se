"""Poster images from TMDB (free key from themoviedb.org). Without a key the app shows placeholders.

Set the key as an environment variable:  TMDB_API_KEY  (either the short v3 key or the long v4 token).
"""
import json
import os
import sqlite3
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import auth

IMG = "https://image.tmdb.org/t/p/w342"


def enabled():
    return bool(os.environ.get("TMDB_API_KEY"))


def _db():
    con = sqlite3.connect(auth.DB_PATH)
    con.execute("CREATE TABLE IF NOT EXISTS posters (title TEXT, year INTEGER, kind TEXT, url TEXT, "
                "PRIMARY KEY (title, year, kind))")
    return con


def _lookup(title, year, kind):
    key = os.environ["TMDB_API_KEY"]
    endpoint = "tv" if kind == "TV Show" else "movie"
    params = {"query": title}
    params["first_air_date_year" if endpoint == "tv" else "year"] = year
    headers = {"Accept": "application/json"}
    if len(key) > 40:                      # long v4 read token
        headers["Authorization"] = f"Bearer {key}"
    else:
        params["api_key"] = key
    url = f"https://api.themoviedb.org/3/search/{endpoint}?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=8) as r:
        results = json.load(r).get("results", [])
    path = next((x["poster_path"] for x in results if x.get("poster_path")), None)
    return IMG + path if path else ""


def get_posters(cards):
    """cards: dicts with title/year/type. Returns {(title, year): url or ''}; results are cached in SQLite."""
    out, todo = {}, []
    with _db() as con:
        for c in cards:
            row = con.execute("SELECT url FROM posters WHERE title=? AND year=? AND kind=?",
                              (c["title"], c["year"], c["type"])).fetchone()
            if row is not None:
                out[(c["title"], c["year"])] = row[0]
            else:
                todo.append(c)
    if not todo or not enabled():
        return {**out, **{(c["title"], c["year"]): "" for c in todo}}

    def fetch(c):
        try:
            return c, _lookup(c["title"], c["year"], c["type"]), True
        except Exception:                  # network / key problem: show a placeholder, try again next time
            return c, "", False

    with ThreadPoolExecutor(max_workers=5) as pool:
        fetched = list(pool.map(fetch, todo))
    with _db() as con:
        for c, url, ok in fetched:
            out[(c["title"], c["year"])] = url
            if ok:
                con.execute("INSERT OR REPLACE INTO posters VALUES (?,?,?,?)", (c["title"], c["year"], c["type"], url))
    return out
