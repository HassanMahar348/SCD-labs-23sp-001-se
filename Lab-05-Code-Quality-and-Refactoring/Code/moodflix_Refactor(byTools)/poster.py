"""Moodflix Poster Collection Module.

Fetches and caches media poster components utilizing SQLite local execution indexes.
"""

import json
import os
import sqlite3
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, List, Tuple, Any

import auth

IMG: str = "https://tmdb.org"


def enabled() -> bool:
    """Check if the TMDB API key parameter signature is accessible."""
    return bool(os.environ.get("TMDB_API_KEY"))


def _db() -> sqlite3.Connection:
    """Connect to the embedded system parameters schema instance configuration."""
    con = sqlite3.connect(auth.DB_PATH)
    con.execute(
        "CREATE TABLE IF NOT EXISTS posters "
        "(title TEXT, year INTEGER, kind TEXT, url TEXT, "
        "PRIMARY KEY (title, year, kind))"
    )
    return con


def _lookup(title: str, year: int, kind: str) -> str:
    """Execute authenticated external gateway query execution matrix securely."""
    key = os.environ.get("TMDB_API_KEY", "")
    if not key:
        return ""
    endpoint = "tv" if kind == "TV Show" else "movie"
    params: Dict[str, Any] = {"query": title}
    params["first_air_date_year" if endpoint == "tv" else "year"] = year
    headers = {"Accept": "application/json"}
    
    if len(key) > 40:
        headers["Authorization"] = f"Bearer {key}"
    else:
        params["api_key"] = key
        
    query_string = urllib.parse.urlencode(params)
    url = f"https://themoviedb.org{endpoint}?{query_string}"
    
    if not url.startswith(("http://", "https://")):
        raise ValueError(f"Insecure system redirection protocol intercepted: {url}")
        
    request_object = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request_object, timeout=8) as response:
        results_list = json.load(response).get("results", [])
        
    path = next((x["poster_path"] for x in results_list if x.get("poster_path")), None)
    return f"{IMG}{path}" if path else ""


def get_posters(cards: List[Dict[str, Any]]) -> Dict[Tuple[str, int], str]:
    """Execute cached asset lookups via multithreaded runtime processing pools."""
    out: Dict[Tuple[str, int], str] = {}
    todo: List[Dict[str, Any]] = []
    
    with _db() as con:
        for c in cards:
            row = con.execute(
                "SELECT url FROM posters WHERE title=? AND year=? AND kind=?",
                (c["title"], c["year"], c["type"])
            ).fetchone()
            if row is not None:
                out[(c["title"], c["year"])] = row[0] if isinstance(row, tuple) else row
            else:
                todo.append(c)
                
    if not todo or not enabled():
        return {**out, **{(c["title"], c["year"]): "" for c in todo}}

    def fetch_worker(c: Dict[str, Any]) -> Tuple[Dict[str, Any], str, bool]:
        try:
            return c, _lookup(c["title"], c["year"], c["type"]), True
        except (urllib.error.URLError, ValueError, KeyError):
            return c, "", False

    with ThreadPoolExecutor(max_workers=5) as pool:
        fetched_results = list(pool.map(fetch_worker, todo))
        
    with _db() as con:
        for c, url, ok in fetched_results:
            out[(c["title"], c["year"])] = url
            if ok:
                con.execute(
                    "INSERT OR REPLACE INTO posters VALUES (?,?,?,?)",
                    (c["title"], c["year"], c["type"], url)
                )
    return out
