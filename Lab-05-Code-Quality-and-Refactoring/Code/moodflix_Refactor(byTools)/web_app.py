"""Moodflix Streamlit application."""

import os
from typing import Any, Dict, Optional

try:
    import streamlit as st
except ImportError:
    st = None

import auth
import store
from chatbot import MoodflixBot
from search_engine import Engine

GREETING = (
    "Hi! Tell me what you feel like watching, for example "
    "a funny family movie or something dark and gripping. "
    "You can refine afterwards: shorter, less scary, more."
)


def start_session(user_profile: Dict[str, Any]) -> None:
    """Initialize the signed-in user's chat and recommendation state."""
    if st is None:
        raise RuntimeError("Streamlit is required to run the web app.")
    st.session_state["user"] = user_profile
    st.session_state["age"] = user_profile["age"]
    engine = st.session_state.get("engine")
    if engine is not None:
        st.session_state["bot"] = MoodflixBot(engine, user_profile["age"])
    st.session_state["messages"] = [
        {"role": "assistant", "text": GREETING, "results": []}
    ]


def run_action(kind: str, custom_text: Optional[str] = None) -> None:
    """Run one user request and append both sides of the conversation."""
    if st is None:
        raise RuntimeError("Streamlit is required to run the web app.")
    bot_instance = st.session_state.get("bot")
    user = st.session_state.get("user")
    if bot_instance is None or user is None:
        return

    bot_instance.prefs = store.prefs(user["id"])
    labels = {"recent": "New additions", "surprise": "Surprise pick"}
    prompt = labels.get(kind, custom_text or "")
    st.session_state["messages"].append({"role": "user", "text": prompt})
    selected_type = st.session_state.get("type_choice", "ANY")

    try:
        if kind == "recent":
            reply_payload = bot_instance.recent(selected_type)
        elif kind == "surprise":
            reply_payload = bot_instance.surprise(selected_type)
        else:
            reply_payload = bot_instance.handle(custom_text or "", selected_type)
    except Exception as exc:
        reply_payload = {
            "text": f"Sorry, the request failed: {exc}",
            "results": [],
            "mood": "",
            "has_more": False,
        }
    st.session_state["messages"].append(
        {"role": "assistant", **reply_payload}
    )


def toggle_watch(target_card: Dict[str, Any], is_saved: bool) -> None:
    """Add or remove one title from the signed-in user's watchlist."""
    if st is None:
        raise RuntimeError("Streamlit is required to run the web app.")
    user = st.session_state.get("user")
    if user is None:
        return
    if is_saved:
        store.remove_watch(user["id"], target_card["title"], target_card["year"])
    else:
        store.add_watch(user["id"], target_card)


def vote(target_card: Dict[str, Any], current_value: int) -> None:
    """Save a like, dislike, or cleared rating for a title."""
    if st is None:
        raise RuntimeError("Streamlit is required to run the web app.")
    user = st.session_state.get("user")
    if user is None:
        return
    store.set_feedback(
        user_id=user["id"],
        title=target_card["title"],
        year=target_card["year"],
        value=current_value,
    )


def logout() -> None:
    """Clear signed-in state and conversation history."""
    if st is None:
        raise RuntimeError("Streamlit is required to run the web app.")
    for key in ("user", "age", "bot", "messages"):
        st.session_state.pop(key, None)


def _show_auth() -> None:
    st.title("Moodflix")
    st.caption("Discover a movie or series for the mood you're in.")
    mode = st.radio("Account", ("Log in", "Create account"), horizontal=True)
    if mode == "Log in":
        with st.form("login_form"):
            identifier = st.text_input("Username or email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in", type="primary")
        if submitted:
            try:
                start_session(auth.login(identifier, password))
                st.rerun()
            except auth.AuthError as exc:
                st.error(str(exc))
        return

    with st.form("signup_form"):
        username = st.text_input("Username")
        email = st.text_input("Email")
        birth_date = st.text_input("Date of birth (YYYY-MM-DD)")
        password = st.text_input("Password", type="password")
        confirm = st.text_input("Confirm password", type="password")
        submitted = st.form_submit_button("Create account", type="primary")
    if submitted:
        try:
            profile = auth.signup(
                username, email, birth_date, password, confirm
            )
            start_session(profile)
            st.rerun()
        except auth.AuthError as exc:
            st.error(str(exc))


