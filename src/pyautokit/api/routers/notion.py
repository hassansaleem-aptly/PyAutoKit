"""
api/routers/notion.py  —  POST /api/notion/sync

Author: Hassan Saleem (github.com/hassansaleem-aptly)
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter()


class SyncResponse(BaseModel):
    changes_detected: int
    synced:           bool
    message:          str


@router.post("/sync", response_model=SyncResponse)
async def sync_notion() -> SyncResponse:
    """
    Sync the configured Notion database to Google Sheets.

    Reads credentials from environment variables (NOTION_API_KEY,
    NOTION_DATABASE_ID, SHEETS_CREDS_FILE).
    """
    from pyautokit.notion.sync import NotionSheetsSync, SyncConfig

    try:
        config = SyncConfig.from_env()
    except KeyError as exc:
        raise HTTPException(
            status_code=422,
            detail=f"Missing environment variable: {exc}. Check your .env configuration.",
        )

    sync    = NotionSheetsSync(config)
    changes = sync.detect_changes()

    if changes:
        sync.run()

    return SyncResponse(
        changes_detected=len(changes),
        synced=bool(changes),
        message=f"Synced {len(changes)} change(s)." if changes else "No changes detected.",
    )
