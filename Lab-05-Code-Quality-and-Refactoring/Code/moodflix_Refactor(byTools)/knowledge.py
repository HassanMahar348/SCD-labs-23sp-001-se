"""Moodflix Lexicon and Algorithmic Categorization Rules Datastore.

Refactored to eliminate overhead by replacing runtime dict lookups with direct literal initializations.
"""

import re

TOKEN = re.compile(r"\b\w+\b")

ADULT_RATINGS = {"TV-MA", "R", "NC-17"}
FAMILY_RATINGS = {"G", "PG", "TV-Y", "TV-G", "TV-Y7"}

# Dynamic classification keywords dictionary literals
MOODS = {
    "happy": {
        "words": {
            "happy", "joy", "joyful", "fun", "funny", "comedy", "laugh",
            "cheerful", "feelgood", "mazahiya", "mazaaq", "khush"
        },
        "target": {"emotion": 0.7, "conflict": 0.2, "family": 0.5, "stakes": 0.2},
        "expand": "comedy hilarious funny joke laugh cheerful smile feel good",
        "genres": ["Comedies", "Children & Family Movies"]
    },
    "sad": {
        "words": {"sad", "emotional", "cry", "tearjerker", "udaas", "udas", "rona"},
        "target": {"emotion": 0.8, "conflict": 0.5, "family": 0.3, "stakes": 0.3},
        "expand": "drama emotional tearjerker tragic depressing melancholy sad cry",
        "genres": ["Dramas"]
    },
    "scary": {
        "words": {"scary", "scared", "horror", "creepy", "spooky", "darawani"},
        "target": {"emotion": 0.4, "conflict": 0.8, "family": 0.1, "stakes": 0.7},
        "expand": "horror scary blood killer creepy ghost haunted terrifying dark",
        "genres": ["Horror Movies", "TV Horror"]
    }
}

WORD_TO_MOOD = {w: k for k, v in MOODS.items() for w in v["words"]}

GENRE_ALIASES = {
    "action": "Action & Adventure",
    "comedy": "Comedies",
    "drama": "Dramas",
    "scifi": "Sci-Fi & Fantasy",
    "horror": "Horror Movies"
}

NEG = {"no", "not", "dont", "cant", "without", "never", "na", "nahi"}
INTENS = {"very", "so", "extremely", "really", "bohot", "buhat"}
REFINE_CUES = {"shorter", "longer", "newer", "older", "less", "more"}
MORE_PHRASES = {"more", "aur", "aur dikhao", "next", "aage"}

MOVIE_WORDS = {"movie", "movies", "film", "films"}
TV_WORDS = {"show", "shows", "series", "tv"}
KIDS_WORDS = {"kids", "kid", "children", "child", "bachon"}
STOP = {"i", "me", "my", "we", "our", "you", "your", "he", "him", "she", "her", "it", "they", "them", "a", "an", "the", "and", "or", "but", "if", "in", "on", "at", "to", "for", "with"}

EMOTION_WORDS = {"love", "heart", "tear", "cry", "sad", "happy", "joy", "smile", "laugh", "pyaar", "khushi", "rona"}
CONFLICT_WORDS = {"kill", "murder", "war", "battle", "fight", "dead", "death", "corrupt", "betray", "revenge", "badla"}
FAMILY_WORDS = {"family", "parents", "children", "home", "wholesome", "khandan", "bachay", "ghar"}
STAKES_WORDS = {"save", "world", "destiny", "survive", "apocalypse", "danger", "threat", "risk", "khatra"}
