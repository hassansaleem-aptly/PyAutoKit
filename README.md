<div align="center">

# 🤖 PyAutoKit

**Production-grade Python automation toolkit — email, PDF, social media, Notion sync, REST API, and job scheduling in one clean package.**

[![Python](https://img.shields.io/badge/python-3.11%20|%203.12-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-orange)](https://github.com/astral-sh/ruff)
[![Tests](https://img.shields.io/badge/tests-passing-brightgreen)](#running-tests)
[![GitHub stars](https://img.shields.io/github/stars/hassansaleem-aptly/PyAutoKit?style=social)](https://github.com/hassansaleem-aptly/PyAutoKit)

*Built by [Hassan Saleem](https://github.com/hassansaleem-aptly)*

</div>

---

## What is PyAutoKit?

PyAutoKit is a modular, production-ready automation library and REST API.  
Each module solves a real-world repetitive task — callable from Python, the CLI, or over HTTP.

```
Your script   →  from pyautokit.email import EmailSorter
Your CI/CD    →  pak pdf-extract report.pdf --format both
Your frontend →  POST /api/email/sort
Scheduled     →  pak scheduler start --jobs jobs.yaml
```

---

## Modules

| Module | What it does | CLI command |
|---|---|---|
| 📧 **Email** | Auto-sort IMAP inbox by keyword rules | `pak email-sort` |
| 📄 **PDF** | Extract text + tables from any PDF | `pak pdf-extract` |
| 📱 **Social** | Draft, moderate, and publish posts | `pak social-post` |
| 🗃️ **Notion** | Sync a Notion database → Google Sheets | `pak notion-sync` |
| ⏰ **Scheduler** | Run any module on a cron/interval schedule | `pak scheduler` |
| 🌐 **API** | FastAPI REST server for all modules | `pak serve` |

---

## Real-World Use Cases

- **Marketing teams** — auto-post approved content to Twitter/LinkedIn on a schedule
- **Finance teams** — sort invoice emails into folders, extract tables from PDF reports to CSV
- **Product teams** — keep a Notion task board in sync with a Google Sheet for stakeholders
- **DevOps / Indie hackers** — run all of the above as background jobs or expose them via REST API

---

## Installation

```bash
# Clone
git clone https://github.com/hassansaleem-aptly/PyAutoKit.git
cd PyAutoKit

# Install (requires Python 3.11+)
pip install -e ".[dev]"

# Copy and configure environment
cp config/.env.example .env
```

---

## Quick Start

### Python API

```python
# Sort your inbox
from pyautokit.email.sorter import EmailConfig, SortRule, EmailSorter

config = EmailConfig(email="you@gmail.com", password="app-password", imap_server="imap.gmail.com")
rules  = [SortRule(keyword="invoice", folder="Invoices"), SortRule(keyword="newsletter", folder="Newsletters")]

with EmailSorter(config, rules) as sorter:
    moved = sorter.sort()
print(f"Moved {moved} emails")
```

```python
# Extract PDF text and tables
from pyautokit.pdf.extractor import PDFExtractor

result = PDFExtractor("report.pdf").extract_all()
print(result.text[:500])
# → tables are in result.tables as list[TableResult]
```

```python
# Queue and publish a social post
from pyautokit.social.poster import SocialPoster

poster = SocialPoster()
post   = poster.create_draft("Launching PyAutoKit v2 🚀", platform="twitter")
poster.approve(post.id)
poster.publish_approved()
```

```python
# Sync Notion → Google Sheets
from pyautokit.notion.sync import NotionSheetsSync, SyncConfig

sync = NotionSheetsSync(SyncConfig.from_env())
sync.run()
```

### CLI

```bash
pak email-sort  --config config/email_config.example.json
pak pdf-extract report.pdf --output-dir ./output --format both
pak social-post --content "Hello from PyAutoKit!" --platform twitter
pak notion-sync --interval 15
pak scheduler   start --jobs config/jobs.yaml
pak serve                           # Start REST API at http://localhost:8000
```

### REST API

```bash
pak serve --port 8000
```

```bash
# Sort emails via HTTP
curl -X POST http://localhost:8000/api/email/sort \
  -H "Content-Type: application/json" \
  -d '{"email":"you@gmail.com","password":"app-password","imap_server":"imap.gmail.com","rules":[{"keyword":"invoice","folder":"Invoices"}]}'

# Extract PDF
curl -X POST http://localhost:8000/api/pdf/extract \
  -F "file=@report.pdf"

# Create a social post draft
curl -X POST http://localhost:8000/api/social/draft \
  -d '{"content":"Hello world!","platform":"twitter"}'
```

Interactive docs: **`http://localhost:8000/docs`**

---

## Scheduler

Run any automation on a cron or interval schedule using `config/jobs.yaml`:

```yaml
jobs:
  - name: inbox-cleanup
    module: email
    action: sort
    schedule:
      type: interval
      minutes: 30

  - name: notion-sync
    module: notion
    action: sync
    schedule:
      type: cron
      hour: "8"
      minute: "0"
```

```bash
pak scheduler start --jobs config/jobs.yaml
```

---

## Project Structure

```
PyAutoKit/
├── src/pyautokit/
│   ├── email/          # EmailSorter — IMAP inbox automation
│   ├── pdf/            # PDFExtractor — text + table extraction
│   ├── social/         # SocialPoster — draft → review → publish
│   ├── notion/         # NotionSheetsSync — Notion → Google Sheets
│   ├── scheduler/      # APScheduler-backed job runner
│   ├── api/            # FastAPI REST server
│   │   └── routers/    # email, pdf, social, notion, health
│   ├── exceptions.py   # Typed custom exceptions
│   └── logging_utils.py
├── tests/              # Unit tests — zero network calls
├── config/
│   ├── .env.example    # Environment variable template
│   ├── email_config.example.json
│   └── jobs.yaml.example
├── docs/               # Architecture, API reference, deployment
├── scripts/            # check_env.py, run_all_jobs.sh
├── .github/            # CI/CD, issue templates, PR template
├── Dockerfile
├── docker-compose.yml
├── Makefile
└── pyproject.toml
```

---

## Configuration

```bash
cp config/.env.example .env
```

| Variable | Module | Description |
|---|---|---|
| `EMAIL_ADDRESS` | email | Your email address |
| `EMAIL_PASSWORD` | email | App password (not your login password) |
| `IMAP_SERVER` | email | e.g. `imap.gmail.com` |
| `NOTION_API_KEY` | notion | From Notion integrations page |
| `NOTION_DATABASE_ID` | notion | 32-char database ID |
| `SHEETS_CREDS_FILE` | notion | Path to Google service account JSON |
| `TWITTER_API_KEY` | social | Twitter developer API key |
| `LINKEDIN_CLIENT_ID` | social | LinkedIn app client ID |

---

## Running Tests

```bash
# All tests — zero network calls, completes in <3s
make test

# With coverage report
make test-cov
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.11+ |
| API | FastAPI + Pydantic v2 |
| CLI | Typer + Rich |
| Scheduling | APScheduler |
| PDF | pdfplumber |
| Notion | notion-client |
| Sheets | gspread + google-auth |
| Testing | pytest |
| Linting | ruff + mypy |
| Packaging | setuptools / pip |

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Run `pre-commit install` after cloning.

---

## License

MIT — see [LICENSE](LICENSE).  
**Copyright © 2026 Hassan Saleem** · [github.com/hassansaleem-aptly](https://github.com/hassansaleem-aptly)
