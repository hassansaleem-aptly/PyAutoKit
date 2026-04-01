# PyAutoKit REST API Reference

> **Author:** Hassan Saleem — [github.com/hassansaleem-aptly](https://github.com/hassansaleem-aptly)
> **Base URL:** `http://localhost:8000`
> **Interactive docs:** `http://localhost:8000/docs`

---

## Standard Response Headers

| Header | Description |
|---|---|
| `X-Request-ID` | Short UUID for tracing/debugging |
| `X-Process-Time-Ms` | Server processing time in milliseconds |

---

## Endpoints

### `GET /health`

Health probe — use for Kubernetes liveness checks.

```json
{
  "status": "ok",
  "version": "2.0.0",
  "modules": ["email", "pdf", "social", "notion", "scheduler"]
}
```

---

### `POST /api/email/sort`

Sort IMAP inbox emails into folders by keyword rules.

**Request:**
```json
{
  "email": "you@gmail.com",
  "password": "app-password",
  "imap_server": "imap.gmail.com",
  "imap_port": 993,
  "rules": [
    { "keyword": "invoice", "folder": "Invoices" },
    { "keyword": "newsletter", "folder": "Newsletters" }
  ],
  "limit": 100
}
```

**Response:**
```json
{ "moved": 12, "message": "Moved 12 email(s)." }
```

**Errors:** `422` validation · `502` IMAP connection failure

---

### `POST /api/pdf/extract`

Extract text and tables from an uploaded PDF file.

**Request:** `multipart/form-data` with `file` field (PDF only).

**Response:**
```json
{
  "filename": "report.pdf",
  "page_count": 5,
  "text": "--- Page 1 ---\n...",
  "tables": [
    {
      "page": 2,
      "table_index": 1,
      "rows": 8,
      "data": [["Name", "Value"], ["Revenue", "12000"], ...]
    }
  ]
}
```

**Errors:** `400` not a PDF · `422` extraction failed

---

### `POST /api/social/draft`

Create a new post draft and run content moderation.

**Request:**
```json
{ "content": "Launching PyAutoKit v2! 🚀", "platform": "twitter" }
```

**Response:**
```json
{
  "id": "a1b2c3d4",
  "status": "DRAFT",
  "platform": "twitter",
  "content": "Launching PyAutoKit v2! 🚀",
  "block_reason": null,
  "review_flags": []
}
```

Status values: `DRAFT` · `NEEDS_REVIEW` · `BLOCKED` · `APPROVED` · `REJECTED` · `PUBLISHED`

---

### `POST /api/social/approve`

Approve a draft or flagged post.

```json
{ "post_id": "a1b2c3d4" }
```

---

### `POST /api/social/reject`

Reject a post.

```json
{ "post_id": "a1b2c3d4" }
```

---

### `POST /api/social/publish`

Publish all approved posts. Returns list of published posts.

---

### `GET /api/social/queue`

List all posts currently pending approval or review.

---

### `POST /api/notion/sync`

Sync the configured Notion database to Google Sheets.

Reads credentials from environment: `NOTION_API_KEY`, `NOTION_DATABASE_ID`, `SHEETS_CREDS_FILE`.

**Response:**
```json
{
  "changes_detected": 3,
  "synced": true,
  "message": "Synced 3 change(s)."
}
```

**Errors:** `422` missing environment variables

---

## Error Format

All errors follow this structure:

```json
{ "detail": "Human-readable message.", "type": "ExceptionClassName" }
```
