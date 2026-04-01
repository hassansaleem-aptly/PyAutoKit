# PyAutoKit — Quickstart

> **Author:** Hassan Saleem — [github.com/hassansaleem-aptly](https://github.com/hassansaleem-aptly)

---

## 1. Install

```bash
git clone https://github.com/hassansaleem-aptly/PyAutoKit.git
cd PyAutoKit
pip install -e ".[dev]"
```

---

## 2. Configure

```bash
cp config/.env.example .env
# Edit .env — add your credentials
```

---

## 3. Sort Your Inbox

```bash
# Copy and edit the email config
cp config/email_config.example.json config/email_config.json

pak email-sort --config config/email_config.json --limit 50
```

---

## 4. Extract a PDF

```bash
pak pdf-extract report.pdf --output-dir ./output --format both
# → output/report.txt
# → output/report_p1_t1.csv  (one file per table)
```

---

## 5. Publish a Social Post

```bash
pak social-post --content "Launching PyAutoKit v2! 🚀" --platform twitter
# Shows status, flags for review if needed, asks for confirmation
```

---

## 6. Sync Notion to Sheets

```bash
# Requires NOTION_API_KEY + NOTION_DATABASE_ID in .env
pak notion-sync
```

---

## 7. Schedule Jobs

```bash
cp config/jobs.yaml.example config/jobs.yaml
# Edit jobs.yaml to configure your schedule

pak scheduler start --jobs config/jobs.yaml
```

---

## 8. Start the REST API

```bash
pak serve --reload          # dev mode
pak serve --workers 4       # production
```

Then open `http://localhost:8000/docs` for interactive docs.

---

## 9. Use via HTTP

```bash
# Extract a PDF
curl -X POST http://localhost:8000/api/pdf/extract \
  -F "file=@report.pdf"

# Create a social post draft
curl -X POST http://localhost:8000/api/social/draft \
  -H "Content-Type: application/json" \
  -d '{"content": "Hello from PyAutoKit!", "platform": "twitter"}'
```

---

## 10. Run Tests

```bash
make test       # all tests, zero network, <3s
make test-cov   # with coverage report
```

---

## Next Steps

- [API Reference](api_reference.md)
- [Architecture](architecture.md)
- [Deployment Guide](deployment.md)
- [ROADMAP](../ROADMAP.md)
