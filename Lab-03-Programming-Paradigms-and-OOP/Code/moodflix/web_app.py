"""Moodflix web version (Streamlit): login, AI chat, posters, watchlist, like/dislike, surprise & recent.

Run:  streamlit run web_app.py
"""
import html
import os

import streamlit as st

import auth
import posters
import store
from chatbot import MoodflixBot
from search_engine import Engine

HERE = os.path.dirname(os.path.abspath(__file__))
CHIPS = [("\U0001F60A", "Happy"), ("\U0001F631", "Scary"), ("\u2764\uFE0F", "Romantic"),
         ("\U0001F33F", "Relaxed"), ("\U0001F622", "Sad"), ("\U0001F525", "Thrilling")]
TYPES = {"Any": None, "Movie": "Movie", "TV Show": "TV Show"}
GREETING = ("Hi! Tell me what you feel like watching, for example \u201ca funny family movie\u201d or "
            "\u201csomething dark and gripping after 2018\u201d. Then refine: \u201cshorter\u201d, \u201cless scary\u201d, "
            "\u201cmore\u201d. Use \U0001F44D / \U0001F44E so I learn your taste.")

st.set_page_config(page_title="Moodflix", page_icon="\U0001F3AC", layout="wide")
st.markdown("""<style>
#MainMenu, footer {visibility: hidden;}
.logo {color:#E50914; font-weight:800; letter-spacing:2px; font-size:2.6rem; margin:0;}
.tag {color:#808080; font-size:.75rem; font-weight:700; letter-spacing:1px; margin-bottom:1.2rem;}
.why {color:#e87c82; font-size:.85rem; font-style:italic;}
.ph {width:150px; height:220px; background:linear-gradient(160deg,#2b2b2b,#141414); border:1px solid #333;
     border-radius:6px; display:flex; flex-direction:column; align-items:center; justify-content:center;
     text-align:center; padding:10px; color:#bbb; font-size:.85rem; gap:6px;}
.ph span {font-size:2rem;}
</style>""", unsafe_allow_html=True)

ss = st.session_state
ss.setdefault("user", None)
ss.setdefault("messages", [])
ss.setdefault("page", "Chat")
ss.setdefault("type_choice", "Any")


def esc(text):
    """Dataset text goes through markdown; a '$' would start a math formula, so escape it."""
    return str(text).replace("$", "\\$")


@st.cache_resource(show_spinner="Loading the catalog\u2026")
def load_engine():
    candidates = [os.environ.get("MOODFLIX_DATA"), os.path.join(HERE, "netflix_titles.csv"),
                  os.path.join(HERE, "netflix_titles_filled.csv")]
    path = next((p for p in candidates if p and os.path.exists(p)), None)
    if not path:
        st.error("Dataset not found. Put netflix_titles.csv next to web_app.py "
                 "(or set the MOODFLIX_DATA environment variable).")
        st.stop()
    return Engine(path)


# ---------------------------------------------------------------- actions (button callbacks)
def start_session(user):
    ss.user = user
    ss.bot = MoodflixBot(load_engine(), user["age"])
    ss.bot.prefs = store.prefs(user["id"])
    ss.messages = [dict(role="assistant", text=GREETING)]
    ss.page, ss.pending = "Chat", None


def logout():
    ss.user = ss.bot = ss.pending = None
    ss.messages = []


def clear_chat():
    ss.bot.reset()
    ss.messages = [dict(role="assistant", text=GREETING)]


def queue(kind, text="", go_chat=True):
    ss.pending = (kind, text)
    if go_chat:
        ss.page = "Chat"


def toggle_watch(card, saved):
    uid = ss.user["id"]
    if saved:
        store.remove_watch(uid, card["title"], card["year"])
    else:
        store.add_watch(uid, card)


def vote(card, value):
    uid, key = ss.user["id"], (card["title"], card["year"])
    now = store.feedback(uid).get(key, 0)
    store.set_feedback(uid, card["title"], card["year"], 0 if now == value else value)
    ss.bot.prefs = store.prefs(uid)       # the next search already uses the new taste


def run_action(kind, text):
    bot, choice = ss.bot, TYPES[ss.type_choice]
    labels = {"surprise": "\U0001F3B2 Surprise me", "recent": "\U0001F195 What's new?"}
    ss.messages.append(dict(role="user", text=labels.get(kind, text)))
    with st.spinner("Moodflix is thinking\u2026"):
        try:
            reply = {"text": bot.handle, "surprise": bot.surprise, "recent": bot.recent}[kind]
            reply = reply(text, choice) if kind == "text" else reply(choice)
            urls = posters.get_posters(reply["results"])
            for r in reply["results"]:
                r["poster"] = urls.get((r["title"], r["year"]), "")
        except Exception as exc:
            reply = dict(text=f"Sorry, something went wrong ({exc}). Please try again.", results=[], mood="")
    ss.messages.append(dict(role="assistant", **reply))


