"""Loads the dataset, builds the search index and ranks titles for a request (FR4, FR5, FR6)."""
import random

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

from knowledge import (ADULT_RATINGS, FAMILY_RATINGS, MOODS, GENRE_ALIASES, EMOTION_WORDS,
                       CONFLICT_WORDS, FAMILY_WORDS, STAKES_WORDS)

REQUIRED = ["type", "title", "release_year", "rating", "duration", "listed_in", "description"]
TEXT_COLS = ["director", "cast", "country", "rating", "listed_in", "description", "duration", "title"]


def _count(words, targets, cap=3):
    return min(sum(w in targets for w in words), cap) / cap


class Engine:
    def __init__(self, csv_path):
        df = pd.read_csv(csv_path)
        missing = [c for c in REQUIRED if c not in df.columns]
        if missing:
            raise ValueError(f"Dataset is missing columns: {missing}")
        for c in TEXT_COLS:
            if c not in df.columns:
                df[c] = ""
            df[c] = df[c].fillna("").astype(str)
        df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce").fillna(0).astype(int)
        df["dur_num"] = pd.to_numeric(df["duration"].str.extract(r"(\d+)")[0], errors="coerce")
        df = df.drop_duplicates(subset=["title", "release_year"]).reset_index(drop=True)

        # Engineered mood features (same idea as the notebook, scaled to 0..1)
        words = df["description"].str.lower().str.replace(r"[^a-z ]+", " ", regex=True).str.split()
        df["f_emotion"] = words.apply(lambda w: _count(w, EMOTION_WORDS))
        df["f_conflict"] = words.apply(lambda w: _count(w, CONFLICT_WORDS))
        df["f_family"] = words.apply(lambda w: float(any(x in FAMILY_WORDS for x in w)))
        df["f_stakes"] = words.apply(lambda w: float(any(x in STAKES_WORDS for x in w)))
        self.df = df
        self.max_year = int(df["release_year"].max())
        added = df["date_added"].astype(str).str.strip() if "date_added" in df.columns else pd.Series("", index=df.index)
        df["added"] = pd.to_datetime(added, errors="coerce")
        self._key_to_idx = {(t.lower(), y): i for i, (t, y) in enumerate(zip(df["title"], df["release_year"]))}

        self.tfidf = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
        docs = (df["title"] + " ") + (df["listed_in"] + " ") * 2 + df["description"] + " " + df["cast"]
        self.X = self.tfidf.fit_transform(docs)
        self._genre_lc = df["listed_in"].str.lower()

    # ------------------------------------------------------------------
    def _genre_hit(self, substrs):
        hit = np.zeros(len(self.df), bool)
        for g in substrs:
            hit |= self._genre_lc.str.contains(g.lower(), regex=False).values
        return hit

    def _mood_score(self, moods):
        if not moods:
            return np.zeros(len(self.df))
        feats = self.df[["f_emotion", "f_conflict", "f_family", "f_stakes"]].values
        scores = []
        for m in moods:
            t = MOODS[m]["target"]
            tv = np.array([t["emotion"], t["conflict"], t["family"], t["stakes"]])
            scores.append(1 - np.abs(feats - tv).mean(axis=1))
        return np.mean(scores, axis=0)

    def _filter(self, req, age):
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

    def search(self, req, age, top_n=5, offset=0, prefs=None):
        df = self.df
        mask = self._filter(req, age)
        liked, disliked = self._pref_idx(prefs)
        if disliked:                      # titles the viewer gave a thumbs-down never come back
            mask[disliked] = False
        sim = self._liked_similarity(liked)

        explicit = {GENRE_ALIASES.get(g, g) for g in req["genres"]}
        mood_genres = {g for m in req["moods"] for g in MOODS[m]["genres"]}
        query = " ".join(sorted(req["keywords"]) + [MOODS[m]["expand"] for m in req["moods"]] +
                         sorted(req["genres"]))
        has_signal = bool(query.strip())

        cos = linear_kernel(self.tfidf.transform([query]), self.X).ravel() if has_signal else np.zeros(len(df))
        cmax = cos[mask].max() if mask.any() else 0
        cos = cos / cmax if cmax > 0 else cos
        g_explicit = self._genre_hit(explicit).astype(float) if explicit else np.zeros(len(df))
        g_mood = self._genre_hit(mood_genres).astype(float) * 0.6 if mood_genres else np.zeros(len(df))
        genre = np.maximum(g_explicit, g_mood)
        mood = self._mood_score(req["moods"])

        w_c, w_g, w_m = 0.5, (0.3 if (explicit or mood_genres) else 0), (0.2 if req["moods"] else 0)
        score = (w_c * cos + w_g * genre + w_m * mood) / (w_c + w_g + w_m)
        if has_signal:   # a title must share words or a genre with the request to be shown
            mask &= (cos > 0) | (genre > 0)
        score = score + 0.15 * sim        # small boost for titles similar to ones the viewer liked
        score = np.where(mask, score + df["release_year"].values / 1e7, -1)  # newer wins ties

        order = np.argsort(-score)
        order = [i for i in order if score[i] > 0]
        page = order[offset:offset + top_n]
        out = []
        for i in page:
            reason = self._reason(df.iloc[i], req, explicit)
            if sim[i] > 0.2:
                reason += " | similar to titles you liked"
            out.append(self._card(i, score[i], reason))
        return dict(results=out, total=len(order), has_more=offset + top_n < len(order))

    # ------------------------------------------------------------------
    def _card(self, i, score, reason):
        r = self.df.iloc[i]
        return dict(
            title=r["title"], type=r["type"], year=int(r["release_year"]), rating=r["rating"] or "NR",
            duration=r["duration"], genres=r["listed_in"], cast=r["cast"], director=r["director"],
            description=r["description"], match=int(round(min(max(score, 0), 1) * 100)), reason=reason,
            feats=r[["f_emotion", "f_conflict", "f_family", "f_stakes"]].tolist())

    def _pref_idx(self, prefs):
        prefs = prefs or {}
        look = lambda keys: [self._key_to_idx[(t.lower(), y)] for t, y in keys if (t.lower(), y) in self._key_to_idx]
        return look(prefs.get("liked", [])), look(prefs.get("disliked", []))

    def _liked_similarity(self, liked):
        if not liked:
            return np.zeros(len(self.df))
        centroid = np.asarray(self.X[liked].mean(axis=0))
        sim = linear_kernel(centroid, self.X).ravel()
        sim[liked] = 0                        # do not just repeat the liked titles themselves
        return sim / sim.max() if sim.max() > 0 else sim

    def _allowed(self, age, type_choice, prefs):
        mask = np.ones(len(self.df), bool)
        if age < 18:
            mask &= ~self.df["rating"].isin(ADULT_RATINGS).values
        if type_choice:
            mask &= (self.df["type"] == type_choice).values
        mask[self._pref_idx(prefs)[1]] = False
        return mask

    def recent(self, age, type_choice=None, n=5, prefs=None):
        """Newest additions to the catalog (the dataset has no popularity data, so this stands in for 'trending')."""
        mask = self._allowed(age, type_choice, prefs)
        key = self.df["added"].fillna(pd.Timestamp("1900-01-01")).astype("int64").values
        order = [i for i in np.argsort(-key) if mask[i]][:n]
        return [self._card(i, 0.0, "Recently added to the catalog") for i in order]

    def surprise(self, age, type_choice=None, moods=(), prefs=None, n=3, rng=random):
        """Random picks. With a mood they come from that mood's best matches, otherwise from the whole catalog."""
        if moods:
            req = dict(type=type_choice, moods=set(moods), exclude_moods=set(), genres=set(), exclude_genres=set(),
                       keywords=set(), year_min=None, year_max=None, length=None, max_minutes=None, audience=None)
            pool = self.search(req, age, top_n=40, prefs=prefs)["results"]
            return rng.sample(pool, min(n, len(pool)))
        idx = np.flatnonzero(self._allowed(age, type_choice, prefs))
        pick = rng.sample(list(idx), min(n, len(idx)))
        return [self._card(i, 0.0, "A surprise pick from the whole catalog") for i in pick]

    @staticmethod
    def _reason(row, req, explicit):
        bits = []
        if req["moods"]:
            bits.append("mood: " + ", ".join(sorted(req["moods"])))
        gl = [g.strip() for g in row["listed_in"].split(",")
              if any(e.lower() in g.lower() for e in explicit | {x for m in req["moods"] for x in MOODS[m]["genres"]})]
        if gl:
            bits.append("genre: " + ", ".join(gl))
        desc = row["description"].lower()
        kw = [k for k in sorted(req["keywords"]) if k in desc]
        if kw:
            bits.append("story mentions: " + ", ".join(kw))
        return "Matches your " + " | ".join(bits) if bits else "Closest match to your filters"


