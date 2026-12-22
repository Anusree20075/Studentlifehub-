# Student Life Hub

A Flask + SQLite app with a Finance Manager and a Study Planner. Needs Python 3.9 or newer.

## Run it
**Windows:** double-click `run.bat`.
**macOS / Linux:** `sh run.sh`

Or by hand:

    pip install -r requirements.txt
    python app.py

Then open http://127.0.0.1:5000. The first install needs internet (to download Flask). After that it runs offline.

## Run the tests
    pip install pytest
    python -m pytest

## Where things are
| Path | Contents |
|---|---|
| `app.py`, `config.py` | App setup, page routes, notifications, error handling |
| `routes/` | Profile, finance and study APIs |
| `database/` | Schema and connection handling |
| `templates/`, `static/` | Pages, styles, scripts, original SVG artwork, bundled Chart.js and Lucide |
| `instance/` | Created on first run: your database and session key. Back up this folder to keep your data |

## How it behaves
- No email or password. Anyone using this computer can reopen a saved profile, so use it on a trusted machine. It only listens on 127.0.0.1 and is not ready to be put on the internet.
- The focus timer is timed by the server and survives refreshes and restarts. A running timer keeps counting while the app is closed, up to 12 hours. A session past midnight counts on the day it started.
- A streak counts consecutive days with a saved session. It stays alive until a whole day is missed.
- A budget warns at 80% and counts as exceeded above 100%.
- Reminders appear only while the app is open in a browser.
