"""Moodflix web version (Streamlit).

Login, AI chat, posters, watchlist, like/dislike, surprise & recent.

Run:  streamlit run web_app.py
"""
import html
import os

import streamlit as st

import auth
import posters
import store
from chatbot import MoodflixBot, error_reply
from search_engine import Engine

HERE = os.path.dirname(os.path.abspath(__file__))
CHIPS = [
    ("\U0001F60A", "Happy"), ("\U0001F631", "Scary"),
    ("\u2764\uFE0F", "Romantic"), ("\U0001F33F", "Relaxed"),
    ("\U0001F622", "Sad"), ("\U0001F525", "Thrilling"),
]
TYPES = {"Any": None, "Movie": "Movie", "TV Show": "TV Show"}
GREETING = (
    "Hi! Tell me what you feel like watching, for example "
    "\u201ca funny family movie\u201d or "
    "\u201csomething dark and gripping after 2018\u201d. "
    "Then refine: \u201cshorter\u201d, \u201cless scary\u201d, "
    "\u201cmore\u201d. Use \U0001F44D / \U0001F44E so I learn your taste."
)
ACTION_LABELS = {
    "surprise": "\U0001F3B2 Surprise me",
    "recent": "\U0001F195 What's new?",
}
DATASET_NAMES = ("netflix_titles.csv", "netflix_titles_filled.csv")
POSTER_WIDTH = 150
AUTH_COLUMNS = [1, 1.3, 1]
CARD_COLUMNS = [1, 4]
BUTTON_COLUMNS = [3, 1, 1, 4]
PAGE_CSS = """<style>
#MainMenu, footer {visibility: hidden;}
.logo {color:#E50914; font-weight:800; letter-spacing:2px;
       font-size:2.6rem; margin:0;}
.tag {color:#808080; font-size:.75rem; font-weight:700;
      letter-spacing:1px; margin-bottom:1.2rem;}
.why {color:#e87c82; font-size:.85rem; font-style:italic;}
.ph {width:150px; height:220px;
     background:linear-gradient(160deg,#2b2b2b,#141414);
     border:1px solid #333; border-radius:6px; display:flex;
     flex-direction:column; align-items:center; justify-content:center;
     text-align:center; padding:10px; color:#bbb; font-size:.85rem;
     gap:6px;}
.ph span {font-size:2rem;}
</style>"""

ss = st.session_state


def init_state():
    """Give every session key a starting value."""
    ss.setdefault("user", None)
    ss.setdefault("messages", [])
    ss.setdefault("page", "Chat")
    ss.setdefault("type_choice", "Any")


def esc(text):
    """Escape '$' in dataset text: markdown would start a math formula."""
    return str(text).replace("$", "\\$")


def dataset_path():
    """Path of the catalog CSV, or None when it cannot be found."""
    candidates = [os.environ.get("MOODFLIX_DATA")]
    candidates += [os.path.join(HERE, name) for name in DATASET_NAMES]
    return next((p for p in candidates if p and os.path.exists(p)), None)


@st.cache_resource(show_spinner="Loading the catalog\u2026")
def load_engine():
    """Load the search engine once and share it between sessions."""
    path = dataset_path()
    if not path:
        st.error("Dataset not found. Put netflix_titles.csv next to "
                 "web_app.py (or set the MOODFLIX_DATA environment "
                 "variable).")
        st.stop()
    return Engine(path)


# ------------------------------------------------ actions (button callbacks)
def greeting_messages():
    """A fresh chat that holds only the welcome message."""
    return [{"role": "assistant", "text": GREETING}]


def start_session(user):
    """Sign the viewer in and open an empty chat."""
    ss.user = user
    ss.bot = MoodflixBot(load_engine(), user["age"])
    ss.bot.prefs = store.prefs(user["id"])
    ss.messages = greeting_messages()
    ss.page, ss.pending = "Chat", None


def logout():
    """Forget the signed-in viewer and the chat."""
    ss.user = ss.bot = ss.pending = None
    ss.messages = []


def clear_chat():
    """Empty the chat and forget the current search."""
    ss.bot.reset()
    ss.messages = greeting_messages()


def queue_action(kind, text="", go_chat=True):
    """Remember an action to run on the next page run."""
    ss.pending = (kind, text)
    if go_chat:
        ss.page = "Chat"


def toggle_watch(card, saved):
    """Add a title to the watchlist, or remove it when already saved."""
    uid = ss.user["id"]
    if saved:
        store.remove_watch(uid, card["title"], card["year"])
    else:
        store.add_watch(uid, card)


