# Changelog

All notable changes to **PyAutoKit** are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) · Versioning: [SemVer](https://semver.org/)

---

## [2.0.0] — 2026-04-02

### Added
- **FastAPI REST API** — all four modules now callable over HTTP (`/api/email/sort`, `/api/pdf/extract`, `/api/social/*`, `/api/notion/sync`)
- **APScheduler job runner** — run any module on interval or cron schedule via a YAML config (`pak scheduler start`)
- **Typer + Rich CLI** (`pak`) — replaces argparse with coloured panels, tables, and interactive prompts
- **`/api/social/queue`** — list all pending posts in the in-memory queue
- **`/api/social/approve`**, **`/api/social/reject`**, **`/api/social/publish`** — full HTTP post lifecycle
- **Docker + docker-compose** — multi-stage production Dockerfile, API + scheduler services
- **`Makefile`** — `make test`, `make serve`, `make docker-up`, `make lint`, etc.
- **`tests/test_api.py`** — 20+ API integration tests; zero real network calls
- **`tests/test_scheduler.py`** — scheduler config loading and trigger-building tests
- **`config/jobs.yaml.example`** — ready-to-use scheduler job config template
- **GitHub Actions CI** — lint, test, Docker build, dependency review, PyPI release workflows
- **`SECURITY.md`**, **`CONTRIBUTING.md`**, **`ROADMAP.md`**, **`NOTICE`**
- **`scripts/check_env.py`** — pre-flight environment checker
- **`docs/`** — API reference, architecture overview, quickstart, deployment guide
- **`pre-commit` hooks** — ruff, trailing-whitespace, detect-private-key, detect-secrets

### Changed
- Renamed project from `automation-toolkit` → **`PyAutoKit`** (package: `pyautokit`, CLI: `pak`)
- `pyproject.toml` upgraded: FastAPI, APScheduler, Typer, Rich added to dependencies
- `cli.py` rewritten with Typer — subcommands now `pak email-sort`, `pak pdf-extract`, etc.

### Fixed
- Removed stale `__pycache__` directories from version control

---

## [1.0.0] — 2026-03-29

### Added
- Initial release as `automation-toolkit`
- `EmailSorter` — IMAP inbox auto-sorting by keyword rules
- `PDFExtractor` — text and table extraction with pdfplumber
- `SocialPoster` — draft → review → approve → publish workflow with moderation
- `NotionSheetsSync` — detect changes in Notion, push to Google Sheets
- `argparse`-based CLI (`atk`)
- Custom exception hierarchy (`AutomationError`, `RemoteConnectionError`, etc.)
- Structured logging utilities
