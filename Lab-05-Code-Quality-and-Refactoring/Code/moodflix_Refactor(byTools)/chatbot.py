"""Moodflix Dialog Chatbot Core Execution Orchestration Component.

Processes natural text variables parameters logic mapping thresholds constraints.
"""

import copy
import json
import os
import re
from typing import Dict, List, Any, Optional

from knowledge import TOKEN, MOODS, WORD_TO_MOOD, GENRE_ALIASES, NEG, INTENS, REFINE_CUES, MORE_PHRASES, MOVIE_WORDS, TV_WORDS, KIDS_WORDS, STOP
from search_engine import mood_label, Engine

MODEL: str = os.environ.get("MOODFLIX_MODEL", "claude-sonnet-5-5")


def new_request() -> Dict[str, Any]:
    """Instantiate basic clear metadata data schema mapping indices tracking layout templates."""
    return {
        "type": None, "moods": set(), "exclude_moods": set(), "genres": set(), "exclude_genres": set(),
        "keywords": set(), "year_min": None, "year_max": None, "length": None, "max_minutes": None,
        "audience": None, "refine": False, "clarify": None, "reply": None
    }


def describe(req: Optional[Dict[str, Any]]) -> str:
    """Transform data structure tracking maps constraints states values into human logs."""
    if not req:
        return "none"
    words = sorted(req["moods"] | req["genres"] | req["keywords"])
    return ", ".join([req["type"] or "any type"] + words)


def rule_parse(text: str, max_year: int) -> Dict[str, Any]:
    """Parse text values dynamically matching simple configuration rules definitions models."""
    t = text.lower()
    toks = TOKEN.findall(t)
    out = new_request()
    out["refine"] = bool(REFINE_CUES & set(toks))
    used = set()
    for i, tok in enumerate(toks):
        neg = (i > 0 and toks[i - 1] in NEG) or (i > 1 and toks[i - 2] in NEG and toks[i - 1] in INTENS)
        mood, genre = WORD_TO_MOOD.get(tok), GENRE_ALIASES.get(tok)
        if mood:
            (out["exclude_moods"] if neg else out["moods"]).add(mood)
            used.add(tok)
        if genre:
            (out["exclude_genres"] if neg else out["genres"]).add(tok)
            used.add(tok)
    s = set(toks)
    if s & MOVIE_WORDS and not s & TV_WORDS:
        out["type"] = "Movie"
    elif s & TV_WORDS and not s & MOVIE_WORDS:
        out["type"] = "TV Show"
    if s & KIDS_WORDS or "family" in out["moods"]:
        out["audience"] = "family"
    if m := re.search(r"(since|from|after|newer than)\s+((?:19|20)\d{2})", t):
        out["year_min"] = int(m.group(2)) + (1 if m.group(1) in ("after", "newer than") else 0)
    if m := re.search(r"(?:before|older than|until|till)\s+((?:19|20)\d{2})", t):
        out["year_max"] = int(m.group(1))
    if m := re.search(r"\b((?:19|20)\d0)s\b", t):
        out["year_min"], out["year_max"] = int(m.group(1)), int(m.group(1)) + 9
    elif m := re.search(r"\b([5-9]0)s\b", t):
        out["year_min"], out["year_max"] = 1900 + int(m.group(1)), 1909 + int(m.group(1))
    if s & {"recent", "latest", "new", "newer"}:
        out["year_min"] = max_year - 3
    if s & {"old", "older", "classic", "vintage"} and not out["year_max"]:
        out["year_max"] = 2000
    if s & {"short", "shorter", "quick"}:
        out["length"] = "short"
    if s & {"long", "longer", "epic", "binge"}:
        out["length"] = "long"
    if m := re.search(r"under\s+(\d+(\.\d+)?)\s*(min|minutes|hour|hours|hr|hrs)", t):
        n = float(m.group(1))
        out["max_minutes"] = int(n * 60) if m.group(3).startswith(("hour", "hr")) else int(n)
    skip = used | MOVIE_WORDS | TV_WORDS | KIDS_WORDS | STOP | NEG | INTENS
    out["keywords"] = {w for w in toks if len(w) > 3 and not w.isdigit() and w not in skip and not w.endswith("s'") and not re.fullmatch(r"(19|20)\d0s", w)}
    return out


