# PyAutoKit — Architecture

> **Author:** Hassan Saleem — [github.com/hassansaleem-aptly](https://github.com/hassansaleem-aptly)

---

## System Layers

```
┌───────────────────────────────────────────────────────┐
│                      Callers                          │
│   CLI (pak)  │  REST API clients  │  Scheduler jobs   │
└──────────────┬──────────────────┬────────────────────-┘
               │                  │
               ▼                  ▼
┌─────────────────────────────────────────────────────────┐
│                  Interface Layer                        │
│  cli.py (Typer + Rich)  │  api/ (FastAPI + Uvicorn)    │
│                         │  app.py  routers/  schemas   │
└───────────────────────────────────────────┬────────────┘
                                            │
                                            ▼
┌─────────────────────────────────────────────────────────┐
│                  Core Modules                          │
│  email/sorter.py    pdf/extractor.py                   │
│  social/poster.py   notion/sync.py                     │
└───────────────────────────────────────────┬────────────┘
                                            │
                                            ▼
┌─────────────────────────────────────────────────────────┐
│                  Scheduler Layer                        │
│  scheduler/runner.py  (APScheduler — cron / interval)  │
│  config/jobs.yaml     (job definitions)                 │
└─────────────────────────────────────────────────────────┘
```

---

## Module Responsibilities

### `email/sorter.py` — EmailSorter
- Opens an IMAP SSL connection
- Fetches emails from a source folder
- Applies keyword rules to subject + body
- Moves matching emails to destination folders
- Context manager (`with EmailSorter(...) as s:`) ensures disconnect

### `pdf/extractor.py` — PDFExtractor
- Wraps `pdfplumber` with a clean interface
- Extracts full text with page separators
- Extracts tables as typed `TableResult` dataclasses
- Writes text to `.txt`, tables to individual `.csv` files

### `social/poster.py` — SocialPoster
- In-memory post queue with UUID-identified posts
- Moderation pipeline: hard-block keywords → soft-flag for review → approve/reject
- Post lifecycle: `DRAFT → NEEDS_REVIEW → APPROVED → PUBLISHED`
- `_publish_one()` is a clearly marked stub — swap in `tweepy`, LinkedIn API, etc.

### `notion/sync.py` — NotionSheetsSync
- Fetches all pages from a Notion database
- Flattens all Notion property types (title, rich_text, select, date, number…) to plain dicts
- Diffs against a local JSON cache — only pushes to Sheets when something changed
- Real API calls are clearly marked stubs — easy to activate

### `scheduler/runner.py` — JobRunner
- Reads `config/jobs.yaml`
- Builds APScheduler `IntervalTrigger` or `CronTrigger` per job
- Runs jobs in a blocking loop with graceful SIGINT/SIGTERM handling

### `api/` — FastAPI Server
- One router per module (`email.py`, `pdf.py`, `social.py`, `notion.py`, `health.py`)
- Every router has Pydantic request/response schemas
- `X-Request-ID` and `X-Process-Time-Ms` headers on every response
- Global exception handler maps all errors to `{"detail": "...", "type": "..."}`

---

## Adding a New Module

1. Create `src/pyautokit/your_module/` with `__init__.py` and logic
2. Add a Typer sub-command to `src/pyautokit/cli.py`
3. Create `src/pyautokit/api/routers/your_module.py` with router + schemas
4. Register in `src/pyautokit/api/app.py`
5. Add a scheduler action to `src/pyautokit/scheduler/runner.py`
6. Write tests in `tests/test_your_module.py`
