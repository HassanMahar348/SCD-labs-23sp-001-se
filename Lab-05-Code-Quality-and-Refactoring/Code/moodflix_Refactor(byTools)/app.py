"""Moodflix desktop application."""

import argparse
import os
import queue
import threading
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Any, Dict, Optional

import auth
import store
from chatbot import MoodflixBot
from search_engine import Engine

BG, PANEL, CARD, RED, GREY = "#141414", "#1c1c1c", "#2b2b2b", "#E50914", "#808080"
FONT = "Helvetica"


class MoodflixApp:
    """Tkinter interface for authentication, recommendations, and a watchlist."""

    def __init__(self, root: tk.Tk, engine_instance: Engine) -> None:
        self.root = root
        self.engine = engine_instance
        self.bot: Optional[MoodflixBot] = None
        self.user: Optional[Dict[str, Any]] = None
        self.fields: Dict[str, tk.Entry] = {}
        self.current_cards = []
        self.showing_watchlist = False
        self.type_choice = tk.StringVar(value="ANY")
        self.queue_channel: queue.Queue = queue.Queue()
        self.busy = False

        root.title("Moodflix")
        root.geometry("1000x800")
        root.minsize(760, 600)
        root.configure(bg=BG)
        self.show_auth("login")
        root.after(100, self._poll)

    def show_auth(self, mode: str) -> None:
        """Render the login or account-creation form."""
        for widget in self.root.winfo_children():
            widget.destroy()
        self.mode = mode
        self.fields = {}

        frame = tk.Frame(self.root, bg=BG)
        frame.pack(fill="both", expand=True)
        tk.Label(
            frame, text="MOODFLIX", font=(FONT, 34, "bold"), fg=RED, bg=BG
        ).pack(pady=(45, 4))
        tk.Label(
            frame,
            text="Find something that fits your mood.",
            font=(FONT, 13),
            fg="white",
            bg=BG,
        ).pack(pady=(0, 25))

        specs = (
            [
                ("id", "Username or email", False),
                ("pw", "Password", True),
            ]
            if mode == "login"
            else [
                ("username", "Username", False),
                ("email", "Email", False),
                ("birth_date", "Date of birth (YYYY-MM-DD)", False),
                ("pw", "Password", True),
                ("confirm", "Confirm password", True),
            ]
        )
        form = tk.Frame(frame, bg=BG)
        form.pack()
        for key, label, secret in specs:
            tk.Label(
                form, text=label, fg="white", bg=BG, anchor="w"
            ).pack(fill="x", pady=(8, 3))
            entry = tk.Entry(
                form,
                width=38,
                show="*" if secret else "",
                font=(FONT, 12),
                bg=PANEL,
                fg="white",
                insertbackground="white",
                relief="flat",
            )
            entry.pack(ipady=8)
            self.fields[key] = entry

        tk.Button(
            form,
            text="Log in" if mode == "login" else "Create account",
            command=self._authenticate,
            bg=RED,
            fg="white",
            activebackground="#b20710",
            relief="flat",
            padx=24,
            pady=8,
        ).pack(pady=(20, 8))
        tk.Button(
            form,
            text=(
                "Create an account"
                if mode == "login"
                else "I already have an account"
            ),
            command=lambda: self.show_auth(
                "signup" if mode == "login" else "login"
            ),
            bg=BG,
            fg="white",
            activebackground=BG,
            relief="flat",
        ).pack()
        self.fields[specs[0][0]].focus_set()
        self.root.bind("<Return>", self._authenticate_on_enter)

    def _authenticate(self) -> None:
        try:
            if self.mode == "login":
                profile = auth.login(
                    self.fields["id"].get(), self.fields["pw"].get()
                )
            else:
                profile = auth.signup(
                    self.fields["username"].get(),
                    self.fields["email"].get(),
                    self.fields["birth_date"].get(),
                    self.fields["pw"].get(),
                    self.fields["confirm"].get(),
                )
        except auth.AuthError as exc:
            messagebox.showerror("Moodflix", str(exc), parent=self.root)
            return

        self.user = profile
        self.bot = MoodflixBot(self.engine, profile["age"])
        self.bot.prefs = store.prefs(profile["id"])
        self.show_home()

    def _authenticate_on_enter(self, event: Any) -> str:
        if event.keysym == "Return":
            self._authenticate()
            return "break"
        return ""

    def show_home(self) -> None:
        """Render the recommendation workspace."""
        for widget in self.root.winfo_children():
            widget.destroy()
        self.root.unbind("<Return>")

        header = tk.Frame(self.root, bg=PANEL, padx=18, pady=12)
        header.pack(fill="x")
        tk.Label(
            header,
            text="MOODFLIX",
            font=(FONT, 20, "bold"),
            fg=RED,
            bg=PANEL,
        ).pack(side="left")
        tk.Label(
            header,
            text=f"Hi, {self.user['username']}",
            fg="white",
            bg=PANEL,
        ).pack(side="left", padx=20)
        ttk.Combobox(
            header,
            textvariable=self.type_choice,
            values=("ANY", "Movie", "TV Show"),
            state="readonly",
            width=12,
        ).pack(side="right", padx=(8, 0))
        tk.Button(
            header,
            text="Log out",
            command=self.logout,
            bg=CARD,
            fg="white",
            relief="flat",
        ).pack(side="right", padx=4)
        tk.Button(
            header,
            text="Watchlist",
            command=self.show_watchlist,
            bg=CARD,
            fg="white",
            relief="flat",
        ).pack(side="right", padx=4)

        self.content = tk.Frame(self.root, bg=BG, padx=18, pady=12)
        self.content.pack(fill="both", expand=True)
        self.history = tk.Text(
            self.content,
            height=8,
            wrap="word",
            bg=PANEL,
            fg="white",
            insertbackground="white",
            relief="flat",
            font=(FONT, 11),
            state="disabled",
        )
        self.history.pack(fill="x", pady=(0, 10))
        self.results = tk.Frame(self.content, bg=BG)
        self.results.pack(fill="both", expand=True)
        self._append_history(
            "Moodflix",
            "Hi! Tell me what you feel like watching. You can refine "
            "recommendations afterwards by asking for more, shorter, or less scary.",
        )

        controls = tk.Frame(self.root, bg=PANEL, padx=14, pady=12)
        controls.pack(fill="x", side="bottom")
        self.message = tk.Entry(
            controls,
            bg=CARD,
            fg="white",
            insertbackground="white",
            relief="flat",
            font=(FONT, 12),
        )
        self.message.pack(side="left", fill="x", expand=True, ipady=9, padx=(0, 8))
        self.message.bind("<Return>", self._send_on_enter)
        tk.Button(
            controls,
            text="Send",
            command=self.send_message,
            bg=RED,
            fg="white",
            relief="flat",
            padx=18,
            pady=8,
        ).pack(side="left")
        tk.Button(
            controls,
            text="Recent",
            command=lambda: self._dispatch("recent"),
            bg=CARD,
            fg="white",
            relief="flat",
            padx=12,
            pady=8,
        ).pack(side="left", padx=(8, 0))
        tk.Button(
            controls,
            text="Surprise me",
            command=lambda: self._dispatch("surprise"),
            bg=CARD,
            fg="white",
            relief="flat",
            padx=12,
            pady=8,
        ).pack(side="left", padx=(8, 0))
        self.message.focus_set()

    def _send_on_enter(self, event: Any) -> str:
        if event.keysym == "Return":
            self.send_message()
            return "break"
        return ""

    def send_message(self) -> None:
        text = self.message.get().strip()
        if text:
            self.message.delete(0, tk.END)
            self._dispatch("chat", text)

    def _dispatch(self, kind: str, text: str = "") -> None:
        if self.busy or self.bot is None:
            return
        self.showing_watchlist = False
        self.busy = True
        self._append_history("You", text or {
            "recent": "Show recent additions",
            "surprise": "Surprise me",
        }.get(kind, ""))
        selected_type = self.type_choice.get()

            # app.py background executor safe threads parameters assertion logic
    def _work(self, text: str, choice: Optional[str]) -> None:
        """Run execution pipelines on independent backend threads safely."""
        if self.bot is None:
            return
            
        bot_instance = self.bot
        user_id = self.user["id"] if self.user else 0
        bot_instance.prefs = store.prefs(user_id)
        
        try:
            reply = bot_instance.handle(text, choice)
        except Exception as exc:
            reply = {
                "text": f"Sorry, something went wrong ({exc}). Please try again.",
                "results": [],
                "mood": ""
            }
        self.queue_channel.put(reply)


    def _poll(self) -> None:
        try:
            while True:
                kind, payload = self.queue_channel.get_nowait()
                self.busy = False
                if kind == "error":
                    messagebox.showerror("Moodflix", payload, parent=self.root)
                else:
                    self._append_history("Moodflix", payload["text"])
                    self._render_cards(payload.get("results", []))
        except queue.Empty:
            pass
        self.root.after(100, self._poll)

    def _append_history(self, speaker: str, text: str) -> None:
        self.history.configure(state="normal")
        self.history.insert(tk.END, f"{speaker}: {text}\n\n")
        self.history.see(tk.END)
        self.history.configure(state="disabled")

    def _render_cards(self, cards: list) -> None:
        self.current_cards = list(cards)
        for widget in self.results.winfo_children():
            widget.destroy()
        for card in cards:
            item = tk.Frame(self.results, bg=CARD, padx=12, pady=10)
            item.pack(fill="x", pady=5)
            title = f"{card['title']} ({card['year']}) — {card['type']}"
            tk.Label(
                item, text=title, bg=CARD, fg="white", font=(FONT, 12, "bold"),
                anchor="w"
            ).pack(fill="x")
            details = (
                f"{card['rating']}  |  {card['duration']}  |  "
                f"{card['genres']}  |  Match: {card.get('match', 0)}%"
            )
            tk.Label(
                item, text=details, bg=CARD, fg=GREY, anchor="w", wraplength=900
            ).pack(fill="x", pady=(4, 0))
            tk.Label(
                item, text=card.get("description", ""), bg=CARD, fg="white",
                anchor="w", justify="left", wraplength=900
            ).pack(fill="x", pady=(5, 0))
            tk.Label(
                item, text=card.get("reason", ""), bg=CARD, fg="#c7a8a8",
                anchor="w"
            ).pack(fill="x", pady=(4, 0))

            actions = tk.Frame(item, bg=CARD)
            actions.pack(anchor="w", pady=(7, 0))
            saved = any(
                entry["title"] == card["title"] and entry["year"] == card["year"]
                for entry in store.watchlist(self.user["id"])
            )
            tk.Button(
                actions,
                text="Remove from watchlist" if saved else "Add to watchlist",
                command=lambda selected=card, current=saved: self._toggle_watch(
                    selected, current
                ),
                bg=PANEL,
                fg="white",
                relief="flat",
            ).pack(side="left", padx=(0, 6))
            for value, label in ((1, "Like"), (-1, "Dislike"), (0, "Clear vote")):
                tk.Button(
                    actions,
                    text=label,
                    command=lambda selected=card, vote=value: self._vote(
                        selected, vote
                    ),
                    bg=PANEL,
                    fg="white",
                    relief="flat",
                ).pack(side="left", padx=3)

    def _toggle_watch(self, card: Dict[str, Any], saved: bool) -> None:
        if self.user is None:
            return
        if saved:
            store.remove_watch(self.user["id"], card["title"], card["year"])
        else:
            store.add_watch(self.user["id"], card)
        if self.showing_watchlist:
            self._render_cards(store.watchlist(self.user["id"]))
        else:
            self._render_cards(self.current_cards)

    def _vote(self, card: Dict[str, Any], value: int) -> None:
        if self.user is None:
            return
        store.set_feedback(
            self.user["id"], card["title"], card["year"], value
        )
        if self.bot is not None:
            self.bot.prefs = store.prefs(self.user["id"])

    def show_watchlist(self) -> None:
        if self.user is None:
            return
        self.showing_watchlist = True
        self._append_history("Moodflix", "Your saved watchlist:")
        self._render_cards(store.watchlist(self.user["id"]))

    def logout(self) -> None:
        self.user, self.bot = None, None
        self.show_auth("login")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Moodflix desktop app.")
    parser.add_argument(
        "dataset",
        nargs="?",
        default=os.environ.get("MOODFLIX_DATASET", "netflix_titles.csv"),
        help="Path to the catalog CSV (or set MOODFLIX_DATASET).",
    )
    args = parser.parse_args()
    root = tk.Tk()
    if not os.path.isfile(args.dataset):
        root.withdraw()
        messagebox.showerror(
            "Moodflix",
            "Catalog CSV not found. Pass its path as an argument or set "
            "MOODFLIX_DATASET.",
            parent=root,
        )
        root.destroy()
        return
    try:
        engine = Engine(args.dataset)
    except (OSError, ValueError, UnicodeError) as exc:
        root.withdraw()
        messagebox.showerror("Moodflix", f"Could not load catalog: {exc}", parent=root)
        root.destroy()
        return
    MoodflixApp(root, engine)
    root.mainloop()


if __name__ == "__main__":
    main()