def _show_card(
    card: Dict[str, Any], message_index: int, card_index: int
) -> None:
    title = f"{card['title']} ({card['year']})"
    with st.container(border=True):
        st.subheader(title)
        st.caption(
            f"{card['type']} · {card['rating']} · {card['duration']} · "
            f"{card['genres']} · {card.get('match', 0)}% match"
        )
        st.write(card.get("description", ""))
        if card.get("reason"):
            st.caption(card["reason"])

        user = st.session_state["user"]
        saved_cards = store.watchlist(user["id"])
        is_saved = any(
            saved["title"] == card["title"] and saved["year"] == card["year"]
            for saved in saved_cards
        )
        current_vote = store.feedback(user["id"]).get(
            (card["title"], card["year"]), 0
        )
        key_base = f"{message_index}_{card_index}_{card['year']}"
        save_col, like_col, dislike_col = st.columns(3)
        if save_col.button(
            "Remove saved" if is_saved else "Save",
            key=f"save_{key_base}",
            use_container_width=True,
        ):
            toggle_watch(card, is_saved)
            st.rerun()
        if like_col.button(
            "Liked" if current_vote == 1 else "Like",
            key=f"like_{key_base}",
            use_container_width=True,
        ):
            vote(card, 0 if current_vote == 1 else 1)
            st.rerun()
        if dislike_col.button(
            "Disliked" if current_vote == -1 else "Dislike",
            key=f"dislike_{key_base}",
            use_container_width=True,
        ):
            vote(card, 0 if current_vote == -1 else -1)
            st.rerun()


def _show_watchlist() -> None:
    user = st.session_state["user"]
    st.header("Your watchlist")
    cards = store.watchlist(user["id"])
    if not cards:
        st.info("Your watchlist is empty. Save titles from your recommendations.")
        return
    for index, card in enumerate(cards):
        _show_card(card, 100000, index)


def _show_chat() -> None:
    for index, message in enumerate(st.session_state["messages"]):
        with st.chat_message(message["role"]):
            st.write(message["text"])
            for card_index, card in enumerate(message.get("results", [])):
                _show_card(card, index, card_index)

    prompt = st.chat_input("What would you like to watch?")
    if prompt:
        run_action("chat", prompt)
        st.rerun()


def main() -> None:
    """Start the Streamlit app and load the configured catalog."""
    if st is None:
        raise RuntimeError(
            "Streamlit is not installed. Install it, then run "
            "`streamlit run web_app.py`."
        )

    st.set_page_config(page_title="Moodflix", page_icon="🎬", layout="wide")
    dataset_path = os.environ.get("MOODFLIX_DATASET", "netflix_titles.csv")
    if not os.path.isfile(dataset_path):
        st.error(
            "Catalog CSV not found. Put `netflix_titles.csv` in the project "
            "folder or set MOODFLIX_DATASET to its path."
        )
        st.stop()

    if "engine" not in st.session_state:
        try:
            st.session_state["engine"] = Engine(dataset_path)
        except (OSError, ValueError, UnicodeError) as exc:
            st.error(f"Could not load catalog: {exc}")
            st.stop()

    if st.session_state.get("user") is None:
        _show_auth()
        return

    user = st.session_state["user"]
    st.sidebar.title("Moodflix")
    st.sidebar.write(f"Signed in as **{user['username']}**")
    page = st.sidebar.radio("Page", ("Discover", "Watchlist"))
    st.session_state["type_choice"] = st.sidebar.selectbox(
        "Show me", ("ANY", "Movie", "TV Show")
    )
    if st.sidebar.button("Log out", use_container_width=True):
        logout()
        st.rerun()

    if page == "Watchlist":
        _show_watchlist()
        return

    st.title("What are you in the mood for?")
    left, right = st.columns(2)
    if left.button("Show recent additions", use_container_width=True):
        run_action("recent")
        st.rerun()
    if right.button("Surprise me", use_container_width=True):
        run_action("surprise")
        st.rerun()
    _show_chat()


if __name__ == "__main__":
    main()
