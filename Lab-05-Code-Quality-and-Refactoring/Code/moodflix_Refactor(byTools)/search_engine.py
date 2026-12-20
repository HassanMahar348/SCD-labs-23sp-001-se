"""Moodflix Matching Calculation Search Engine Index Middleware.

Handles array computations via vectorized text schemas parsing capabilities.
"""

import random
from typing import Dict, List, Tuple, Any, Set, Optional
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

from knowledge import (
    ADULT_RATINGS, FAMILY_RATINGS, MOODS, GENRE_ALIASES,
    EMOTION_WORDS, CONFLICT_WORDS, FAMILY_WORDS, STAKES_WORDS
)

REQUIRED: List[str] = ["type", "title", "release_year", "rating", "duration", "listed_in", "description"]
TEXT_COLS: List[str] = [
    "type", "director", "cast", "country", "rating", "listed_in",
    "description", "duration", "title"
]


def _count(words: List[str], targets: Set[str], cap: int = 3) -> float:
    """Calculate the normalized weight representation vector matrix profile value density."""
    return min(sum(w in targets for w in words), cap) / cap


class Engine:
    """Vector index data container executing dynamic matrix matching metrics pipelines."""

    def __init__(self, csv_path: str) -> None:
        """Initialize configuration properties arrays structure maps cleanly."""
        df: pd.DataFrame = pd.read_csv(csv_path)
        missing = [c for c in REQUIRED if c not in df.columns]
        if missing:
            raise ValueError(f"Dataset is missing columns: {missing}")
        for c in TEXT_COLS:
            if c not in df.columns:
                df[c] = ""
            df[c] = df[c].fillna("").astype(str)
        df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce").fillna(0).astype(int)
        df["dur_num"] = pd.to_numeric(
            df["duration"].str.extract(r"(\d+)", expand=False),
            errors="coerce"
        )
        df = df.drop_duplicates(subset=["title", "release_year"]).reset_index(drop=True)
        if df.empty:
            raise ValueError("Dataset contains no movie or TV show rows.")

        desc_series = df["description"].str.lower().str.replace(r"[^a-z ]+", " ", regex=True).str.split()
        df["f_emotion"] = desc_series.apply(lambda w: _count(w, EMOTION_WORDS))
        df["f_conflict"] = desc_series.apply(lambda w: _count(w, CONFLICT_WORDS))
        df["f_family"] = desc_series.apply(lambda w: float(any(x in FAMILY_WORDS for x in w)))
        df["f_stakes"] = desc_series.apply(lambda w: float(any(x in STAKES_WORDS for x in w)))
        
        self.df: pd.DataFrame = df
        self.max_year: int = int(df["release_year"].max())
        added = df["date_added"].astype(str).str.strip() if "date_added" in df.columns else pd.Series("", index=df.index)
        df["added"] = pd.to_datetime(added, errors="coerce")
        self._key_to_idx: Dict[Tuple[str, int], int] = {
            (t.lower(), y): i for i, (t, y) in enumerate(zip(df["title"], df["release_year"]))
        }

        self.tfidf = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
        docs = (df["title"] + " ") + (df["listed_in"] + " ") * 2 + df["description"] + " " + df["cast"]
        self.matrix_x: Any = self.tfidf.fit_transform(docs)
        self._genre_lc: pd.Series = df["listed_in"].str.lower()

    def _genre_hit(self, substrs: Set[str]) -> np.ndarray:
        """Evaluate matching boolean masks arrays positions footprint alignment properties."""
        hit = np.zeros(len(self.df), bool)
        for g in substrs:
            hit |= self._genre_lc.str.contains(g.lower(), regex=False).values
        return hit

    def _mood_score(self, moods: Set[str]) -> np.ndarray:
        """Extract multi-dimensional vector variance values computations."""
        if not moods:
            return np.zeros(len(self.df))
        feats = self.df[["f_emotion", "f_conflict", "f_family", "f_stakes"]].values
        scores = []
        for m in moods:
            # Explicit dynamic type casting preventing array indexing check failure
            target_config: Any = MOODS[m]["target"]
            tv = np.array([target_config["emotion"], target_config["conflict"], target_config["family"], target_config["stakes"]])
            scores.append(1 - np.abs(feats - tv).mean(axis=1))
        return np.mean(scores, axis=0)

    def _filter(self, req: Dict[str, Any], age: int) -> np.ndarray:
        """Apply functional safety and constraint criteria calculations boundaries blocks."""
        df, mask = self.df, np.ones(len(self.df), bool)
        if age < 18:
            mask &= ~df["rating"].isin(ADULT_RATINGS).values
        if req["type"]:
            mask &= (df["type"] == req["type"]).values
        if req["audience"] == "family":
            mask &= df["rating"].isin(FAMILY_RATINGS).values
        if req["year_min"]:
            mask &= (df["release_year"] >= req["year_min"]).values
        if req["year_max"]:
            mask &= (df["release_year"] <= req["year_max"]).values
        is_movie, d = (df["type"] == "Movie").values, df["dur_num"].values
        if req["length"] == "short":
            mask &= np.where(is_movie, d <= 95, d <= 2)
        elif req["length"] == "long":
            mask &= np.where(is_movie, d >= 120, d >= 3)
        if req["max_minutes"]:
            mask &= np.where(is_movie, d <= req["max_minutes"], True)
        avoid = set(req["exclude_genres"])
        for m in req["exclude_moods"]:
            avoid |= set(MOODS[m].get("avoid", []))
        if avoid:
            mask &= ~self._genre_hit(avoid)
        return mask

    def search(
        self, req: Dict[str, Any], age: int, top_n: int = 5,
        offset: int = 0, prefs: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Perform vectorized indexing distance algorithm matching optimization execution matrix."""
        df = self.df
        mask = self._filter(req, age)
        liked, disliked = self._pref_idx(prefs)
        if disliked:
            mask[disliked] = False
        sim = self._liked_similarity(liked)

        explicit = {GENRE_ALIASES.get(g, g) for g in req["genres"]}
        mood_genres = {g for m in req["moods"] for g in MOODS[m]["genres"]}
        query = " ".join(sorted(req["keywords"]) + [MOODS[m]["expand"] for m in req["moods"]] + sorted(req["genres"]))
        has_signal = bool(query.strip())

        if has_signal:
            cos = linear_kernel(self.tfidf.transform([query]), self.matrix_x).ravel()
            cmax = cos[mask].max() if mask.any() else 0
            cos = cos / cmax if cmax > 0 else cos
        else:
            cos = np.zeros(len(df))
            
        g_explicit = self._genre_hit(explicit).astype(float) if explicit else np.zeros(len(df))
        g_mood = self._genre_hit(mood_genres).astype(float) * 0.6 if mood_genres else np.zeros(len(df))
        genre = np.maximum(g_explicit, g_mood)
        mood = self._mood_score(req["moods"])

        w_c, w_g, w_m = 0.5, (0.3 if (explicit or mood_genres) else 0), (0.2 if req["moods"] else 0)
        score = (w_c * cos + w_g * genre + w_m * mood) / (w_c + w_g + w_m)
        if has_signal:
            mask &= (cos > 0) | (genre > 0)
        score = score + 0.15 * sim
        score = np.where(mask, score + df["release_year"].values / 1e7, -1)

        order = np.argsort(-score)
        order = [i for i in order if score[i] > 0]
        page = order[offset:offset + top_n]
        out = []
        for i in page:
            reason = self._reason(df.iloc[i], req, explicit)
            if sim[i] > 0.2:
                reason += " | similar to titles you liked"
            out.append(self._card(i, score[i], reason))
        return {"results": out, "total": len(order), "has_more": offset + top_n < len(order)}

    def _card(self, i: int, score: float, reason: str) -> Dict[str, Any]:
        """Format individual asset indices values into standard card payloads representations."""
        r = self.df.iloc[i]
        return {
            "title": r["title"], "type": r["type"], "year": int(r["release_year"]), "rating": r["rating"] or "NR",
            "duration": r["duration"], "genres": r["listed_in"], "cast": r["cast"], "director": r["director"],
            "description": r["description"], "match": int(round(min(max(score, 0), 1) * 100)), "reason": reason,
            "feats": r[["f_emotion", "f_conflict", "f_family", "f_stakes"]].tolist()
        }

    def _reason(self, row: pd.Series, req: Dict[str, Any], explicit: Set[str]) -> str:
        """Explain the strongest preference that matched a result."""
        matched_genres = [
            genre for genre in sorted(explicit)
            if genre.lower() in str(row["listed_in"]).lower()
        ]
        if matched_genres:
            return f"Matches your {matched_genres[0]} preference"
        if req["moods"]:
            return f"Fits your {mood_label(req['moods'])}"
        if req["keywords"]:
            return f"Matches your interest in {', '.join(sorted(req['keywords'])[:3])}"
        return "Recommended from your preferences"

    def _pref_idx(self, prefs: Optional[Dict[str, Any]]) -> Tuple[List[int], List[int]]:
        """Map user actions logs histories data tables subsets safely."""
        p = prefs or {}
        liked_list = [self._key_to_idx[(t.lower(), y)] for t, y in p.get("liked", []) if (t.lower(), y) in self._key_to_idx]
        disliked_list = [self._key_to_idx[(t.lower(), y)] for t, y in p.get("disliked", []) if (t.lower(), y) in self._key_to_idx]
        return liked_list, disliked_list

    def _liked_similarity(self, liked: List[int]) -> np.ndarray:
        """Extract multi-dimensional dynamic cosine vectors calculation mappings."""
        if not liked:
            return np.zeros(len(self.df))
        centroid = np.asarray(self.matrix_x[liked].mean(axis=0))
        sim = linear_kernel(centroid, self.matrix_x).ravel()
        sim[liked] = 0
        return sim / sim.max() if sim.max() > 0 else sim

    def recent(self, age: int, type_choice: Optional[str] = None, n: int = 5, prefs: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Fetch newest metadata additions catalogs lists records slices."""
        req_dict: Dict[str, Any] = {"type": type_choice, "audience": None, "year_min": None, "year_max": None, "length": None, "max_minutes": None, "exclude_genres": [], "exclude_moods": [], "genres": set(), "moods": set(), "keywords": set()}
        mask = self._filter(req_dict, age)
        _, disliked = self._pref_idx(prefs)
        if disliked:
            mask[disliked] = False
        key = self.df["added"].fillna(pd.Timestamp("1900-01-01")).astype("int64").values
        order = [i for i in np.argsort(-key) if mask[i]][:max(0, n)]
        return [self._card(i, 0.0, "Recently added to the catalog") for i in order]

    def surprise(self, age: int, type_choice: Optional[str] = None, moods: Tuple[str, ...] = (), prefs: Optional[Dict[str, Any]] = None, n: int = 3, rng: Any = random) -> List[Dict[str, Any]]:
        """Choose a random age-appropriate title, preferring requested moods."""
        req = {
            "type": type_choice, "audience": None, "year_min": None,
            "year_max": None, "length": None, "max_minutes": None,
            "exclude_genres": [], "exclude_moods": []
        }
        mask = self._filter(req, age)
        _, disliked = self._pref_idx(prefs)
        if disliked:
            mask[disliked] = False
        candidates = np.flatnonzero(mask).tolist()
        if not candidates or n <= 0:
            return []

        valid_moods = {m for m in moods if m in MOODS}
        mood_scores = self._mood_score(valid_moods)
        if valid_moods:
            candidates.sort(key=lambda i: mood_scores[i], reverse=True)
            candidates = candidates[:max(n, min(len(candidates), n * 5))]
        selected = rng.sample(candidates, min(n, len(candidates)))
        return [
            self._card(
                i,
                float(mood_scores[i]) if valid_moods else 0.0,
                "A surprise pick for you"
            )
            for i in selected
        ]


def mood_label(moods: Set[str]) -> str:
    """Return a short human-readable label for one or more recognized moods."""
    labels = [mood for mood in MOODS if mood in moods]
    if not labels:
        return "any"
    if len(labels) == 1:
        return f"{labels[0]} mood"
    return f"{', '.join(labels[:-1])} and {labels[-1]} mood"
