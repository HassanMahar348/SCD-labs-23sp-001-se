"""Chatbot brain: understands a message (AI or keyword mode).

Keeps the conversation context and calls the search engine.
"""
from __future__ import annotations

import copy
import json
import os
import re
import sys
from typing import Any, Dict

from knowledge import (
    TOKEN, MOODS, WORD_TO_MOOD, GENRE_ALIASES, NEG, INTENS, REFINE_CUES,
    MORE_PHRASES, MOVIE_WORDS, TV_WORDS, KIDS_WORDS, STOP,
)
from search_engine import Engine, mood_label

try:
    import anthropic
except ImportError:             # the AI mode is optional
    anthropic = None            # type: ignore[assignment]

Request = Dict[str, Any]

MODEL = os.environ.get("MOODFLIX_MODEL", "claude-sonnet-5-5")
RECENT_YEARS = 3            # "recent" means the last N years of the catalog
CLASSIC_CUTOFF_YEAR = 2000  # "old" / "classic" means up to this year
LLM_TIMEOUT_SECONDS = 20
LLM_MAX_TOKENS = 500
MAX_LLM_KEYWORDS = 6
MIN_KEYWORD_LENGTH = 4

FROM_YEAR_RE = re.compile(r"(since|from|after|newer than)\s+((?:19|20)\d{2})")
BEFORE_YEAR_RE = re.compile(
    r"(?:before|older than|until|till)\s+((?:19|20)\d{2})"
)
DECADE_RE = re.compile(r"\b((?:19|20)\d0)s\b")
SHORT_DECADE_RE = re.compile(r"\b([5-9]0)s\b")
UNDER_RE = re.compile(
    r"under\s+(\d+(?:\.\d+)?)\s*(min|minutes|hour|hours|hr|hrs)"
)
DECADE_WORD_RE = re.compile(r"(19|20)\d0s")

NEED_MORE_TEXT = (
    "Tell me a bit more: what mood are you in, "
    "or what kind of story do you like?"
)
AVOID_TEXT = (
    "Got it, I'll avoid that. What mood or genre would you like instead?"
)
NO_MATCH_TEXT = (
    "I couldn't find a match. Try removing a filter (year, length or type) "
    "or describe it differently."
)


def new_request() -> Request:
    """Return an empty search request."""
    return {
        "type": None, "moods": set(), "exclude_moods": set(),
        "genres": set(), "exclude_genres": set(), "keywords": set(),
        "year_min": None, "year_max": None, "length": None,
        "max_minutes": None, "audience": None, "refine": False,
        "clarify": None, "reply": None,
    }


def error_reply(exc: Exception) -> Dict[str, Any]:
    """The reply shown when the bot or the network fails."""
    return {
        "text": f"Sorry, something went wrong ({exc}). Please try again.",
        "results": [], "mood": "",
    }


def describe(req: Request | None) -> str:
    """One-line summary of a request, e.g. 'Movie, funny, scary'."""
    if not req:
        return "none"
    words = sorted(req["moods"] | req["genres"] | req["keywords"])
    return ", ".join([req["type"] or "any type"] + words)


# ----------------------------------------------------------------------
# Keyword mode (also the fallback when the LLM is unavailable, FR10)
# ----------------------------------------------------------------------
def _scan_moods_and_genres(toks, out):
    """Fill moods/genres (or their excludes); return the words used."""
    used = set()
    for i, tok in enumerate(toks):
        negated = (i > 0 and toks[i - 1] in NEG) or (
            i > 1 and toks[i - 2] in NEG and toks[i - 1] in INTENS
        )
        mood, genre = WORD_TO_MOOD.get(tok), GENRE_ALIASES.get(tok)
        if mood:
            out["exclude_moods" if negated else "moods"].add(mood)
            used.add(tok)
        if genre:
            out["exclude_genres" if negated else "genres"].add(tok)
            used.add(tok)
    return used


