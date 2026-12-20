"""Moodflix - AI chatbot that finds movies / TV shows from how you feel.

Run:  python app.py --data netflix_titles.csv
"""
from __future__ import annotations

import argparse
import os
import queue
import sqlite3
import sys
import threading
import tkinter as tk
from dataclasses import dataclass
from functools import partial
from tkinter import messagebox
from typing import Any, Callable, Dict, Optional

import auth
from chatbot import MoodflixBot, error_reply
from search_engine import Engine

BG, PANEL, CARD = "#141414", "#1c1c1c", "#2b2b2b"
RED, GREY = "#E50914", "#808080"
FONT = "Helvetica"
CHIPS = ["Happy", "Scary", "Romantic", "Relaxed", "Sad", "Thrilling"]
TYPES = {"ANY": None, "MOVIE": "Movie", "TV SHOW": "TV Show"}
POLL_MS = 100
WINDOW_SIZE = "1000x800"
DEFAULT_DATASETS = ("netflix_titles.csv", "netflix_titles_filled.csv")

# Text-widget styles for the chat log: tag -> tag_configure options.
TAG_STYLES: Dict[str, Dict[str, Any]] = {
    "who_user": {"foreground": GREY, "font": (FONT, 8, "bold"),
                 "justify": "right", "rmargin": 10},
    "user": {"foreground": "white", "justify": "right", "lmargin1": 250,
             "lmargin2": 250, "rmargin": 10, "spacing3": 8},
    "who_bot": {"foreground": RED, "font": (FONT, 8, "bold")},
    "bot": {"foreground": "#e5e5e5", "rmargin": 120, "spacing3": 6},
    "mood": {"foreground": "#f5c518", "font": (FONT, 10, "bold"),
             "spacing3": 6},
    "title": {"foreground": "white", "font": (FONT, 12, "bold"),
              "lmargin1": 15, "lmargin2": 15, "spacing1": 6},
    "meta": {"foreground": GREY, "font": (FONT, 9), "lmargin1": 15,
             "lmargin2": 15},
    "desc": {"foreground": "#cccccc", "font": (FONT, 10), "lmargin1": 15,
             "lmargin2": 15, "rmargin": 60},
    "why": {"foreground": "#e87c82", "font": (FONT, 9, "italic"),
            "lmargin1": 15, "lmargin2": 15, "spacing3": 10},
}

LOGIN_FIELDS = [("id", "Username or email", False), ("pw", "Password", True)]
SIGNUP_FIELDS = [
    ("username", "Username", False), ("email", "Email", False),
    ("dob", "Date of birth (YYYY-MM-DD)", False),
    ("pw", "Password (8+ chars, letter + digit)", True),
    ("confirm", "Confirm password", True),
]
GREETING = (
    "Hi! Tell me what you feel like watching, for example "
    "\u201ca funny family movie\u201d or "
    "\u201csomething dark and gripping after 2018\u201d. "
    "You can refine afterwards: \u201cshorter\u201d, \u201cless scary\u201d, "
    "\u201cmore\u201d."
)


def clear_window(root: tk.Misc) -> None:
    """Destroy every widget that is currently shown in the window."""
    for widget in root.winfo_children():
        widget.destroy()


@dataclass
class Session:
    """The signed-in viewer and their chatbot."""

    user: Dict[str, Any]
    bot: MoodflixBot

    @property
    def age(self) -> int:
        """The viewer's age, taken from the date of birth (FR1)."""
        return self.user["age"]


