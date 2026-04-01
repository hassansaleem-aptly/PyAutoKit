#!/usr/bin/env python3
"""
Notion → Google Sheets Sync
Detect changes in a Notion database and push them to Google Sheets.
"""

import json
import logging
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger(__name__)

# Property type handlers ------------------------------------------------

_PROP_HANDLERS: dict[str, Any] = {
    "title":        lambda v: (v.get("title") or [{}])[0].get("plain_text", ""),
    "rich_text":    lambda v: " ".join(t.get("plain_text", "") for t in v.get("rich_text", [])),
    "select":       lambda v: (v.get("select") or {}).get("name", ""),
    "multi_select": lambda v: ", ".join(i.get("name", "") for i in v.get("multi_select", [])),
    "date":         lambda v: (v.get("date") or {}).get("start", ""),
    "checkbox":     lambda v: v.get("checkbox", False),
    "number":       lambda v: v.get("number", 0),
    "url":          lambda v: v.get("url", ""),
    "people":       lambda v: ", ".join(p.get("name", "") for p in v.get("people", [])),
}


@dataclass
class SyncConfig:
    """All configuration needed to run a sync."""
    notion_api_key: str
    database_id: str
    sheets_credentials_file: str = "credentials.json"
    sync_interval_minutes: int = 30

    @classmethod
    def from_env(cls) -> "SyncConfig":
        """Build a SyncConfig from environment variables."""
        return cls(
            notion_api_key=os.environ["NOTION_API_KEY"],
            database_id=os.environ["NOTION_DATABASE_ID"],
            sheets_credentials_file=os.environ.get(
                "SHEETS_CREDS_FILE", "credentials.json"
            ),
            sync_interval_minutes=int(
                os.environ.get("SYNC_INTERVAL_MINUTES", "30")
            ),
        )


class NotionSheetsSync:
    """
    Fetches pages from a Notion database, diffs against a local cache,
    and pushes updates to Google Sheets.
    """

    def __init__(
        self,
        config: SyncConfig,
        cache_path: str | Path = "notion_cache.json",
    ) -> None:
        self.config = config
        self.cache_path = Path(cache_path)

    # ------------------------------------------------------------------ #
    # Notion helpers                                                       #
    # ------------------------------------------------------------------ #

    def _fetch_pages(self) -> list[dict]:
        """
        Fetch all pages from the Notion database.
        Swap the stub below for the real notion_client call.
        """
        # from notion_client import Client
        # notion = Client(auth=self.config.notion_api_key)
        # return notion.databases.query(
        #     database_id=self.config.database_id
        # ).get("results", [])
        logger.info("Fetching pages from Notion (stub)")
        return []

    @staticmethod
    def _parse_properties(page: dict) -> dict[str, Any]:
        """Flatten Notion page properties into a plain dict."""
        result: dict[str, Any] = {}
        for key, value in page.get("properties", {}).items():
            prop_type = value.get("type", "")
            handler = _PROP_HANDLERS.get(prop_type)
            result[key] = handler(value) if handler else None
        return result

    # ------------------------------------------------------------------ #
    # Cache helpers                                                        #
    # ------------------------------------------------------------------ #

    def _load_cache(self) -> dict[str, dict]:
        if self.cache_path.exists():
            return json.loads(self.cache_path.read_text(encoding="utf-8"))
        return {}

    def _save_cache(self, data: dict[str, dict]) -> None:
        self.cache_path.write_text(
            json.dumps(data, indent=2, default=str), encoding="utf-8"
        )

    # ------------------------------------------------------------------ #
    # Sheets helpers                                                       #
    # ------------------------------------------------------------------ #

    def _push_to_sheets(self, rows: list[dict]) -> None:
        """
        Write rows to Google Sheets.
        Swap the stub below for the real gspread call.
        """
        # import gspread
        # gc = gspread.service_account(filename=self.config.sheets_credentials_file)
        # ws = gc.open("Notion Sync").sheet1
        # ws.clear()
        # if rows:
        #     ws.update([list(rows[0].keys())] + [list(r.values()) for r in rows])
        logger.info("Pushing %d row(s) to Google Sheets (stub)", len(rows))

    # ------------------------------------------------------------------ #
    # Public API                                                           #
    # ------------------------------------------------------------------ #

    def detect_changes(self) -> list[dict]:
        """
        Compare current Notion data against the local cache.
        Returns a list of change records with 'type' ('new' | 'updated')
        and 'page' (the parsed properties dict).
        """
        pages = self._fetch_pages()
        cache = self._load_cache()
        changes: list[dict] = []

        updated_cache: dict[str, dict] = dict(cache)
        for page in pages:
            page_id = page.get("id", "")
            props = self._parse_properties(page)
            if page_id not in cache:
                changes.append({"type": "new", "page": props})
            elif cache[page_id] != props:
                changes.append({"type": "updated", "page": props})
            updated_cache[page_id] = props

        self._save_cache(updated_cache)
        return changes

    def run(self) -> None:
        """Detect changes and, if any exist, push a full sync to Sheets."""
        logger.info(
            "Sync started — database: %s", self.config.database_id
        )
        changes = self.detect_changes()

        if not changes:
            logger.info("No changes detected — nothing to sync")
            return

        logger.info(
            "%d change(s) detected: %s",
            len(changes),
            [f"{c['type']}:{c['page'].get('Name', '?')}" for c in changes],
        )

        all_pages = self._fetch_pages()
        rows = [self._parse_properties(p) for p in all_pages]
        self._push_to_sheets(rows)

        logger.info(
            "Sync complete — next run in %d min",
            self.config.sync_interval_minutes,
        )
