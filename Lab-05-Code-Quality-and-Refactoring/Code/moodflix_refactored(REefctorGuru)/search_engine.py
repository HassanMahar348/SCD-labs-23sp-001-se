"""Loads the dataset, builds the search index and ranks titles.

Covers FR4, FR5 and FR6.
"""
import random

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

from knowledge import (
    ADULT_RATINGS, FAMILY_RATINGS, MOODS, GENRE_ALIASES, EMOTION_WORDS,
    CONFLICT_WORDS, FAMILY_WORDS, STAKES_WORDS,
)

REQUIRED = [
    "type", "title", "release_year", "rating", "duration", "listed_in",
    "description",
]
TEXT_COLS = [
    "director", "cast", "country", "rating", "listed_in", "description",
    "duration", "title",
]
FEATURE_COLS = ["f_emotion", "f_conflict", "f_family", "f_stakes"]

# Score blending (see Engine.search).
W_TEXT, W_GENRE, W_MOOD = 0.5, 0.3, 0.2
MOOD_GENRE_WEIGHT = 0.6   # a mood's implied genre counts less than a named one
LIKED_BOOST = 0.15        # small boost for titles like ones the viewer liked
YEAR_TIE_BREAK = 1e7      # divides the year so newer titles win ties
SIMILAR_THRESHOLD = 0.2
SHORT_MOVIE_MIN, LONG_MOVIE_MIN = 95, 120
SHORT_SHOW_SEASONS, LONG_SHOW_SEASONS = 2, 3

LABEL_INTENSE = "\U0001F525 Intense & Thrilling"
LABEL_FAMILY = "\u2764\uFE0F Heartwarming & Family-Friendly"
LABEL_FEEL_GOOD = "\U0001F60A Feel-Good & Uplifting"
LABEL_DARK = "\U0001F311 Dark & Serious"
LABEL_CALM = "\U0001F33F Calm & Easy-going"
LABEL_MIXED = "\U0001F3AD Balanced / Mixed Mood"
LABEL_NO_DATA = "\U0001F3AC Not enough data"


def _count(words, targets, cap=3):
    """Share of `cap` hits among the words that are in `targets`."""
    return min(sum(w in targets for w in words), cap) / cap


def _explicit_genres(req):
    """Genre substrings for the genre words the viewer named."""
    return {GENRE_ALIASES.get(g, g) for g in req["genres"]}


