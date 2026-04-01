"""
api/routers/social.py  —  POST /api/social/draft  |  POST /api/social/approve  |  POST /api/social/publish

Author: Hassan Saleem (github.com/hassansaleem-aptly)
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from pyautokit.social.poster import SocialPoster, PostStatus

router  = APIRouter()
_poster = SocialPoster()   # module-level instance (in-memory queue)


# ── Schemas ───────────────────────────────────────────────────────────────────

class DraftRequest(BaseModel):
    content:  str = Field(..., min_length=1, description="Post content.")
    platform: str = Field("all", description="Target platform.")


class PostResponse(BaseModel):
    id:           str
    status:       str
    platform:     str
    content:      str
    block_reason: str | None = None
    review_flags: list[str]  = []


class ActionRequest(BaseModel):
    post_id: str


# ── Routes ────────────────────────────────────────────────────────────────────

@router.post("/draft", response_model=PostResponse)
async def create_draft(request: DraftRequest) -> PostResponse:
    """Create a new post draft and run content moderation."""
    post = _poster.create_draft(request.content, platform=request.platform)
    return _to_response(post)


@router.post("/approve", response_model=PostResponse)
async def approve_post(request: ActionRequest) -> PostResponse:
    """Approve a draft or flagged post for publishing."""
    try:
        post = _poster.approve(request.post_id)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Post '{request.post_id}' not found.")
    return _to_response(post)


@router.post("/reject", response_model=PostResponse)
async def reject_post(request: ActionRequest) -> PostResponse:
    """Reject a draft post."""
    try:
        post = _poster.reject(request.post_id)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Post '{request.post_id}' not found.")
    return _to_response(post)


@router.post("/publish", response_model=list[PostResponse])
async def publish_approved() -> list[PostResponse]:
    """Publish all approved posts."""
    published = _poster.publish_approved()
    return [_to_response(p) for p in published]


@router.get("/queue", response_model=list[PostResponse])
async def get_queue() -> list[PostResponse]:
    """List all posts currently in the queue (pending or flagged)."""
    return [_to_response(p) for p in _poster.pending_posts()]


# ── Helper ────────────────────────────────────────────────────────────────────

def _to_response(post) -> PostResponse:
    return PostResponse(
        id=post.id,
        status=post.status.name,
        platform=post.platform,
        content=post.content,
        block_reason=post.block_reason,
        review_flags=post.review_flags,
    )