class LLMParser:
    """Proxy container validating remote AI schema response matrix components mappings securely."""

    def __init__(self) -> None:
        """Initialize connection object contexts properties fields safely."""
        self.client: Optional[Any] = None
        if os.environ.get("ANTHROPIC_API_KEY"):
            try:
                import anthropic
                self.client = anthropic.Anthropic()
            except ImportError:
                pass

    @property
    def available(self) -> bool:
        """Verify dynamic pipeline transaction network connectivity configurations mapping paths."""
        return self.client is not None

    def parse(self, message: str, prev: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Query prompt elements payloads transformations configurations models structures maps."""
        if not self.client:
            return new_request()
        system = (
            "You are the language-understanding part of Moodflix. "
            "Reply with ONE JSON object and nothing else.\n"
            "Previous search: " + describe(prev)
        )
        msg = self.client.messages.create(
            model=MODEL, max_tokens=500, system=system, timeout=20,
            messages=[{"role": "user", "content": message}]
        )
        raw = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
        data = json.loads(raw[raw.index("{"): raw.rindex("}") + 1])
        out = new_request()
        out["type"] = data.get("type") if data.get("type") in ("Movie", "TV Show") else None
        out["moods"] = {m for m in data.get("moods") or [] if m in MOODS}
        out["exclude_moods"] = {m for m in data.get("exclude_moods") or [] if m in MOODS}
        out["genres"] = {g for g in data.get("genres") or [] if g in GENRE_ALIASES}
        out["exclude_genres"] = {g for g in data.get("exclude_genres") or [] if g in GENRE_ALIASES}
        out["keywords"] = {str(k).lower() for k in (data.get("keywords") or [])[:6]}
        for k in ("year_min", "year_max"):
            out[k] = data[k] if isinstance(data.get(k), int) else None
        out["length"] = data.get("length") if data.get("length") in ("short", "long") else None
        out["audience"] = "family" if data.get("audience") == "family" else None
        out["refine"] = bool(data.get("refine"))
        out["clarify"] = data.get("clarify") or None
        out["reply"] = data.get("reply") or None
        return out


def merge(prev: Optional[Dict[str, Any]], new: Dict[str, Any]) -> Dict[str, Any]:
    """Combine a follow-up with the previous search; a fresh request starts clean."""
    base = copy.deepcopy(prev) if (prev and new["refine"]) else new_request()
    for k in ("type", "year_min", "year_max", "length", "audience", "max_minutes"):
        if new[k] is not None:
            base[k] = new[k]
    base["exclude_moods"] = (base["exclude_moods"] - new["moods"]) | new["exclude_moods"]
    base["exclude_genres"] = (base["exclude_genres"] - new["genres"]) | new["exclude_genres"]
    for k in ("moods", "genres", "keywords"):
        base[k] = base[k] | new[k]
    base["moods"] -= base["exclude_moods"]
    base["genres"] -= base["exclude_genres"]
    base["clarify"], base["reply"] = new["clarify"], new["reply"]
    return base


class MoodflixBot:
    """Core tracking orchestration pipeline matching interface structures handles."""
    PAGE = 5

    def __init__(self, engine: Engine, age: int, use_llm: bool = True) -> None:
        """Initialize parameters states bounds fields instances values maps."""
        self.engine = engine
        self.age = age
        self.llm = LLMParser() if use_llm else None
        self.req: Optional[Dict[str, Any]] = None
        self.offset = 0
        self.prefs: Dict[str, List[Any]] = {}
        self.mode = "AI" if (self.llm and self.llm.available) else "Basic"

    def reset(self) -> None:
        """Clear query metrics context loops bounds tracker indices fields."""
        self.req, self.offset = None, 0

    def handle(self, message: str, type_choice: Optional[str] = None) -> Dict[str, Any]:
        """Process contextual user query arrays blocks parameters indices strings patterns."""
        text = message.strip()
        if text.lower() in MORE_PHRASES and self.req:
            self.offset += self.PAGE
            return self._search(self.req, "Here are more picks:")

        parsed, note = None, ""
        if self.llm and self.llm.available:
            try:
                parsed = self.llm.parse(text, self.req)
                self.mode = "AI"
            except Exception:
                self.mode = "Basic"
                note = "(AI service is unavailable, so I used basic keyword matching.) "
        if parsed is None:
            parsed = rule_parse(text, self.engine.max_year)

        req = merge(self.req, parsed)
        if type_choice and type_choice != "ANY":
            req["type"] = type_choice
        if not (req["moods"] or req["genres"] or req["keywords"]):
            q = parsed["clarify"] or "Tell me a bit more: what mood are you in, or what kind of story do you like?"
            if parsed["refine"] and (parsed["exclude_moods"] or parsed["exclude_genres"]):
                q = "Got it, I'll avoid that. What mood or genre would you like instead?"
                self.req = req
            return {"text": q, "results": [], "mood": "", "mode": self.mode, "has_more": False}
        self.req, self.offset = req, 0
        intro = parsed["reply"] or f"Here are my top picks for {describe(req)}:"
        return self._search(req, note + intro)

    def _search(self, req: Dict[str, Any], intro: str) -> Dict[str, Any]:
        """Perform search operations arrays datasets calculations loops boundaries structures maps."""
        res = self.engine.search(req, self.age, self.PAGE, self.offset, self.prefs)
        if not res["results"]:
            msg = ("I couldn't find a match. Try removing a filter (year, length or type) or describe it differently."
                   if self.offset == 0 else "That's everything I have for this search.")
            return {"text": msg, "results": [], "mood": "", "mode": self.mode, "has_more": False}
        tail = " Say “more” to see more." if res["has_more"] else ""
        return {
            "text": intro + tail,
            "results": res["results"],
            "mood": mood_label(req["moods"]),
            "mode": self.mode,
            "has_more": res["has_more"]
        }

    def recent(self, type_choice: Optional[str] = None) -> Dict[str, Any]:
        """Return recently added, age-appropriate titles."""
        selected_type = type_choice if type_choice not in (None, "ANY") else None
        cards = self.engine.recent(
            self.age, selected_type, self.PAGE, self.prefs
        )
        self.req, self.offset = None, 0
        text = (
            "Here are the latest additions to the catalog:"
            if cards else "There are no recent titles matching your filters."
        )
        return {
            "text": text,
            "results": cards,
            "mood": "",
            "mode": self.mode,
            "has_more": False
        }

    def surprise(self, type_choice: Optional[str] = None) -> Dict[str, Any]:
        """Return a random age-appropriate title, using prior moods if available."""
        selected_type = type_choice if type_choice not in (None, "ANY") else None
        moods = tuple(self.req["moods"]) if self.req else ()
        cards = self.engine.surprise(
            self.age, selected_type, moods, self.prefs, n=1
        )
        text = (
            "Your surprise pick:"
            if cards else "I couldn't find a surprise pick for those filters."
        )
        return {
            "text": text,
            "results": cards,
            "mood": mood_label(set(moods)) if moods else "",
            "mode": self.mode,
            "has_more": False
        }