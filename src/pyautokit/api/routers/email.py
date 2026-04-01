"""
api/routers/email.py  —  POST /api/email/sort

Author: Hassan Saleem (github.com/hassansaleem-aptly)
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter()


# ── Schemas ───────────────────────────────────────────────────────────────────

class SortRuleRequest(BaseModel):
    keyword: str = Field(..., description="Keyword to match in subject/body.")
    folder:  str = Field(..., description="Destination IMAP folder.")


class EmailSortRequest(BaseModel):
    email:       str = Field(..., description="Email address.")
    password:    str = Field(..., description="IMAP app password.")
    imap_server: str = Field(..., description="IMAP server hostname.")
    imap_port:   int = Field(993,  description="IMAP SSL port.")
    rules:       list[SortRuleRequest] = Field(..., min_length=1)
    limit:       int = Field(100, ge=1, le=1000)


class EmailSortResponse(BaseModel):
    moved: int
    message: str


# ── Route ─────────────────────────────────────────────────────────────────────

@router.post("/sort", response_model=EmailSortResponse)
async def sort_emails(request: EmailSortRequest) -> EmailSortResponse:
    """
    Sort IMAP inbox emails into folders based on keyword rules.

    Returns the number of emails moved.
    """
    from pyautokit.email.sorter import EmailConfig, SortRule, EmailSorter
    from pyautokit.exceptions import RemoteConnectionError

    config = EmailConfig(
        email=request.email,
        password=request.password,
        imap_server=request.imap_server,
        imap_port=request.imap_port,
    )
    rules = [SortRule(keyword=r.keyword, folder=r.folder) for r in request.rules]

    try:
        with EmailSorter(config, rules) as sorter:
            moved = sorter.sort(limit=request.limit)
    except RemoteConnectionError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Email sort failed: {exc}")

    return EmailSortResponse(moved=moved, message=f"Moved {moved} email(s).")