# ---------------------------------------------------------------- pieces of the page
def auth_screen():
    st.markdown('<p class="logo" style="text-align:center">MOODFLIX</p>'
                '<p class="tag" style="text-align:center">TELL ME YOUR MOOD. I\'LL FIND WHAT TO WATCH.</p>',
                unsafe_allow_html=True)
    _, mid, _ = st.columns([1, 1.3, 1])
    with mid:
        tab_in, tab_up = st.tabs(["Sign In", "Create account"])
        with tab_in, st.form("login"):
            ident = st.text_input("Username or email")
            pw = st.text_input("Password", type="password")
            if st.form_submit_button("Sign In", type="primary"):
                try:
                    start_session(auth.login(ident, pw))
                    st.rerun()
                except auth.AuthError as exc:
                    st.error(str(exc))
        with tab_up, st.form("signup"):
            name = st.text_input("Username")
            email = st.text_input("Email")
            dob = st.text_input("Date of birth (YYYY-MM-DD)")
            pw1 = st.text_input("Password (8+ characters, letter + digit)", type="password")
            pw2 = st.text_input("Confirm password", type="password")
            if st.form_submit_button("Create account", type="primary"):
                try:
                    start_session(auth.signup(name, email, dob, pw1, pw2))
                    st.rerun()
                except auth.AuthError as exc:
                    st.error(str(exc))


def poster(r):
    if r.get("poster"):
        st.image(r["poster"], width=150)
    else:
        st.markdown(f'<div class="ph"><span>\U0001F3AC</span><b>{html.escape(r["title"])}</b></div>',
                    unsafe_allow_html=True)


def card(r, key, watch_keys, fb):
    k = (r["title"], r["year"])
    c1, c2 = st.columns([1, 4])
    with c1:
        poster(r)
    with c2:
        st.markdown(f"**{esc(r['title'])}**")
        match = f" \u2022 {r['match']}% match" if r.get("match") else ""
        st.caption(esc(f"{r['type']} \u2022 {r['year']} \u2022 {r['rating']} \u2022 {r['duration']}{match}"))
        st.caption(esc(r["genres"]))
        st.write(esc(r["description"]))
        if r.get("reason"):
            st.markdown(f'<span class="why">{html.escape(r["reason"])}</span>', unsafe_allow_html=True)
        b1, b2, b3, _ = st.columns([3, 1, 1, 4])
        saved = k in watch_keys
        b1.button("\u2705 In watchlist" if saved else "\u2795 Watchlist", key=f"w_{key}",
                  on_click=toggle_watch, args=(r, saved))
        b2.button("\U0001F44D", key=f"l_{key}", type="primary" if fb.get(k) == 1 else "secondary",
                  on_click=vote, args=(r, 1))
        b3.button("\U0001F44E", key=f"d_{key}", type="primary" if fb.get(k) == -1 else "secondary",
                  on_click=vote, args=(r, -1))
    st.divider()


def sidebar():
    with st.sidebar:
        st.markdown('<p class="logo" style="font-size:1.6rem">MOODFLIX</p>', unsafe_allow_html=True)
        st.write(f"\U0001F464 **{ss.user['username']}**")
        st.radio("Menu", ["Chat", "Watchlist"], key="page")
        st.radio("Show me", list(TYPES), key="type_choice", horizontal=True)
        st.button("\U0001F3B2 Surprise me", on_click=queue, args=("surprise",))
        st.button("\U0001F195 Recently added", on_click=queue, args=("recent",))
        st.button("Clear chat", on_click=clear_chat)
        st.button("Log out", on_click=logout)
        grp = "18+" if ss.user["age"] >= 18 else "under 18 (mature titles hidden)"
        st.caption(f"Viewing as {grp}  \n"
                   f"Mode: {ss.bot.mode}  \n"
                   f"Posters: {'on' if posters.enabled() else 'off (set TMDB_API_KEY)'}")


def chat_page():
    cols = st.columns(len(CHIPS))
    for col, (emoji, name) in zip(cols, CHIPS):
        col.button(f"{emoji} {name}", key=f"chip_{name}", on_click=queue, args=("text", f"I'm in a {name.lower()} mood"))
    prompt = st.chat_input("Describe what you feel like watching\u2026")
    if prompt:
        ss.pending = ("text", prompt)
    pending = ss.pop("pending", None)
    if pending:
        run_action(*pending)

    uid = ss.user["id"]
    watch_keys = {(w["title"], w["year"]) for w in store.watchlist(uid)}
    fb = store.feedback(uid)
    for mi, m in enumerate(ss.messages):
        with st.chat_message(m["role"]):
            st.write(esc(m["text"]))
            if m.get("mood"):
                st.markdown(f"**Content mood:** {m['mood']}")
            for i, r in enumerate(m.get("results", [])):
                card(r, f"{mi}_{i}", watch_keys, fb)
            if mi == len(ss.messages) - 1 and m.get("has_more"):
                st.button("Show more", key=f"more_{mi}", on_click=queue, args=("text", "more"))


def watchlist_page():
    uid = ss.user["id"]
    st.subheader("\U0001F516 My Watchlist")
    items = store.watchlist(uid)
    if not items:
        st.info("Nothing saved yet. Press \u2795 Watchlist on any title in the chat.")
        return
    urls = posters.get_posters(items)
    watch_keys, fb = {(w["title"], w["year"]) for w in items}, store.feedback(uid)
    for i, r in enumerate(items):
        r["poster"] = urls.get((r["title"], r["year"]), "")
        card(r, f"wl_{i}", watch_keys, fb)


# ---------------------------------------------------------------- main
if ss.user is None:
    auth_screen()
else:
    sidebar()
    if ss.page == "Chat":
        chat_page()
    else:
        watchlist_page()