# ---------------------------------------------------------------------
# Login / sign-up (FR1)
# ---------------------------------------------------------------------
class AuthScreen:
    """The sign-in or create-account form."""

    def __init__(self, root: tk.Misc, mode: str,
                 on_success: Callable[[Dict[str, Any]], None]):
        self.root, self.mode, self.on_success = root, mode, on_success
        clear_window(root)
        frame = tk.Frame(root, bg=BG)
        frame.pack(fill="both", expand=True)
        self._add_header(frame)
        self.fields = self._add_fields(frame)
        self.show_pw = tk.BooleanVar(value=False)
        tk.Checkbutton(
            frame, text="Show password", variable=self.show_pw,
            command=self.toggle_pw, bg=BG, fg=GREY, selectcolor=BG,
            activebackground=BG, activeforeground="white", font=(FONT, 9),
        ).pack(pady=(6, 0))
        self.error = tk.Label(frame, text="", font=(FONT, 9), fg=RED, bg=BG,
                              wraplength=380)
        self.error.pack(pady=(4, 0))
        self._add_buttons(frame)
        next(iter(self.fields.values())).focus_set()

    def _add_header(self, frame: tk.Frame) -> None:
        """Logo, tagline and the form title."""
        login = self.mode == "login"
        tk.Label(frame, text="MOODFLIX", font=(FONT, 34, "bold"), fg=RED,
                 bg=BG).pack(pady=(50, 2))
        tk.Label(frame, text="TELL ME YOUR MOOD. I'LL FIND WHAT TO WATCH.",
                 font=(FONT, 9, "bold"), fg=GREY, bg=BG).pack(pady=(0, 25))
        tk.Label(frame, text="Sign In" if login else "Create your account",
                 font=(FONT, 15, "bold"), fg="white",
                 bg=BG).pack(pady=(0, 10))

    def _add_fields(self, frame: tk.Frame) -> Dict[str, tk.Entry]:
        """One label + entry per field; Enter submits the form."""
        spec = LOGIN_FIELDS if self.mode == "login" else SIGNUP_FIELDS
        fields = {}
        for key, label, secret in spec:
            tk.Label(frame, text=label, font=(FONT, 9), fg=GREY, bg=BG,
                     anchor="w", width=34).pack(pady=(6, 0))
            entry = tk.Entry(
                frame, font=(FONT, 12), width=34, bg="#222", fg="white",
                insertbackground="white", relief="flat",
                show="\u2022" if secret else "",
            )
            entry.pack(ipady=6)
            entry.bind("<Return>", lambda event: self.submit())
            fields[key] = entry
        return fields

    def _add_buttons(self, frame: tk.Frame) -> None:
        """The submit button and the link to the other form."""
        login = self.mode == "login"
        tk.Button(
            frame, text="SIGN IN" if login else "CREATE ACCOUNT",
            font=(FONT, 11, "bold"), bg=RED, fg="white", relief="flat",
            cursor="hand2", width=26, height=2, activebackground="#b20710",
            activeforeground="white", command=self.submit,
        ).pack(pady=12)
        other = ("New to Moodflix? Create an account" if login
                 else "Already have an account? Sign in")
        link = tk.Label(frame, text=other, font=(FONT, 10, "underline"),
                        fg="white", bg=BG, cursor="hand2")
        link.pack()
        other_mode = "signup" if login else "login"
        link.bind(
            "<Button-1>",
            lambda event: AuthScreen(self.root, other_mode, self.on_success),
        )

    def toggle_pw(self) -> None:
        """Show or hide the password boxes."""
        for key in ("pw", "confirm"):
            if key in self.fields:
                self.fields[key].config(
                    show="" if self.show_pw.get() else "\u2022"
                )

    def submit(self) -> None:
        """Log in or sign up; show the problem on screen if it fails."""
        values = {key: entry.get() for key, entry in self.fields.items()}
        try:
            if self.mode == "login":
                user = auth.login(values["id"], values["pw"])
            else:
                user = auth.signup(values["username"], values["email"],
                                   values["dob"], values["pw"],
                                   values["confirm"])
        except auth.AuthError as exc:
            self.error.config(text=str(exc))
            return
        except (sqlite3.Error, OSError) as exc:
            self.error.config(text=f"Could not use the user database: {exc}")
            return
        self.on_success(user)


# ---------------------------------------------------------------------
# Chat screen (FR2)
# ---------------------------------------------------------------------
class ChatLog:
    """The scrolling chat text and the methods that write into it."""

    def __init__(self, parent: tk.Misc):
        self.text = tk.Text(parent, bg=PANEL, fg="white", font=(FONT, 11),
                            relief="flat", wrap="word", padx=20, pady=15,
                            highlightthickness=0, cursor="arrow")
        scrollbar = tk.Scrollbar(parent, command=self.text.yview)
        self.text.configure(yscrollcommand=scrollbar.set, state="disabled")
        scrollbar.pack(side="right", fill="y", pady=(0, 5), padx=(0, 10))
        self.text.pack(fill="both", expand=True, padx=(30, 0), pady=(0, 5))
        for tag, options in TAG_STYLES.items():
            self.text.tag_configure(tag, **options)

    def write(self, text: str, tag: str) -> None:
        """Append text with one style and scroll to the end."""
        self.text.config(state="normal")
        self.text.insert("end", text, tag)
        self.text.config(state="disabled")
        self.text.see("end")

    def clear(self) -> None:
        """Remove everything from the log."""
        self.text.config(state="normal")
        self.text.delete("1.0", "end")
        self.text.config(state="disabled")

    def say_user(self, text: str) -> None:
        """Show the viewer's message."""
        self.write("YOU\n", "who_user")
        self.write(text + "\n", "user")

    def say_bot(self, text: str, mood: str = "") -> None:
        """Show a Moodflix message and, if given, the content mood."""
        self.write("MOODFLIX\n", "who_bot")
        self.write(text + "\n", "bot")
        if mood:
            self.write(f"Content mood: {mood}\n", "mood")

    def show_cards(self, results: list) -> None:
        """Show the result cards."""
        for card in results:
            self.write(f"\u25B6  {card['title']}\n", "title")
            self.write(
                f"{card['type']}  \u2022  {card['year']}  \u2022  "
                f"{card['rating']}  \u2022  {card['duration']}"
                f"  \u2022  {card['match']}% match\n", "meta")
            self.write(f"{card['genres']}\n", "meta")
            cast = card["cast"]
            if cast and cast != "undefined":
                self.write("Cast: " + ", ".join(cast.split(", ")[:4]) + "\n",
                           "meta")
            self.write(card["description"] + "\n", "desc")
            self.write(card["reason"] + "\n", "why")