def _detect_type(words):
    """'Movie', 'TV Show' or None from the words of the message."""
    if words & MOVIE_WORDS and not words & TV_WORDS:
        return "Movie"
    if words & TV_WORDS and not words & MOVIE_WORDS:
        return "TV Show"
    return None


def _parse_years(text, words, max_year, out):
    """Fill year_min / year_max from phrases like 'after 2018' or '90s'."""
    if match := FROM_YEAR_RE.search(text):
        bump = 1 if match.group(1) in ("after", "newer than") else 0
        out["year_min"] = int(match.group(2)) + bump
    if match := BEFORE_YEAR_RE.search(text):
        out["year_max"] = int(match.group(1))
    if match := DECADE_RE.search(text):
        out["year_min"] = int(match.group(1))
        out["year_max"] = int(match.group(1)) + 9
    elif match := SHORT_DECADE_RE.search(text):
        out["year_min"] = 1900 + int(match.group(1))
        out["year_max"] = 1909 + int(match.group(1))
    if words & {"recent", "latest", "new", "newer"}:
        out["year_min"] = max_year - RECENT_YEARS
    old_words = {"old", "older", "classic", "vintage"}
    if words & old_words and not out["year_max"]:
        out["year_max"] = CLASSIC_CUTOFF_YEAR


def _parse_length(text, words, out):
    """Fill length ('short'/'long') and max_minutes."""
    if words & {"short", "shorter", "quick"}:
        out["length"] = "short"
    if words & {"long", "longer", "epic", "binge"}:
        out["length"] = "long"
    if match := UNDER_RE.search(text):
        amount = float(match.group(1))
        if match.group(2).startswith(("hour", "hr")):
            out["max_minutes"] = int(amount * 60)
        else:
            out["max_minutes"] = int(amount)


def _keywords(toks, used):
    """Leftover content words that can be matched against descriptions."""
    skip = (used | MOVIE_WORDS | TV_WORDS | KIDS_WORDS | STOP | NEG
            | INTENS)
    return {
        w for w in toks
        if len(w) >= MIN_KEYWORD_LENGTH and not w.isdigit()
        and w not in skip and not w.endswith("s'")
        and not DECADE_WORD_RE.fullmatch(w)
    }


def rule_parse(text: str, max_year: int) -> Request:
    """Turn a message into a request using keyword rules only."""
    lowered = text.lower()
    toks = TOKEN.findall(lowered)
    words = set(toks)
    out = new_request()
    out["refine"] = bool(REFINE_CUES & words)
    used = _scan_moods_and_genres(toks, out)
    out["type"] = _detect_type(words)
    if words & KIDS_WORDS or "family" in out["moods"]:
        out["audience"] = "family"
    _parse_years(lowered, words, max_year, out)
    _parse_length(lowered, words, out)
    out["keywords"] = _keywords(toks, used)
    return out


# ----------------------------------------------------------------------
# AI mode (FR3): an LLM turns the message into the same request structure
# ----------------------------------------------------------------------
def _system_prompt(prev: Request | None) -> str:
    """Instructions that make the LLM answer with one JSON object."""
    return (
        "You are the language-understanding part of Moodflix, a movie/TV "
        "recommender. Convert the viewer's message into search filters. "
        "Reply with ONE JSON object and nothing else.\n"
        'Fields: "type": "Movie"|"TV Show"|null; "moods": list from '
        + json.dumps(sorted(MOODS))
        + '; "exclude_moods": list from the same moods; "genres": list from '
        + json.dumps(sorted(GENRE_ALIASES))
        + '; "exclude_genres": same list; "keywords": up to 6 plot/topic '
        'words in English (translate Urdu/Hindi); '
        '"year_min": int|null; "year_max": int|null; '
        '"length": "short"|"long"|null; "audience": "family"|null; '
        '"refine": true if the message changes the previous search, false '
        'if it is a new request; '
        '"clarify": one short question if the request is too vague to '
        'search, else null; '
        '"reply": one friendly sentence (max 25 words) introducing the '
        "results, in the viewer's language. "
        "Never name specific titles.\nPrevious search: " + describe(prev)
    )