def vote(card, value):
    """Like (1) or dislike (-1) a title; voting again clears the vote."""
    uid, key = ss.user["id"], (card["title"], card["year"])
    now = store.feedback(uid).get(key, 0)
    store.set_feedback(uid, card["title"], card["year"],
                       0 if now == value else value)
    ss.bot.prefs = store.prefs(uid)   # the next search uses the new taste


def get_reply(bot, kind, text, choice):
    """Ask the bot for the reply that belongs to a queued action."""
    if kind == "text":
        return bot.handle(text, choice)
    return {"surprise": bot.surprise, "recent": bot.recent}[kind](choice)


def add_posters(reply):
    """Attach a poster URL (or '') to every result of a reply."""
    urls = posters.get_posters(reply["results"])
    for item in reply["results"]:
        item["poster"] = urls.get((item["title"], item["year"]), "")


def run_action(kind, text):
    """Run a queued action and add the question and answer to the chat."""
    bot, choice = ss.bot, TYPES[ss.type_choice]
    ss.messages.append(
        {"role": "user", "text": ACTION_LABELS.get(kind, text)}
    )
    with st.spinner("Moodflix is thinking\u2026"):
        try:
            reply = get_reply(bot, kind, text, choice)
            add_posters(reply)
        # The page must show any bot or network error, never crash.
        except Exception as exc:  # pylint: disable=broad-exception-caught
            reply = error_reply(exc)
    ss.messages.append({"role": "assistant", **reply})


# ------------------------------------------------------- pieces of the page
def try_auth(action, *args):
    """Run a login / sign-up call; open the chat or show the problem."""
    try:
        start_session(action(*args))
        st.rerun()
    except auth.AuthError as exc:
        st.error(str(exc))


def login_form():
    """The sign-in form."""
    with st.form("login"):
        ident = st.text_input("Username or email")
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Sign In", type="primary"):
            try_auth(auth.login, ident, password)


def signup_form():
    """The create-account form."""
    with st.form("signup"):
        name = st.text_input("Username")
        email = st.text_input("Email")
        dob = st.text_input("Date of birth (YYYY-MM-DD)")
        pw1 = st.text_input("Password (8+ characters, letter + digit)",
                            type="password")
        pw2 = st.text_input("Confirm password", type="password")
        if st.form_submit_button("Create account", type="primary"):
            try_auth(auth.signup, name, email, dob, pw1, pw2)


def auth_screen():
    """Logo plus the sign-in and create-account tabs."""
    st.markdown(
        '<p class="logo" style="text-align:center">MOODFLIX</p>'
        '<p class="tag" style="text-align:center">'
        "TELL ME YOUR MOOD. I'LL FIND WHAT TO WATCH.</p>",
        unsafe_allow_html=True)
    _, mid, _ = st.columns(AUTH_COLUMNS)
    with mid:
        tab_in, tab_up = st.tabs(["Sign In", "Create account"])
        with tab_in:
            login_form()
        with tab_up:
            signup_form()


def render_poster(item):
    """Show the poster image, or a placeholder with the title."""
    if item.get("poster"):
        st.image(item["poster"], width=POSTER_WIDTH)
    else:
        st.markdown(
            '<div class="ph"><span>\U0001F3AC</span>'
            f'<b>{html.escape(item["title"])}</b></div>',
            unsafe_allow_html=True)


def render_details(item):
    """Title, facts, description and the reason for the match."""
    st.markdown(f"**{esc(item['title'])}**")
    match = f" \u2022 {item['match']}% match" if item.get("match") else ""
    st.caption(esc(f"{item['type']} \u2022 {item['year']} \u2022 "
                   f"{item['rating']} \u2022 {item['duration']}{match}"))
    st.caption(esc(item["genres"]))
    st.write(esc(item["description"]))
    if item.get("reason"):
        st.markdown(
            f'<span class="why">{html.escape(item["reason"])}</span>',
            unsafe_allow_html=True)


def render_buttons(item, key, saved, my_vote):
    """Watchlist, like and dislike buttons for one title."""
    col_watch, col_like, col_dislike, _ = st.columns(BUTTON_COLUMNS)
    col_watch.button(
        "\u2705 In watchlist" if saved else "\u2795 Watchlist",
        key=f"w_{key}", on_click=toggle_watch, args=(item, saved))
    col_like.button(
        "\U0001F44D", key=f"l_{key}",
        type="primary" if my_vote == 1 else "secondary",
        on_click=vote, args=(item, 1))
    col_dislike.button(
        "\U0001F44E", key=f"d_{key}",
        type="primary" if my_vote == -1 else "secondary",
        on_click=vote, args=(item, -1))


