"""Shared vocabulary: moods, genres and rating rules.

Taken from the notebook's ideas.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, FrozenSet, Tuple

TOKEN = re.compile(r"[a-z0-9\-']+")

# Ratings hidden from viewers under 18 (FR1) and allowed for "family" asks.
ADULT_RATINGS = {"R", "NC-17", "TV-MA", "NR", "UR"}
FAMILY_RATINGS = {
    "G", "PG", "TV-Y", "TV-Y7", "TV-Y7-FV", "TV-G", "TV-PG",
}

# Word lists used by the notebook's feature engineering.
EMOTION_WORDS = {"life", "love", "friends", "family", "home", "girl", "young"}
CONFLICT_WORDS = {"must", "find", "takes", "back"}
FAMILY_WORDS = {"family", "father", "home", "life", "young"}
STAKES_WORDS = {"must", "help", "takes", "back"}


@dataclass(frozen=True)
class Profile:
    """Target feature profile of a mood; every value is 0..1."""

    emotion: float
    conflict: float
    family: float
    stakes: float

    def as_tuple(self) -> Tuple[float, float, float, float]:
        """The four values in the order used by the feature columns."""
        return (self.emotion, self.conflict, self.family, self.stakes)


@dataclass(frozen=True)
class Mood:
    """One mood: trigger words, search text, genre hints, feature profile."""

    words: FrozenSet[str]      # English + Roman Urdu/Hindi trigger words
    expand: str                # text added to the search query
    genres: Tuple[str, ...]    # substrings of the Netflix 'listed_in'
    target: Profile
    avoid: Tuple[str, ...] = ()   # genres hidden when the mood is excluded


# One Mood object per mood name.
MOODS: Dict[str, Mood] = {
    "happy": Mood(
        words=frozenset({
                "cheerful", "comedy", "feelgood", "fun", "funny", "hansi",
                "happy", "hasna", "joy", "joyful", "khush", "khushi", "laugh",
                "mazaaq", "mazahiya"
            }),
        expand="comedy funny laugh fun feel-good friends hilarious",
        genres=("Comed",),
        target=Profile(0.7, 0.2, 0.5, 0.2),
    ),
    "sad": Mood(
        words=frozenset({
                "cry", "dukh", "emotional", "rona", "sad", "tearjerker",
                "udaas", "udas"
            }),
        expand="loss grief heartbreak emotional tragedy struggle",
        genres=("Drama",),
        target=Profile(0.8, 0.5, 0.3, 0.3),
    ),
    "romantic": Mood(
        words=frozenset({
                "ishq", "love", "mohabbat", "pyaar", "pyar", "romance",
                "romantic"
            }),
        expand="love romance relationship couple wedding falls in love",
        genres=("Romantic",),
        target=Profile(0.7, 0.3, 0.2, 0.2),
    ),
    "scary": Mood(
        words=frozenset({
                "creepy", "daravni", "darawani", "darr", "horror", "scared",
                "scary", "spooky"
            }),
        expand="horror terrifying haunted evil supernatural killer fear",
        genres=("Horror",),
        avoid=("Horror",),
        target=Profile(0.4, 0.8, 0.1, 0.7),
    ),
    "thrilling": Mood(
        words=frozenset({
                "adrenaline", "excited", "intense", "suspense", "thrill",
                "thrilling"
            }),
        expand="thriller chase danger deadly race against time mission",
        genres=("Action", "Thriller"),
        target=Profile(0.6, 0.8, 0.2, 0.9),
    ),
    "dark": Mood(
        words=frozenset({
                "bleak", "dark", "grim", "gritty", "serious"
            }),
        expand="crime murder corrupt violence dark secrets",
        genres=("Crime", "Thriller"),
        target=Profile(0.3, 0.8, 0.1, 0.7),
    ),
    "relaxed": Mood(
        words=frozenset({
                "calm", "chill", "easy", "light", "lighthearted", "relax",
                "relaxed", "relaxing", "sukoon"
            }),
        expand="gentle charming cozy easygoing slice of life",
        genres=(),
        target=Profile(0.3, 0.1, 0.5, 0.1),
    ),
    "family": Mood(
        words=frozenset({
                "family", "khandan", "wholesome"
            }),
        expand="family parents children together home wholesome",
        genres=("Children", "Family"),
        target=Profile(0.6, 0.2, 0.9, 0.2),
    ),
    "motivating": Mood(
        words=frozenset({
                "inspirational", "inspiring", "motivated", "motivating",
                "motivational", "uplifting"
            }),
        expand="inspiring overcome dream triumph determination true story",
        genres=("Sports", "Documentar"),
        target=Profile(0.6, 0.5, 0.3, 0.6),
    ),
    "angry": Mood(
        words=frozenset({
                "angry", "badla", "gussa", "rage", "revenge"
            }),
        expand="revenge fight rage vengeance betrayal",
        genres=("Action",),
        target=Profile(0.5, 0.9, 0.1, 0.8),
    ),
}
WORD_TO_MOOD = {
    word: name for name, mood in MOODS.items() for word in mood.words
}

# explicit genre word -> substring searched in Netflix 'listed_in'
GENRE_ALIASES = {
    "documentary": "Documentar", "documentaries": "Documentar",
    "docuseries": "Docuseries", "anime": "Anime", "crime": "Crime",
    "thriller": "Thriller", "thrillers": "Thriller", "action": "Action",
    "comedy": "Comed", "comedies": "Comed", "drama": "Drama",
    "dramas": "Drama", "scifi": "Sci-Fi", "sci-fi": "Sci-Fi",
    "fantasy": "Fantas", "kids": "Kids", "reality": "Reality",
    "mystery": "Mystery", "music": "Music", "sports": "Sports",
    "adventure": "Adventure", "international": "International",
    "horror": "Horror", "romance": "Romantic", "romantic": "Romantic",
}

NEG = {"less", "not", "no", "without", "avoid", "minus", "nothing"}
INTENS = {"too", "very", "so", "that"}
REFINE_CUES = {
    "less", "more", "but", "also", "shorter", "longer", "newer", "older",
    "another", "different", "instead", "too", "plus", "and",
}
MORE_PHRASES = {
    "more", "show more", "more please", "next", "more results",
    "show me more", "aur", "mazeed",
}
MOVIE_WORDS = {"movie", "movies", "film", "films"}
TV_WORDS = {
    "tv", "show", "shows", "series", "serial", "season", "seasons",
    "episodes",
}
KIDS_WORDS = {"kids", "kid", "children", "child", "family"}
STOP = set("""a an the and or but for with about some something anything want
like need give show find me my i im i'm to of in on at is are be it its that
this these those tonight today now please watch watching good best nice great
really very just any one two feel feeling mood movie movies film films tv
series shows show have has had can could would should what which who whom
into from after before since than then them they you your yours we our us
tell suggest recommend looking look let lets also more less too not no
without avoid minus nothing kind type sort story stories violent""".split())
