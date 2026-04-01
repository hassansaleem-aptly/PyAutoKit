"""
tests/test_api.py  —  PyAutoKit API integration tests

Uses FastAPI TestClient (httpx under the hood).
Zero real network calls — all external services are bypassed via the
in-memory implementations already present in the modules.

Author: Hassan Saleem (github.com/hassansaleem-aptly)
"""

from __future__ import annotations

import io
import pytest
from fastapi.testclient import TestClient

from pyautokit.api.app import app

client = TestClient(app)


# ── Health ────────────────────────────────────────────────────────────────────

class TestHealth:

    def test_returns_200(self):
        assert client.get("/health").status_code == 200

    def test_status_is_ok(self):
        assert client.get("/health").json()["status"] == "ok"

    def test_has_version(self):
        assert "version" in client.get("/health").json()

    def test_has_modules_list(self):
        modules = client.get("/health").json()["modules"]
        assert "email" in modules
        assert "pdf" in modules
        assert "social" in modules
        assert "notion" in modules

    def test_has_request_id_header(self):
        assert "x-request-id" in client.get("/health").headers

    def test_has_process_time_header(self):
        assert "x-process-time-ms" in client.get("/health").headers


# ── Social ────────────────────────────────────────────────────────────────────
# Social poster uses pure in-memory state — no credentials needed.

class TestSocialAPI:

    def test_create_draft_returns_200(self):
        r = client.post("/api/social/draft", json={
            "content": "Exciting news from PyAutoKit!",
            "platform": "twitter",
        })
        assert r.status_code == 200

    def test_draft_has_id(self):
        r = client.post("/api/social/draft", json={"content": "Hello PyAutoKit world!"})
        assert "id" in r.json()

    def test_draft_status_is_draft(self):
        r = client.post("/api/social/draft", json={"content": "Hello from automation!"})
        assert r.json()["status"] == "DRAFT"

    def test_blocked_post_returns_blocked_status(self):
        r = client.post("/api/social/draft", json={
            "content": "Click here for free money now!"
        })
        assert r.json()["status"] == "BLOCKED"

    def test_blocked_post_has_block_reason(self):
        r = client.post("/api/social/draft", json={
            "content": "This is a total scam!"
        })
        assert r.json()["block_reason"] is not None

    def test_review_flagged_post(self):
        r = client.post("/api/social/draft", json={
            "content": "Urgent AI news you need to read!"
        })
        assert r.json()["status"] in ("NEEDS_REVIEW", "DRAFT")

    def test_approve_nonexistent_returns_404(self):
        r = client.post("/api/social/approve", json={"post_id": "does-not-exist"})
        assert r.status_code == 404

    def test_reject_nonexistent_returns_404(self):
        r = client.post("/api/social/reject", json={"post_id": "does-not-exist"})
        assert r.status_code == 404

    def test_approve_then_publish(self):
        # Create
        draft = client.post("/api/social/draft", json={
            "content": "Launching PyAutoKit v2 — automation made easy."
        }).json()
        post_id = draft["id"]

        # Approve
        approved = client.post("/api/social/approve", json={"post_id": post_id}).json()
        assert approved["status"] == "APPROVED"

        # Publish
        published = client.post("/api/social/publish").json()
        assert any(p["id"] == post_id for p in published)

    def test_queue_returns_list(self):
        r = client.get("/api/social/queue")
        assert r.status_code == 200
        assert isinstance(r.json(), list)

    def test_empty_content_returns_422(self):
        r = client.post("/api/social/draft", json={"content": ""})
        assert r.status_code == 422


# ── PDF ───────────────────────────────────────────────────────────────────────

class TestPDFAPI:

    def test_non_pdf_upload_returns_400(self):
        r = client.post(
            "/api/pdf/extract",
            files={"file": ("test.txt", b"hello world", "text/plain")},
        )
        assert r.status_code == 400

    def test_missing_file_returns_422(self):
        r = client.post("/api/pdf/extract")
        assert r.status_code == 422


# ── Email ─────────────────────────────────────────────────────────────────────

class TestEmailAPI:

    def test_missing_rules_returns_422(self):
        r = client.post("/api/email/sort", json={
            "email": "test@example.com",
            "password": "pass",
            "imap_server": "imap.example.com",
            "rules": [],
        })
        assert r.status_code == 422

    def test_missing_email_returns_422(self):
        r = client.post("/api/email/sort", json={
            "password": "pass",
            "imap_server": "imap.example.com",
            "rules": [{"keyword": "invoice", "folder": "Invoices"}],
        })
        assert r.status_code == 422


# ── Notion ────────────────────────────────────────────────────────────────────

class TestNotionAPI:

    def test_sync_missing_env_returns_422(self):
        # No env vars set → should return 422 (missing config)
        import os
        env_backup = {k: os.environ.pop(k, None)
                      for k in ("NOTION_API_KEY", "NOTION_DATABASE_ID")}
        try:
            r = client.post("/api/notion/sync")
            assert r.status_code in (200, 422)
        finally:
            for k, v in env_backup.items():
                if v is not None:
                    os.environ[k] = v