MOOD_LABELS = {
    "scary": "\U0001F525 Intense & Thrilling", "thrilling": "\U0001F525 Intense & Thrilling",
    "angry": "\U0001F525 Intense & Thrilling", "family": "\u2764\uFE0F Heartwarming & Family-Friendly",
    "happy": "\U0001F60A Feel-Good & Uplifting", "romantic": "\U0001F60A Feel-Good & Uplifting",
    "motivating": "\U0001F60A Feel-Good & Uplifting", "dark": "\U0001F311 Dark & Serious",
    "sad": "\U0001F311 Dark & Serious", "relaxed": "\U0001F33F Calm & Easy-going",
}


def mood_label(results, moods=()):
    """Overall mood tag for a result set: from the requested mood, else from the engineered features."""
    if not results:
        return "\U0001F3AC Not enough data"
    for m in sorted(moods):
        if m in MOOD_LABELS:
            return MOOD_LABELS[m]
    e, c, f, s = np.mean([r["feats"] for r in results], axis=0)
    if c > .3 and s > .4:
        return "\U0001F525 Intense & Thrilling"
    if f > .4 and e > .25:
        return "\u2764\uFE0F Heartwarming & Family-Friendly"
    if e > .3 and c < .2:
        return "\U0001F60A Feel-Good & Uplifting"
    if c > .25 and e < .25:
        return "\U0001F311 Dark & Serious"
    return "\U0001F3AD Balanced / Mixed Mood"