class InputBar:
    """Type buttons, mood chips, the message box and the SEND button."""

    def __init__(self, parent: tk.Misc, on_send: Callable[..., None]):
        self.choice = tk.StringVar(value="ANY")
        options = tk.Frame(parent, bg=BG)
        options.pack(fill="x", padx=30, pady=(0, 5))
        self.type_buttons = {}
        for name in TYPES:
            button = tk.Button(
                options, text=name, font=(FONT, 8, "bold"), fg="white",
                relief="flat", width=9, cursor="hand2",
                command=partial(self.set_type, name),
            )
            button.pack(side="left", padx=(0, 2))
            self.type_buttons[name] = button
        self.set_type("ANY")
        for chip in CHIPS:
            tk.Button(
                options, text=chip, font=(FONT, 8), bg=CARD, fg="white",
                relief="flat", cursor="hand2",
                command=partial(on_send, f"I'm in a {chip.lower()} mood"),
            ).pack(side="right", padx=2)

        row = tk.Frame(parent, bg=BG)
        row.pack(fill="x", padx=30, pady=(0, 8))
        self.entry = tk.Entry(row, font=(FONT, 12), bg="#222", fg="white",
                              insertbackground="white", relief="flat")
        self.entry.pack(side="left", fill="x", expand=True, ipady=9)
        self.entry.bind("<Return>", lambda event: on_send())
        tk.Button(row, text="SEND", font=(FONT, 10, "bold"), bg=RED,
                  fg="white", relief="flat", width=10, cursor="hand2",
                  command=on_send).pack(side="left", padx=(8, 0), ipady=4)

    def set_type(self, name: str) -> None:
        """Select Any / Movie / TV Show and highlight its button."""
        self.choice.set(name)
        for other, button in self.type_buttons.items():
            button.config(bg=RED if other == name else "#333")

    def selected_type(self) -> Optional[str]:
        """The chosen type as the bot expects it (None means any)."""
        return TYPES[self.choice.get()]


class BotWorker:
    """Runs the bot off the UI thread and hands replies back to it."""

    def __init__(self, root: tk.Misc, bot: MoodflixBot,
                 on_reply: Callable[[Dict[str, Any]], None]):
        self.root, self.bot, self.on_reply = root, bot, on_reply
        self.replies: queue.Queue = queue.Queue()
        self.busy = False
        self._after_id = root.after(POLL_MS, self._poll)

    def submit(self, text: str, choice: Optional[str]) -> None:
        """Start answering a message in a background thread."""
        self.busy = True
        threading.Thread(target=self._work, args=(text, choice),
                         daemon=True).start()

    def _work(self, text: str, choice: Optional[str]) -> None:
        """Thread body: ask the bot and queue its reply."""
        try:
            reply = self.bot.handle(text, choice)
        # A background thread must never die silently, so show any error.
        except Exception as exc:  # pylint: disable=broad-exception-caught
            reply = error_reply(exc)
        self.replies.put(reply)

    def _poll(self) -> None:
        """UI-thread timer: pass a finished reply on to the screen."""
        try:
            reply = self.replies.get_nowait()
        except queue.Empty:
            pass
        else:
            self.busy = False
            self.on_reply(reply)
        self._after_id = self.root.after(POLL_MS, self._poll)

    def stop(self) -> None:
        """Stop polling (the viewer logged out)."""
        self.root.after_cancel(self._after_id)


