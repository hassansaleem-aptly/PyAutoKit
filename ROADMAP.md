# PyAutoKit — Roadmap

> **Author:** Hassan Saleem — [github.com/hassansaleem-aptly](https://github.com/hassansaleem-aptly)

---

## ✅ v2.0 — Current Release

- FastAPI REST API for all modules
- APScheduler job runner (interval + cron)
- Typer + Rich CLI (`pak`)
- Docker + docker-compose
- GitHub Actions CI/CD
- Full test suite (zero network calls)

---

## 🔜 v2.1 — Real Platform Integrations

- [ ] Twitter/X posting via `tweepy`
- [ ] LinkedIn posting via LinkedIn API
- [ ] Slack notifications on job completion/failure
- [ ] Gmail OAuth2 support (replace app password)

---

## 🔜 v2.2 — Advanced Scheduling

- [ ] Web UI dashboard for viewing job status and history
- [ ] Job retry on failure with configurable backoff
- [ ] Per-job logging to individual log files
- [ ] Email notification when a job fails

---

## 🔜 v2.3 — More Automation Modules

- [ ] **Calendar** — create/list Google Calendar events
- [ ] **Sheets** — read/write Google Sheets directly (not just as sync target)
- [ ] **Slack** — send messages, post to channels
- [ ] **GitHub** — create issues, comment on PRs

---

## 🔜 v3.0 — Hosted Platform

- [ ] Multi-user web dashboard
- [ ] OAuth-based credential management (no `.env` files)
- [ ] Job templates marketplace
- [ ] Webhook triggers (run a job when a URL is hit)

---

## 💬 Suggest a Feature

Open a [Feature Request](https://github.com/hassansaleem-aptly/PyAutoKit/issues/new?template=feature_request.md).