def render_card(item, key, watch_keys, fb):
    """One result: poster on the left, details and buttons on the right."""
    title_year = (item["title"], item["year"])
    col_poster, col_info = st.columns(CARD_COLUMNS)
    with col_poster:
        render_poster(item)
    with col_info:
        render_details(item)
        render_buttons(item, key, title_year in watch_keys,
                       fb.get(title_year))
    st.divider()


def sidebar():
    """Menu, type filter, quick actions and the status caption."""
    with st.sidebar:
        st.markdown('<p class="logo" style="font-size:1.6rem">MOODFLIX</p>',
                    unsafe_allow_html=True)
        st.write(f"\U0001F464 **{ss.user['username']}**")
        st.radio("Menu", ["Chat", "Watchlist"], key="page")
        st.radio("Show me", list(TYPES), key="type_choice", horizontal=True)
        st.button("\U0001F3B2 Surprise me", on_click=queue_action,
                  args=("surprise",))
        st.button("\U0001F195 Recently added", on_click=queue_action,
                  args=("recent",))
        st.button("Clear chat", on_click=clear_chat)
        st.button("Log out", on_click=logout)
        group = ("18+" if ss.user["age"] >= 18
                 else "under 18 (mature titles hidden)")
        poster_state = ("on" if posters.enabled()
                        else "off (set TMDB_API_KEY)")
        st.caption(f"Viewing as {group}  \n"
                   f"Mode: {ss.bot.mode}  \n"
                   f"Posters: {poster_state}")


def mood_chips():
    """One quick-mood button per chip."""
    cols = st.columns(len(CHIPS))
    for col, (emoji, name) in zip(cols, CHIPS):
        col.button(f"{emoji} {name}", key=f"chip_{name}",
                   on_click=queue_action,
                   args=("text", f"I'm in a {name.lower()} mood"))


def process_pending():
    """Read the chat box, then run whatever action is waiting."""
    prompt = st.chat_input("Describe what you feel like watching\u2026")
    if prompt:
        ss.pending = ("text", prompt)
    pending = ss.pop("pending", None)
    if pending:
        run_action(*pending)


def render_message(index, message, watch_keys, fb):
    """One chat message with its mood tag, cards and 'Show more'."""
    with st.chat_message(message["role"]):
        st.write(esc(message["text"]))
        if message.get("mood"):
            st.markdown(f"**Content mood:** {message['mood']}")
        for i, item in enumerate(message.get("results", [])):
            render_card(item, f"{index}_{i}", watch_keys, fb)
        if index == len(ss.messages) - 1 and message.get("has_more"):
            st.button("Show more", key=f"more_{index}",
                      on_click=queue_action, args=("text", "more"))


def chat_page():
    """The chat: mood chips, the input box and the conversation."""
    mood_chips()
    process_pending()
    uid = ss.user["id"]
    watch_keys = {(w["title"], w["year"]) for w in store.watchlist(uid)}
    fb = store.feedback(uid)
    for index, message in enumerate(ss.messages):
        render_message(index, message, watch_keys, fb)


def watchlist_page():
    """The viewer's saved titles."""
    uid = ss.user["id"]
    st.subheader("\U0001F516 My Watchlist")
    items = store.watchlist(uid)
    if not items:
        st.info("Nothing saved yet. Press \u2795 Watchlist on any title "
                "in the chat.")
        return
    urls = posters.get_posters(items)
    watch_keys = {(w["title"], w["year"]) for w in items}
    fb = store.feedback(uid)
    for i, item in enumerate(items):
        item["poster"] = urls.get((item["title"], item["year"]), "")
        render_card(item, f"wl_{i}", watch_keys, fb)


# ------------------------------------------------------------------- main
def main():
    """Set up the page, then show the sign-in or the signed-in view."""
    st.set_page_config(page_title="Moodflix", page_icon="\U0001F3AC",
                       layout="wide")
    st.markdown(PAGE_CSS, unsafe_allow_html=True)
    init_state()
    if ss.user is None:
        auth_screen()
        return
    sidebar()
    if ss.page == "Chat":
        chat_page()
    else:
        watchlist_page()


main()
