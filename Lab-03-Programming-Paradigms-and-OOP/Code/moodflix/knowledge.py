"""Shared vocabulary: moods, genres and rating rules (taken from the notebook's ideas)."""
import re

TOKEN = re.compile(r"[a-z0-9\-']+")

# Ratings hidden from viewers under 18 (FR1) and allowed for "family" requests.
ADULT_RATINGS = {"R", "NC-17", "TV-MA", "NR", "UR"}
FAMILY_RATINGS = {"G", "PG", "TV-Y", "TV-Y7", "TV-Y7-FV", "TV-G", "TV-PG"}

# Word lists used by the notebook's feature engineering (emotion / conflict / ...).
EMOTION_WORDS = {"life", "love", "friends", "family", "home", "girl", "young"}
CONFLICT_WORDS = {"must", "find", "takes", "back"}
FAMILY_WORDS = {"family", "father", "home", "life", "young"}
STAKES_WORDS = {"must", "help", "takes", "back"}

# mood -> trigger words (English + Roman Urdu/Hindi), text to expand the search,
# genre hints (substring of Netflix 'listed_in'), target feature profile (0..1).
MOODS = {
    "happy": dict(
        words={"happy", "joy", "joyful", "fun", "funny", "comedy", "laugh", "cheerful", "feelgood",
               "mazahiya", "mazaaq", "khush", "khushi", "hasna", "hansi"},
        expand="comedy funny laugh fun feel-good friends hilarious",
        genres=["Comed"], target=dict(emotion=.7, conflict=.2, family=.5, stakes=.2)),
    "sad": dict(
        words={"sad", "emotional", "cry", "tearjerker", "udaas", "udas", "rona", "dukh"},
        expand="loss grief heartbreak emotional tragedy struggle",
        genres=["Drama"], target=dict(emotion=.8, conflict=.5, family=.3, stakes=.3)),
    "romantic": dict(
        words={"romantic", "romance", "love", "pyaar", "pyar", "mohabbat", "ishq"},
        expand="love romance relationship couple wedding falls in love",
        genres=["Romantic"], target=dict(emotion=.7, conflict=.3, family=.2, stakes=.2)),
    "scary": dict(
        words={"scary", "scared", "horror", "creepy", "spooky", "darawani", "daravni", "darr"},
        expand="horror terrifying haunted evil supernatural killer fear",
        genres=["Horror"], avoid=["Horror"], target=dict(emotion=.4, conflict=.8, family=.1, stakes=.7)),
    "thrilling": dict(
        words={"excited", "thrill", "thrilling", "adrenaline", "suspense", "intense"},
        expand="thriller chase danger deadly race against time mission",
        genres=["Action", "Thriller"], target=dict(emotion=.6, conflict=.8, family=.2, stakes=.9)),
    "dark": dict(
        words={"dark", "gritty", "bleak", "serious", "grim"},
        expand="crime murder corrupt violence dark secrets",
        genres=["Crime", "Thriller"], target=dict(emotion=.3, conflict=.8, family=.1, stakes=.7)),
    "relaxed": dict(
        words={"relax", "relaxed", "relaxing", "calm", "chill", "easy", "light", "lighthearted", "sukoon"},
        expand="gentle charming cozy easygoing slice of life",
        genres=[], target=dict(emotion=.3, conflict=.1, family=.5, stakes=.1)),
    "family": dict(
        words={"family", "wholesome", "khandan"},
        expand="family parents children together home wholesome",
        genres=["Children", "Family"], target=dict(emotion=.6, conflict=.2, family=.9, stakes=.2)),
    "motivating": dict(
        words={"motivating", "motivational", "inspiring", "inspirational", "uplifting", "motivated"},
        expand="inspiring overcome dream triumph determination true story",
        genres=["Sports", "Documentar"], target=dict(emotion=.6, conflict=.5, family=.3, stakes=.6)),
    "angry": dict(
        words={"angry", "rage", "revenge", "badla", "gussa"},
        expand="revenge fight rage vengeance betrayal",
        genres=["Action"], target=dict(emotion=.5, conflict=.9, family=.1, stakes=.8)),
}
WORD_TO_MOOD = {w: m for m, d in MOODS.items() for w in d["words"]}

# explicit genre word -> substring searched in Netflix 'listed_in'
GENRE_ALIASES = {
    "documentary": "Documentar", "documentaries": "Documentar", "docuseries": "Docuseries",
    "anime": "Anime", "crime": "Crime", "thriller": "Thriller", "thrillers": "Thriller",
    "action": "Action", "comedy": "Comed", "comedies": "Comed", "drama": "Drama", "dramas": "Drama",
    "scifi": "Sci-Fi", "sci-fi": "Sci-Fi", "fantasy": "Fantas", "kids": "Kids", "reality": "Reality",
    "mystery": "Mystery", "music": "Music", "sports": "Sports", "adventure": "Adventure",
    "international": "International", "horror": "Horror", "romance": "Romantic", "romantic": "Romantic",
}

NEG = {"less", "not", "no", "without", "avoid", "minus", "nothing"}
INTENS = {"too", "very", "so", "that"}
REFINE_CUES = {"less", "more", "but", "also", "shorter", "longer", "newer", "older", "another",
               "different", "instead", "too", "plus", "and"}
MORE_PHRASES = {"more", "show more", "more please", "next", "more results", "show me more", "aur", "mazeed"}
MOVIE_WORDS = {"movie", "movies", "film", "films"}
TV_WORDS = {"tv", "show", "shows", "series", "serial", "season", "seasons", "episodes"}
KIDS_WORDS = {"kids", "kid", "children", "child", "family"}
STOP = set("""a an the and or but for with about some something anything want like need give show find me my
i im i'm to of in on at is are be it its that this these those tonight today now please watch watching
good best nice great really very just any one two feel feeling mood movie movies film films tv series
shows show have has had can could would should what which who whom into from after before since than
then them they you your yours we our us tell suggest recommend looking look let lets also more less
too not no without avoid minus nothing kind type sort story stories violent""".split())