class ChatScreen:
    """The chat window: top bar, log, input bar and footer."""

    def __init__(self, root: tk.Misc, session: Session,
                 on_logout: Callable[[], None]):
        self.root, self.session = root, session
        clear_window(root)
        self._add_top_bar(on_logout)
        self.log = ChatLog(root)
        self.status = tk.Label(root, text="", font=(FONT, 9, "italic"),
                               fg=GREY, bg=BG, anchor="w")
        self.status.pack(fill="x", padx=30)
        self.input_bar = InputBar(root, self.send)
        self.footer = tk.Label(root, font=(FONT, 8), fg="#555", bg=BG,
                               anchor="w")
        self.footer.pack(fill="x", padx=30, pady=(0, 10))
        self.worker = BotWorker(root, session.bot, self._show_reply)
        self.refresh_footer()
        self.input_bar.entry.focus_set()
        self.greet()

    def _add_top_bar(self, on_logout: Callable[[], None]) -> None:
        """Logo, user name, CLEAR CHAT and LOG OUT."""
        top = tk.Frame(self.root, bg=BG)
        top.pack(fill="x", padx=30, pady=(15, 5))
        tk.Label(top, text="MOODFLIX", font=(FONT, 24, "bold"), fg=RED,
                 bg=BG).pack(side="left")
        tk.Label(top, text=f"\U0001F464 {self.session.user['username']}",
                 font=(FONT, 10), fg=GREY,
                 bg=BG).pack(side="left", padx=20, pady=(8, 0))
        tk.Button(top, text="LOG OUT", font=(FONT, 8, "bold"), bg=RED,
                  fg="white", relief="flat", cursor="hand2",
                  command=on_logout).pack(side="right", padx=(6, 0))
        tk.Button(top, text="CLEAR CHAT", font=(FONT, 8, "bold"),
                  bg="#333", fg="white", relief="flat", cursor="hand2",
                  command=self.clear_chat).pack(side="right")

    def refresh_footer(self) -> None:
        """Show who is signed in, the age group and the bot mode."""
        group = ("18+" if self.session.age >= 18
                 else "Under 18 (mature titles hidden)")
        self.footer.config(
            text=f"Signed in as {self.session.user['username']}   |   "
                 f"Viewing as: {group}   |   Mode: {self.session.bot.mode}"
        )

    def greet(self) -> None:
        """Show the welcome message."""
        self.log.say_bot(GREETING)

    def clear_chat(self) -> None:
        """Empty the log and forget the current search."""
        self.log.clear()
        self.session.bot.reset()
        self.greet()

    def send(self, text: Optional[str] = None) -> None:
        """Send the typed (or given) message to the bot."""
        text = (text or self.input_bar.entry.get()).strip()
        if not text or self.worker.busy:
            return
        self.input_bar.entry.delete(0, "end")
        self.log.say_user(text)
        self.status.config(text="Moodflix is thinking\u2026")
        self.worker.submit(text, self.input_bar.selected_type())

    def _show_reply(self, reply: Dict[str, Any]) -> None:
        """Show the bot's answer."""
        self.status.config(text="")
        self.log.say_bot(reply["text"], reply["mood"])
        self.log.show_cards(reply["results"])
        self.refresh_footer()

    def close(self) -> None:
        """Stop the background polling before the screen goes away."""
        self.worker.stop()


class MoodflixApp:
    """Switches between the sign-in form and the chat window."""

    def __init__(self, root: tk.Tk, engine: Engine):
        self.root, self.engine = root, engine
        self.session: Optional[Session] = None
        self.chat_screen: Optional[ChatScreen] = None
        root.title("Moodflix")
        root.geometry(WINDOW_SIZE)
        root.configure(bg=BG)
        self.show_auth()

    def show_auth(self) -> None:
        """Show the sign-in form."""
        AuthScreen(self.root, "login", self.start_session)

    def start_session(self, user: Dict[str, Any]) -> None:
        """Open the chat for a signed-in viewer."""
        bot = MoodflixBot(self.engine, user["age"])
        self.session = Session(user, bot)
        self.chat_screen = ChatScreen(self.root, self.session, self.logout)

    def logout(self) -> None:
        """Close the chat and go back to the sign-in form."""
        if self.chat_screen is not None:
            self.chat_screen.close()
        self.session = self.chat_screen = None
        self.show_auth()


def find_dataset(given: Optional[str]) -> Optional[str]:
    """Return the dataset path to use, or None when none exists."""
    here = os.path.dirname(os.path.abspath(__file__))
    candidates = ([given] if given else
                  [os.path.join(here, name) for name in DEFAULT_DATASETS])
    return next((p for p in candidates if p and os.path.exists(p)), None)


def main() -> None:
    """Load the dataset and start the Moodflix window."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default=None,
                        help="path to netflix_titles.csv")
    path = find_dataset(parser.parse_args().data)
    root = tk.Tk()
    root.withdraw()
    if not path:
        messagebox.showerror(
            "Moodflix",
            "Dataset not found.\nPut netflix_titles.csv next to app.py or "
            "run:\npython app.py --data path/to/netflix_titles.csv")
        sys.exit(1)
    try:
        engine = Engine(path)
    except (OSError, ValueError) as exc:
        messagebox.showerror("Moodflix",
                             f"Could not load the dataset:\n{exc}")
        sys.exit(1)
    root.deiconify()
    MoodflixApp(root, engine)
    root.mainloop()


if __name__ == "__main__":
    main()