def _request_from_json(data: dict) -> Request:
    """Build a request from the LLM's JSON, dropping disallowed values."""
    out = new_request()
    if data.get("type") in ("Movie", "TV Show"):
        out["type"] = data["type"]
    out["moods"] = {m for m in data.get("moods") or [] if m in MOODS}
    out["exclude_moods"] = {
        m for m in data.get("exclude_moods") or [] if m in MOODS
    }
    out["genres"] = {
        g for g in data.get("genres") or [] if g in GENRE_ALIASES
    }
    out["exclude_genres"] = {
        g for g in data.get("exclude_genres") or [] if g in GENRE_ALIASES
    }
    out["keywords"] = {
        str(k).lower()
        for k in (data.get("keywords") or [])[:MAX_LLM_KEYWORDS]
    }
    for key in ("year_min", "year_max"):
        out[key] = data[key] if isinstance(data.get(key), int) else None
    if data.get("length") in ("short", "long"):
        out["length"] = data["length"]
    out["audience"] = "family" if data.get("audience") == "family" else None
    out["refine"] = bool(data.get("refine"))
    out["clarify"] = data.get("clarify") or None
    out["reply"] = data.get("reply") or None
    return out


class LLMParser:
    """Asks an LLM to turn a message into a request (the AI mode)."""

    def __init__(self):
        self.client: Any = None
        if os.environ.get("ANTHROPIC_API_KEY") and anthropic is not None:
            self.client = anthropic.Anthropic()

    @property
    def available(self) -> bool:
        """True when an API client could be created."""
        return self.client is not None

    def parse(self, message: str, prev: Request | None) -> Request:
        """Ask the LLM about one message and return the request."""
        if self.client is None:
            raise RuntimeError("The LLM client is not available.")
        msg = self.client.messages.create(
            model=MODEL, max_tokens=LLM_MAX_TOKENS,
            system=_system_prompt(prev), timeout=LLM_TIMEOUT_SECONDS,
            messages=[{"role": "user", "content": message}],
        )
        raw = "".join(
            b.text for b in msg.content if getattr(b, "type", "") == "text"
        )
        return _request_from_json(json.loads(raw[raw.index("{"):
                                                 raw.rindex("}") + 1]))


def merge(prev: Request | None, new: Request) -> Request:
    """Combine a follow-up with the previous search (FR7).

    A fresh request starts clean.
    """
    base = copy.deepcopy(prev) if (prev and new["refine"]) else new_request()
    for key in ("type", "year_min", "year_max", "length", "audience",
                "max_minutes"):
        if new[key] is not None:
            base[key] = new[key]
    base["exclude_moods"] = (
        (base["exclude_moods"] - new["moods"]) | new["exclude_moods"]
    )
    base["exclude_genres"] = (
        (base["exclude_genres"] - new["genres"]) | new["exclude_genres"]
    )
    for key in ("moods", "genres", "keywords"):
        base[key] = base[key] | new[key]
    base["moods"] -= base["exclude_moods"]
    base["genres"] -= base["exclude_genres"]
    base["clarify"], base["reply"] = new["clarify"], new["reply"]
    return base


