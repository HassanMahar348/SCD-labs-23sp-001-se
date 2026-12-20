# Moodflix

AI chatbot that finds movies / TV shows from how you feel. Built from the Content Recommendation notebook
(Netflix titles dataset) and the Moodflix requirements document.

## Setup
```bash
pip install -r requirements.txt
# Linux only, if tkinter is missing:  sudo apt install python3-tk
```
Put `netflix_titles.csv` (the file your notebook reads) next to `app.py`, then:
```bash
streamlit run web_app.py                       # WEB version (all features) - opens in your browser
python app.py                                  # desktop (Tkinter) version: login + chat only
# or: python app.py --data path/to/netflix_titles.csv
python chatbot.py netflix_titles.csv           # terminal version, no window
```

## Web version features (web_app.py)
Login / sign-up, AI chat, **poster images**, **watchlist**, **thumbs up/down feedback** (liked titles boost similar ones,
disliked titles never come back), **Surprise me** (random picks, uses your current mood) and **Recently added**
(the dataset has no popularity data, so "trending" = newest additions). Watchlist and feedback are saved per account.

## Posters (optional)
Create a free account at themoviedb.org, copy your API key, then set it before starting:
```bash
$env:TMDB_API_KEY="your_tmdb_key"        # PowerShell;  Linux/Mac: export TMDB_API_KEY=your_tmdb_key
```
Without a key the cards show a placeholder. Found posters are cached in the database.

## AI mode (optional)
Set an API key and Moodflix uses an LLM to understand free-text requests (also Urdu/Hindi):
```bash
export ANTHROPIC_API_KEY=your_key        # Windows PowerShell:  $env:ANTHROPIC_API_KEY="your_key"
export MOODFLIX_MODEL=claude-sonnet-5-5  # optional, change the model
```
Without a key (or if the service fails) it automatically switches to **Basic** mode: keyword matching.
The footer of the window shows the current mode. The LLM never picks titles; it only turns your message
into filters. All titles come from the dataset.

## Files
| File | Job (requirement) |
|---|---|
| `web_app.py` | Streamlit web version with every feature above |
| `store.py` | Per-user watchlist and like/dislike storage |
| `posters.py` | TMDB poster lookup + cache |
| `.streamlit/config.toml` | Dark red theme (keep this folder next to `web_app.py`) |
| `auth.py` | Sign-up / login with hashed passwords (SQLite file `moodflix_users.db`), age from date of birth (FR1) |
| `app.py` | Tkinter window: login/sign-up, chat, result cards, Movie/TV toggle, mood chips (FR1, FR2, FR5, FR11) |
| `chatbot.py` | Understands the message (AI or keyword), keeps context, refine/"more" (FR3, FR7-FR10) |
| `search_engine.py` | Loads data, mood features, TF-IDF search + ranking, age filter, mood label (FR1, FR4, FR6) |
| `knowledge.py` | Mood / genre / rating vocabulary shared by the other files |

## Try these
`a scary movie for tonight` -> `less scary` -> `something shorter` -> `more`
`funny family show with kids` | `romantic comedy after 2018` | `documentary, calm` | `mazahiya film`