class Engine:
    """Search index over the title catalog."""

    def __init__(self, csv_path):
        df = self._load_frame(csv_path)
        self._add_mood_features(df)
        self.df = df
        self.max_year = int(df["release_year"].max())
        if "date_added" in df.columns:
            added = df["date_added"].astype(str).str.strip()
        else:
            added = pd.Series("", index=df.index)
        df["added"] = pd.to_datetime(added, errors="coerce")
        self._key_to_idx = {
            (title.lower(), year): i
            for i, (title, year) in enumerate(
                zip(df["title"], df["release_year"])
            )
        }

        self.tfidf = TfidfVectorizer(
            stop_words="english", ngram_range=(1, 2), sublinear_tf=True
        )
        docs = ((df["title"] + " ") + (df["listed_in"] + " ") * 2
                + df["description"] + " " + df["cast"])
        self.tfidf_matrix = self.tfidf.fit_transform(docs)
        self._genre_lc = df["listed_in"].str.lower()
        self.rng = random

    @staticmethod
    def _load_frame(csv_path):
        """Read the CSV, check the columns and clean the basic fields."""
        df = pd.read_csv(csv_path)
        missing = [c for c in REQUIRED if c not in df.columns]
        if missing:
            raise ValueError(f"Dataset is missing columns: {missing}")
        for col in TEXT_COLS:
            if col not in df.columns:
                df[col] = ""
            df[col] = df[col].fillna("").astype(str)
        df["release_year"] = (
            pd.to_numeric(df["release_year"], errors="coerce")
            .fillna(0).astype(int)
        )
        df["dur_num"] = pd.to_numeric(
            df["duration"].str.extract(r"(\d+)")[0], errors="coerce"
        )
        return df.drop_duplicates(
            subset=["title", "release_year"]
        ).reset_index(drop=True)

    @staticmethod
    def _add_mood_features(df):
        """Add the engineered mood features, each scaled to 0..1."""
        words = (df["description"].str.lower()
                 .str.replace(r"[^a-z ]+", " ", regex=True).str.split())
        df["f_emotion"] = words.apply(lambda w: _count(w, EMOTION_WORDS))
        df["f_conflict"] = words.apply(lambda w: _count(w, CONFLICT_WORDS))
        df["f_family"] = words.apply(
            lambda w: float(any(x in FAMILY_WORDS for x in w))
        )
        df["f_stakes"] = words.apply(
            lambda w: float(any(x in STAKES_WORDS for x in w))
        )

    # ------------------------------------------------------------------
    def _genre_hit(self, substrs):
        """Boolean mask of titles whose genres contain any substring."""
        hit = np.zeros(len(self.df), bool)
        for genre in substrs:
            hit |= self._genre_lc.str.contains(
                genre.lower(), regex=False
            ).to_numpy()
        return hit

    def _mood_score(self, moods):
        """How close each title's features are to the requested moods."""
        if not moods:
            return np.zeros(len(self.df))
        feats = self.df[FEATURE_COLS].to_numpy()
        scores = []
        for mood in moods:
            target = np.array(MOODS[mood].target.as_tuple())
            scores.append(1 - np.abs(feats - target).mean(axis=1))
        return np.mean(scores, axis=0)

    def _filter(self, req, age):
        """Boolean mask of titles allowed by age and the hard filters."""
        df, mask = self.df, np.ones(len(self.df), bool)
        if age < 18:
            mask &= ~df["rating"].isin(ADULT_RATINGS).to_numpy()
        if req["type"]:
            mask &= (df["type"] == req["type"]).to_numpy()
        if req["audience"] == "family":
            mask &= df["rating"].isin(FAMILY_RATINGS).to_numpy()
        if req["year_min"]:
            mask &= (df["release_year"] >= req["year_min"]).to_numpy()
        if req["year_max"]:
            mask &= (df["release_year"] <= req["year_max"]).to_numpy()
        mask &= self._length_mask(req)
        avoid = set(req["exclude_genres"])
        for mood in req["exclude_moods"]:
            avoid |= set(MOODS[mood].avoid)
        if avoid:
            mask &= ~self._genre_hit(avoid)
        return mask

    def _length_mask(self, req):
        """Mask for the 'short' / 'long' / max-minutes length filters."""
        mask = np.ones(len(self.df), bool)
        is_movie = (self.df["type"] == "Movie").to_numpy()
        dur = self.df["dur_num"].to_numpy()
        if req["length"] == "short":
            mask &= np.where(is_movie, dur <= SHORT_MOVIE_MIN,
                             dur <= SHORT_SHOW_SEASONS)
        elif req["length"] == "long":
            mask &= np.where(is_movie, dur >= LONG_MOVIE_MIN,
                             dur >= LONG_SHOW_SEASONS)
        if req["max_minutes"]:
            mask &= np.where(is_movie, dur <= req["max_minutes"], True)
        return mask

    def _text_similarity(self, req, mask):
        """TF-IDF similarity to the request, scaled by the best allowed hit.

        Returns (similarity array, whether the request had any text).
        """
        query = " ".join(
            sorted(req["keywords"])
            + [MOODS[m].expand for m in req["moods"]]
            + sorted(req["genres"])
        )
        has_signal = bool(query.strip())
        if not has_signal:
            return np.zeros(len(self.df)), False
        cos = linear_kernel(
            self.tfidf.transform([query]), self.tfidf_matrix
        ).ravel()
        cmax = cos[mask].max() if mask.any() else 0
        return (cos / cmax if cmax > 0 else cos), True

    def _genre_score(self, explicit, mood_genres):
        """Genre match: 1.0 for a named genre, less for a mood's genres."""
        size = len(self.df)
        named = (self._genre_hit(explicit).astype(float)
                 if explicit else np.zeros(size))
        implied = (self._genre_hit(mood_genres).astype(float)
                   * MOOD_GENRE_WEIGHT if mood_genres else np.zeros(size))
        return np.maximum(named, implied)

    @staticmethod
    def _blend(cos, genre, mood, use_genre, use_mood):
        """Weighted average of the text, genre and mood scores."""
        w_text = W_TEXT
        w_genre = W_GENRE if use_genre else 0
        w_mood = W_MOOD if use_mood else 0
        return ((w_text * cos + w_genre * genre + w_mood * mood)
                / (w_text + w_genre + w_mood))

    def _candidates(self, req, age, prefs):
        """Allowed-title mask and similarity to the viewer's liked titles."""
        mask = self._filter(req, age)
        liked, disliked = self._pref_idx(prefs)
        if disliked:        # thumbs-down titles never come back
            mask[disliked] = False
        return mask, self._liked_similarity(liked)

    def _score(self, req, mask, sim):
        """Blend text, genre, mood and liked-similarity into one score."""
        explicit = _explicit_genres(req)
        mood_genres = {g for m in req["moods"] for g in MOODS[m].genres}
        cos, has_signal = self._text_similarity(req, mask)
        genre = self._genre_score(explicit, mood_genres)
        score = self._blend(
            cos, genre, self._mood_score(req["moods"]),
            bool(explicit or mood_genres), bool(req["moods"]),
        )
        if has_signal:   # a title must share words or a genre to be shown
            mask &= (cos > 0) | (genre > 0)
        score = score + LIKED_BOOST * sim
        return np.where(
            mask,
            score + self.df["release_year"].to_numpy() / YEAR_TIE_BREAK,
            -1,
        )

    def search(self, req, age, top_n=5, offset=0, prefs=None):
        """Rank the catalog for a request and return one page of cards."""
        mask, sim = self._candidates(req, age, prefs)
        explicit = _explicit_genres(req)
        score = self._score(req, mask, sim)
        order = [i for i in np.argsort(-score) if score[i] > 0]
        cards = [
            self._card(i, score[i], self._why(i, req, explicit, sim[i]))
            for i in order[offset:offset + top_n]
        ]
        return {
            "results": cards,
            "total": len(order),
            "has_more": offset + top_n < len(order),
        }

    def _why(self, i, req, explicit, sim_i):
        """Reason text for row i, noting if it resembles liked titles."""
        reason = self._reason(self.df.iloc[i], req, explicit)
        if sim_i > SIMILAR_THRESHOLD:
            reason += " | similar to titles you liked"
        return reason

    # ------------------------------------------------------------------
    def _card(self, i, score, reason):
        """Build the display card for row i."""
        row = self.df.iloc[i]
        return {
            "title": row["title"], "type": row["type"],
            "year": int(row["release_year"]), "rating": row["rating"] or "NR",
            "duration": row["duration"], "genres": row["listed_in"],
            "cast": row["cast"], "director": row["director"],
            "description": row["description"],
            "match": int(round(min(max(score, 0), 1) * 100)),
            "reason": reason,
            "feats": row[FEATURE_COLS].tolist(),
        }

    def _pref_idx(self, prefs):
        """Row indexes of the liked and disliked titles."""
        prefs = prefs or {}

        def look(keys):
            return [self._key_to_idx[(title.lower(), year)]
                    for title, year in keys
                    if (title.lower(), year) in self._key_to_idx]

        return look(prefs.get("liked", [])), look(prefs.get("disliked", []))

    def _liked_similarity(self, liked):
        """Similarity of every title to the centroid of the liked ones."""
        if not liked:
            return np.zeros(len(self.df))
        centroid = np.asarray(self.tfidf_matrix[liked].mean(axis=0))
        sim = linear_kernel(centroid, self.tfidf_matrix).ravel()
        sim[liked] = 0              # do not just repeat the liked titles
        return sim / sim.max() if sim.max() > 0 else sim

    def _allowed(self, age, type_choice, prefs):
        """Mask of titles the viewer may be shown (age, type, dislikes)."""
        mask = np.ones(len(self.df), bool)
        if age < 18:
            mask &= ~self.df["rating"].isin(ADULT_RATINGS).to_numpy()
        if type_choice:
            mask &= (self.df["type"] == type_choice).to_numpy()
        mask[self._pref_idx(prefs)[1]] = False
        return mask

    def recent(self, age, type_choice=None, n=5, prefs=None):
        """Newest additions to the catalog.

        The dataset has no popularity data, so this stands in for
        'trending'.
        """
        mask = self._allowed(age, type_choice, prefs)
        key = (self.df["added"].fillna(pd.Timestamp("1900-01-01"))
               .astype("int64").to_numpy())
        order = [i for i in np.argsort(-key) if mask[i]][:n]
        return [self._card(i, 0.0, "Recently added to the catalog")
                for i in order]

    def surprise(self, age, type_choice=None, moods=(), prefs=None, n=3):
        """Random picks.

        With a mood they come from that mood's best matches, otherwise
        from the whole catalog.  Set `engine.rng` to make it repeatable.
        """
        if moods:
            req = {
                "type": type_choice, "moods": set(moods),
                "exclude_moods": set(), "genres": set(),
                "exclude_genres": set(), "keywords": set(),
                "year_min": None, "year_max": None, "length": None,
                "max_minutes": None, "audience": None,
            }
            pool = self.search(req, age, top_n=40, prefs=prefs)["results"]
            return self.rng.sample(pool, min(n, len(pool)))
        idx = np.flatnonzero(self._allowed(age, type_choice, prefs))
        pick = self.rng.sample(list(idx), min(n, len(idx)))
        return [self._card(i, 0.0, "A surprise pick from the whole catalog")
                for i in pick]

    @staticmethod
    def _reason(row, req, explicit):
        """Short text saying why a title matched."""
        bits = []
        if req["moods"]:
            bits.append("mood: " + ", ".join(sorted(req["moods"])))
        wanted = explicit | {
            x for m in req["moods"] for x in MOODS[m].genres
        }
        genres = [g.strip() for g in row["listed_in"].split(",")
                  if any(w.lower() in g.lower() for w in wanted)]
        if genres:
            bits.append("genre: " + ", ".join(genres))
        desc = row["description"].lower()
        words = [k for k in sorted(req["keywords"]) if k in desc]
        if words:
            bits.append("story mentions: " + ", ".join(words))
        if bits:
            return "Matches your " + " | ".join(bits)
        return "Closest match to your filters"


