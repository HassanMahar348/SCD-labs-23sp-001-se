"""Moodflix - AI chatbot that finds movies / TV shows from how you feel.

Run:  python app.py --data netflix_titles.csv
"""
import argparse
import os
import queue
import sys
import threading
import tkinter as tk
from tkinter import messagebox

import auth
from chatbot import MoodflixBot
from search_engine import Engine

BG, PANEL, CARD, RED, GREY = "#141414", "#1c1c1c", "#2b2b2b", "#E50914", "#808080"
FONT = "Helvetica"
CHIPS = ["Happy", "Scary", "Romantic", "Relaxed", "Sad", "Thrilling"]
TYPES = {"ANY": None, "MOVIE": "Movie", "TV SHOW": "TV Show"}


class MoodflixApp:
    def __init__(self, root, engine):
        self.root, self.engine = root, engine
        self.bot, self.age, self.user = None, None, None
        self.type_choice = tk.StringVar(value="ANY")
        self.q, self.busy = queue.Queue(), False
        root.title("Moodflix")
        root.geometry("1000x800")
        root.configure(bg=BG)
        self.show_auth("login")
        self.root.after(100, self._poll)

    # ------------------------------------------------------------ login / sign-up (FR1)
    def show_auth(self, mode):
        for w in self.root.winfo_children():
            w.destroy()
        self.mode, self.fields = mode, {}
        f = tk.Frame(self.root, bg=BG)
        f.pack(fill="both", expand=True)
        tk.Label(f, text="MOODFLIX", font=(FONT, 34, "bold"), fg=RED, bg=BG).pack(pady=(50, 2))
        tk.Label(f, text="TELL ME YOUR MOOD. I'LL FIND WHAT TO WATCH.", font=(FONT, 9, "bold"),
                 fg=GREY, bg=BG).pack(pady=(0, 25))
        tk.Label(f, text="Sign In" if mode == "login" else "Create your account",
                 font=(FONT, 15, "bold"), fg="white", bg=BG).pack(pady=(0, 10))
        spec = ([("id", "Username or email", False), ("pw", "Password", True)] if mode == "login" else
                [("username", "Username", False), ("email", "Email", False),
                 ("dob", "Date of birth (YYYY-MM-DD)", False), ("pw", "Password (8+ chars, letter + digit)", True),
                 ("confirm", "Confirm password", True)])
        for key, label, secret in spec:
            tk.Label(f, text=label, font=(FONT, 9), fg=GREY, bg=BG, anchor="w", width=34).pack(pady=(6, 0))
            e = tk.Entry(f, font=(FONT, 12), width=34, bg="#222", fg="white", insertbackground="white",
                         relief="flat", show="\u2022" if secret else "")
            e.pack(ipady=6)
            e.bind("<Return>", lambda ev: self.submit_auth())
            self.fields[key] = e
        self.show_pw = tk.BooleanVar(value=False)
        tk.Checkbutton(f, text="Show password", variable=self.show_pw, command=self.toggle_pw, bg=BG, fg=GREY,
                       selectcolor=BG, activebackground=BG, activeforeground="white", font=(FONT, 9)).pack(pady=(6, 0))
        self.auth_error = tk.Label(f, text="", font=(FONT, 9), fg=RED, bg=BG, wraplength=380)
        self.auth_error.pack(pady=(4, 0))
        tk.Button(f, text="SIGN IN" if mode == "login" else "CREATE ACCOUNT", font=(FONT, 11, "bold"), bg=RED,
                  fg="white", relief="flat", cursor="hand2", width=26, height=2,
                  activebackground="#b20710", activeforeground="white", command=self.submit_auth).pack(pady=12)
        other = ("New to Moodflix? Create an account" if mode == "login" else "Already have an account? Sign in")
        link = tk.Label(f, text=other, font=(FONT, 10, "underline"), fg="white", bg=BG, cursor="hand2")
        link.pack()
        link.bind("<Button-1>", lambda ev: self.show_auth("signup" if mode == "login" else "login"))
        next(iter(self.fields.values())).focus_set()

    def toggle_pw(self):
        for key in ("pw", "confirm"):
            if key in self.fields:
                self.fields[key].config(show="" if self.show_pw.get() else "\u2022")

    def submit_auth(self):
        v = {k: e.get() for k, e in self.fields.items()}
        try:
            if self.mode == "login":
                user = auth.login(v["id"], v["pw"])
            else:
                user = auth.signup(v["username"], v["email"], v["dob"], v["pw"], v["confirm"])
        except auth.AuthError as exc:
            self.auth_error.config(text=str(exc))
            return
        except Exception as exc:
            self.auth_error.config(text=f"Could not use the user database: {exc}")
            return
        self.start_session(user)

    def start_session(self, user):
        self.user, self.age = user, user["age"]          # age comes from the date of birth (FR1)
        self.bot = MoodflixBot(self.engine, self.age)
        self.busy = False
        for w in self.root.winfo_children():
            w.destroy()
        self.build_chat()

    def logout(self):
        self.user = self.bot = self.age = None
        self.busy = False
        self.show_auth("login")

    # ------------------------------------------------------------ chat screen (FR2)
    def build_chat(self):
        top = tk.Frame(self.root, bg=BG)
        top.pack(fill="x", padx=30, pady=(15, 5))
        tk.Label(top, text="MOODFLIX", font=(FONT, 24, "bold"), fg=RED, bg=BG).pack(side="left")
        tk.Label(top, text=f"\U0001F464 {self.user['username']}", font=(FONT, 10), fg=GREY,
                 bg=BG).pack(side="left", padx=20, pady=(8, 0))
        tk.Button(top, text="LOG OUT", font=(FONT, 8, "bold"), bg=RED, fg="white", relief="flat",
                  cursor="hand2", command=self.logout).pack(side="right", padx=(6, 0))
        tk.Button(top, text="CLEAR CHAT", font=(FONT, 8, "bold"), bg="#333", fg="white", relief="flat",
                  cursor="hand2", command=self.clear_chat).pack(side="right")

        self.chat = tk.Text(self.root, bg=PANEL, fg="white", font=(FONT, 11), relief="flat", wrap="word",
                            padx=20, pady=15, highlightthickness=0, cursor="arrow")
        sb = tk.Scrollbar(self.root, command=self.chat.yview)
        self.chat.configure(yscrollcommand=sb.set, state="disabled")
        sb.pack(side="right", fill="y", pady=(0, 5), padx=(0, 10))
        self.chat.pack(fill="both", expand=True, padx=(30, 0), pady=(0, 5))
        for tag, cfg in {
            "who_user": dict(foreground=GREY, font=(FONT, 8, "bold"), justify="right", rmargin=10),
            "user": dict(foreground="white", justify="right", lmargin1=250, lmargin2=250, rmargin=10, spacing3=8),
            "who_bot": dict(foreground=RED, font=(FONT, 8, "bold")),
            "bot": dict(foreground="#e5e5e5", rmargin=120, spacing3=6),
            "mood": dict(foreground="#f5c518", font=(FONT, 10, "bold"), spacing3=6),
            "title": dict(foreground="white", font=(FONT, 12, "bold"), lmargin1=15, lmargin2=15, spacing1=6),
            "meta": dict(foreground=GREY, font=(FONT, 9), lmargin1=15, lmargin2=15),
            "desc": dict(foreground="#cccccc", font=(FONT, 10), lmargin1=15, lmargin2=15, rmargin=60),
            "why": dict(foreground="#e87c82", font=(FONT, 9, "italic"), lmargin1=15, lmargin2=15, spacing3=10),
        }.items():
            self.chat.tag_configure(tag, **cfg)

        self.status = tk.Label(self.root, text="", font=(FONT, 9, "italic"), fg=GREY, bg=BG, anchor="w")
        self.status.pack(fill="x", padx=30)

        opts = tk.Frame(self.root, bg=BG)
        opts.pack(fill="x", padx=30, pady=(0, 5))
        self.type_btns = {}
        for name in TYPES:
            b = tk.Button(opts, text=name, font=(FONT, 8, "bold"), fg="white", relief="flat", width=9,
                          cursor="hand2", command=lambda n=name: self.set_type(n))
            b.pack(side="left", padx=(0, 2))
            self.type_btns[name] = b
        self.set_type("ANY")
        for c in CHIPS:
            tk.Button(opts, text=c, font=(FONT, 8), bg=CARD, fg="white", relief="flat", cursor="hand2",
                      command=lambda c=c: self.send(f"I'm in a {c.lower()} mood")).pack(side="right", padx=2)

        bar = tk.Frame(self.root, bg=BG)
        bar.pack(fill="x", padx=30, pady=(0, 8))
        self.entry = tk.Entry(bar, font=(FONT, 12), bg="#222", fg="white", insertbackground="white", relief="flat")
        self.entry.pack(side="left", fill="x", expand=True, ipady=9)
        self.entry.bind("<Return>", lambda e: self.send())
        tk.Button(bar, text="SEND", font=(FONT, 10, "bold"), bg=RED, fg="white", relief="flat", width=10,
                  cursor="hand2", command=self.send).pack(side="left", padx=(8, 0), ipady=4)
        self.footer = tk.Label(self.root, font=(FONT, 8), fg="#555", bg=BG, anchor="w")
        self.footer.pack(fill="x", padx=30, pady=(0, 10))
        self.refresh_footer()
        self.entry.focus_set()
        self.greet()

    def refresh_footer(self):
        grp = "18+" if self.age >= 18 else "Under 18 (mature titles hidden)"
        self.footer.config(text=f"Signed in as {self.user['username']}   |   Viewing as: {grp}   |   Mode: {self.bot.mode}")

    def greet(self):
        self.say_bot("Hi! Tell me what you feel like watching, for example "
                     "\u201ca funny family movie\u201d or \u201csomething dark and gripping after 2018\u201d. "
                     "You can refine afterwards: \u201cshorter\u201d, \u201cless scary\u201d, \u201cmore\u201d.")

    def set_type(self, name):
        self.type_choice.set(name)
        for n, b in self.type_btns.items():
            b.config(bg=RED if n == name else "#333")

    def clear_chat(self):
        self.chat.config(state="normal")
        self.chat.delete("1.0", "end")
        self.chat.config(state="disabled")
        self.bot.reset()
        self.greet()

    # ------------------------------------------------------------ writing to the chat
    def _w(self, text, tag):
        self.chat.config(state="normal")
        self.chat.insert("end", text, tag)
        self.chat.config(state="disabled")
        self.chat.see("end")

    def say_user(self, text):
        self._w("YOU\n", "who_user")
        self._w(text + "\n", "user")

    def say_bot(self, text, mood=""):
        self._w("MOODFLIX\n", "who_bot")
        self._w(text + "\n", "bot")
        if mood:
            self._w(f"Content mood: {mood}\n", "mood")

    def show_cards(self, results):
        for r in results:
            self._w(f"\u25B6  {r['title']}\n", "title")
            self._w(f"{r['type']}  \u2022  {r['year']}  \u2022  {r['rating']}  \u2022  {r['duration']}"
                    f"  \u2022  {r['match']}% match\n", "meta")
            self._w(f"{r['genres']}\n", "meta")
            cast = r["cast"] if r["cast"] and r["cast"] != "undefined" else ""
            if cast:
                self._w("Cast: " + ", ".join(cast.split(", ")[:4]) + "\n", "meta")
            self._w(r["description"] + "\n", "desc")
            self._w(r["reason"] + "\n", "why")

    # ------------------------------------------------------------ sending (runs the bot off the UI thread)
    def send(self, text=None):
        text = (text or self.entry.get()).strip()
        if not text or self.busy:
            return
        self.entry.delete(0, "end")
        self.say_user(text)
        self.busy = True
        self.status.config(text="Moodflix is thinking\u2026")
        choice = TYPES[self.type_choice.get()]
        threading.Thread(target=self._work, args=(text, choice), daemon=True).start()

    def _work(self, text, choice):
        try:
            reply = self.bot.handle(text, choice)
        except Exception as exc:
            reply = dict(text=f"Sorry, something went wrong ({exc}). Please try again.", results=[], mood="")
        self.q.put(reply)

    def _poll(self):
        try:
            reply = self.q.get_nowait()
        except queue.Empty:
            pass
        else:
            if self.user is None:        # logged out while the bot was still thinking
                self.root.after(100, self._poll)
                return
            self.busy = False
            self.status.config(text="")
            self.say_bot(reply["text"], reply["mood"])
            self.show_cards(reply["results"])
            self.refresh_footer()
        self.root.after(100, self._poll)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=None, help="path to netflix_titles.csv")
    args = ap.parse_args()
    candidates = [args.data] if args.data else [os.path.join(here, f) for f in
                  ("netflix_titles.csv", "netflix_titles_filled.csv")]
    path = next((p for p in candidates if p and os.path.exists(p)), None)
    root = tk.Tk()
    root.withdraw()
    if not path:
        messagebox.showerror("Moodflix", "Dataset not found.\nPut netflix_titles.csv next to app.py or run:\n"
                                         "python app.py --data path/to/netflix_titles.csv")
        sys.exit(1)
    try:
        engine = Engine(path)
    except Exception as exc:
        messagebox.showerror("Moodflix", f"Could not load the dataset:\n{exc}")
        sys.exit(1)
    root.deiconify()
    MoodflixApp(root, engine)
    root.mainloop()


if __name__ == "__main__":
    main()
