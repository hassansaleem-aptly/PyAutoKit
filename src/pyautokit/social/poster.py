#!/usr/bin/env python3
"""
Social Media Poster
Draft, review, approve, and publish posts to multiple platforms.
"""

import logging
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Optional
from uuid import uuid4

logger = logging.getLogger(__name__)


class PostStatus(Enum):
    DRAFT = auto()
    NEEDS_REVIEW = auto()
    BLOCKED = auto()
    APPROVED = auto()
    REJECTED = auto()
    PUBLISHED = auto()


@dataclass
class Post:
    """Represents a single social media post and its lifecycle state."""
    content: str
    platform: str = "all"
    id: str = field(default_factory=lambda: str(uuid4())[:8])
    status: PostStatus = PostStatus.DRAFT
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None
    block_reason: Optional[str] = None
    review_flags: list[str] = field(default_factory=list)

    def _touch(self) -> None:
        self.updated_at = datetime.now()


@dataclass
class ModerationConfig:
    """Keywords that block or flag posts for human review."""
    blocked_keywords: list[str] = field(
        default_factory=lambda: ["spam", "scam", "free money"]
    )
    review_keywords: list[str] = field(
        default_factory=lambda: ["AI", "news", "urgent"]
    )


class SocialPoster:
    """
    Manages a queue of social media posts through a draft → review →
    approve/reject → publish workflow.
    """

    def __init__(self, moderation: Optional[ModerationConfig] = None) -> None:
        self.moderation = moderation or ModerationConfig()
        self._posts: dict[str, Post] = {}

    # ------------------------------------------------------------------ #
    # Draft creation                                                       #
    # ------------------------------------------------------------------ #

    def create_draft(self, content: str, platform: str = "all") -> Post:
        """
        Create a new draft post and run moderation checks.
        Returns the Post with its initial status set.
        """
        post = Post(content=content, platform=platform)
        lower = content.lower()

        # Hard block
        blocked = [
            kw for kw in self.moderation.blocked_keywords
            if kw.lower() in lower
        ]
        if blocked:
            post.status = PostStatus.BLOCKED
            post.block_reason = f"Blocked keywords: {', '.join(blocked)}"
            logger.warning("Post blocked — %s", post.block_reason)
            self._posts[post.id] = post
            return post

        # Soft flag for human review
        flags = [
            kw for kw in self.moderation.review_keywords
            if kw.lower() in lower
        ]
        if flags:
            post.status = PostStatus.NEEDS_REVIEW
            post.review_flags = flags
            logger.info("Post flagged for review — keywords: %s", flags)
        else:
            post.status = PostStatus.DRAFT

        self._posts[post.id] = post
        logger.info("Draft created [%s]: %s…", post.id, content[:50])
        return post

    # ------------------------------------------------------------------ #
    # Review workflow                                                      #
    # ------------------------------------------------------------------ #

    def pending_posts(self) -> list[Post]:
        """Return all posts that need a human decision."""
        return [
            p for p in self._posts.values()
            if p.status in (PostStatus.DRAFT, PostStatus.NEEDS_REVIEW)
        ]

    def approve(self, post_id: str) -> Post:
        """Mark a post as approved and ready to publish."""
        post = self._get_or_raise(post_id)
        post.status = PostStatus.APPROVED
        post._touch()
        logger.info("Post approved [%s]", post_id)
        return post

    def reject(self, post_id: str) -> Post:
        """Reject a post."""
        post = self._get_or_raise(post_id)
        post.status = PostStatus.REJECTED
        post._touch()
        logger.info("Post rejected [%s]", post_id)
        return post

    # ------------------------------------------------------------------ #
    # Publishing                                                           #
    # ------------------------------------------------------------------ #

    def publish_approved(self) -> list[Post]:
        """
        Publish all approved posts.
        Replace the print statements here with real API calls per platform.
        """
        published = []
        for post in self._posts.values():
            if post.status != PostStatus.APPROVED:
                continue
            self._publish_one(post)
            post.status = PostStatus.PUBLISHED
            post._touch()
            published.append(post)
        return published

    def _publish_one(self, post: Post) -> None:
        """
        Stub: replace with actual API calls (tweepy, linkedin-api, etc.).
        """
        logger.info(
            "Publishing [%s] to %s: %s…",
            post.id, post.platform, post.content[:40],
        )

    # ------------------------------------------------------------------ #
    # Internal                                                             #
    # ------------------------------------------------------------------ #

    def _get_or_raise(self, post_id: str) -> Post:
        if post_id not in self._posts:
            raise KeyError(f"No post with id={post_id!r}")
        return self._posts[post_id]