MOOD_LABELS = {
    "scary": LABEL_INTENSE, "thrilling": LABEL_INTENSE,
    "angry": LABEL_INTENSE, "family": LABEL_FAMILY,
    "happy": LABEL_FEEL_GOOD, "romantic": LABEL_FEEL_GOOD,
    "motivating": LABEL_FEEL_GOOD, "dark": LABEL_DARK,
    "sad": LABEL_DARK, "relaxed": LABEL_CALM,
}


def _label_from_features(emotion, conflict, family, stakes):
    """Pick a mood tag from the average engineered features."""
    rules = (
        (conflict > .3 and stakes > .4, LABEL_INTENSE),
        (family > .4 and emotion > .25, LABEL_FAMILY),
        (emotion > .3 and conflict < .2, LABEL_FEEL_GOOD),
        (emotion < .25 < conflict, LABEL_DARK),
    )
    return next((label for hit, label in rules if hit), LABEL_MIXED)


def mood_label(results, moods=()):
    """Overall mood tag for a result set.

    Taken from the requested mood, else from the engineered features.
    """
    if not results:
        return LABEL_NO_DATA
    for mood in sorted(moods):
        if mood in MOOD_LABELS:
            return MOOD_LABELS[mood]
    emotion, conflict, family, stakes = np.mean(
        [r["feats"] for r in results], axis=0
    )
    return _label_from_features(emotion, conflict, family, stakes)
