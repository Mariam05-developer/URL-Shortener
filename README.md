# URL Shortener

A web app that turns long URLs into short links, redirects visitors to the
original address and counts how often each link is used.

**Stack:** Python, FastAPI, SQLite, HTML/CSS/JavaScript

## Run it

Requires Python 3.10 or newer. Run these from the project folder (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn app.main:app --reload
```

On macOS or Linux, use `.venv/bin/python` instead. Then open
<http://127.0.0.1:8000>. FastAPI's API docs are at `/docs`.

## API

| Method | Path                | Description                               |
| ------ | ------------------- | ----------------------------------------- |
| POST   | `/api/links`        | Create a short link from `{"url": "..."}` |
| GET    | `/api/links`        | List all links, newest first              |
| GET    | `/api/links/{code}` | Details and click count for one link      |
| GET    | `/{code}`           | Redirect to the original URL              |

## Tests

```powershell
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
```

## Project layout

```
app/main.py       API routes
app/database.py   SQLite queries
static/           Web page
tests/            Tests
```

## Design choices

- Redirects use **302** instead of 301, because browsers cache a 301 and later
  clicks would not be counted.
- Clicks are increased inside the SQL `UPDATE`, so simultaneous visits don't
  overwrite each other.
- SQL queries use `?` placeholders to prevent SQL injection.

## Possible improvements

- User accounts and rate limiting
- Custom short codes
- Pagination for the list of links