class MoodflixBot:
    """Chat session: keeps the last request and answers each message."""

    PAGE = 5

    def __init__(self, engine, age, use_llm=True):
        self.engine, self.age = engine, age
        self.llm = LLMParser() if use_llm else None
        self.req, self.offset = None, 0
        # {'liked': [(title, year)], 'disliked': [...]} set by the app
        self.prefs = {}
        self.mode = "AI" if (self.llm and self.llm.available) else "Basic"

    def reset(self):
        """Forget the current search."""
        self.req, self.offset = None, 0

    def _understand(self, text):
        """Parse a message with the LLM, else with keyword rules.

        Returns (request, note about a fallback).
        """
        if self.llm and self.llm.available:
            try:
                parsed = self.llm.parse(text, self.req)
                self.mode = "AI"
                return parsed, ""
            # Any LLM failure must fall back to keywords (FR10).
            except Exception:  # pylint: disable=broad-exception-caught
                self.mode = "Basic"
                note = ("(AI service is unavailable, so I used basic "
                        "keyword matching.) ")
                return rule_parse(text, self.engine.max_year), note
        return rule_parse(text, self.engine.max_year), ""

    def _ask_for_more(self, parsed, req):
        """Reply when the request has nothing to search for yet."""
        question = parsed["clarify"] or NEED_MORE_TEXT
        if parsed["refine"] and (parsed["exclude_moods"]
                                 or parsed["exclude_genres"]):
            question = AVOID_TEXT
            self.req = req
        return {"text": question, "results": [], "mood": "",
                "mode": self.mode}

    def handle(self, message, type_choice=None):
        """Answer one chat message with text and result cards."""
        text = message.strip()
        if text.lower() in MORE_PHRASES and self.req:
            self.offset += self.PAGE
            return self._search(self.req, "Here are more picks:")

        parsed, note = self._understand(text)
        req = merge(self.req, parsed)
        if type_choice:
            req["type"] = type_choice
        if not (req["moods"] or req["genres"] or req["keywords"]):
            return self._ask_for_more(parsed, req)
        self.req, self.offset = req, 0
        intro = parsed["reply"] or (
            f"Here are my top picks for {describe(req)}:"
        )
        return self._search(req, note + intro)

    def _search(self, req, intro):
        """Run the search for the current page and build the reply."""
        res = self.engine.search(req, self.age, self.PAGE, self.offset,
                                 self.prefs)
        if not res["results"]:
            msg = (NO_MATCH_TEXT if self.offset == 0
                   else "That's everything I have for this search.")
            return {"text": msg, "results": [], "mood": "",
                    "mode": self.mode}
        tail = " Say \u201cmore\u201d to see more." if res["has_more"] else ""
        return {
            "text": intro + tail, "results": res["results"],
            "mood": mood_label(res["results"], req["moods"]),
            "mode": self.mode, "has_more": res["has_more"],
        }

    def surprise(self, type_choice=None):
        """Three random picks, from the current mood if there is one."""
        moods = self.req["moods"] if self.req else set()
        res = self.engine.surprise(self.age, type_choice, moods, self.prefs)
        mood_part = "."
        if moods:
            mood_part = f" for your {', '.join(sorted(moods))} mood."
        return {
            "text": "\U0001F3B2 Surprise! Here are 3 picks" + mood_part,
            "results": res, "mood": mood_label(res, moods),
            "mode": self.mode, "has_more": False,
        }

    def recent(self, type_choice=None):
        """The newest additions to the catalog."""
        res = self.engine.recent(self.age, type_choice, self.PAGE,
                                 self.prefs)
        return {
            "text": "\U0001F195 The newest additions to the catalog:",
            "results": res, "mood": "", "mode": self.mode,
            "has_more": False,
        }


def main():
    """Tiny terminal version for quick tests: python chatbot.py data.csv"""
    path = sys.argv[1] if len(sys.argv) > 1 else "netflix_titles.csv"
    engine = Engine(path)
    bot = MoodflixBot(engine, int(input("Your age: ")))
    print(f"Moodflix ({bot.mode} mode). Type 'quit' to exit.")
    while (line := input("\nYou: ")) != "quit":
        reply = bot.handle(line)
        print("Moodflix:", reply["text"], reply["mood"])
        for card in reply["results"]:
            print(f" - {card['title']} ({card['type']}, {card['year']}, "
                  f"{card['rating']}) {card['match']}% | {card['reason']}")


if __name__ == "__main__":
    main()
