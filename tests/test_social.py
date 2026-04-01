"""
Tests for SocialPoster.
"""

from pyautokit.social.poster import SocialPoster, PostStatus, ModerationConfig


def make_poster() -> SocialPoster:
    return SocialPoster(
        ModerationConfig(
            blocked_keywords=["spam"],
            review_keywords=["urgent"],
        )
    )


def test_draft_clean_post():
    poster = make_poster()
    post = poster.create_draft("Hello world!")
    assert post.status == PostStatus.DRAFT


def test_draft_blocked():
    poster = make_poster()
    post = poster.create_draft("Buy spam now!")
    assert post.status == PostStatus.BLOCKED
    assert post.block_reason is not None


def test_draft_needs_review():
    poster = make_poster()
    post = poster.create_draft("This is urgent news")
    assert post.status == PostStatus.NEEDS_REVIEW
    assert "urgent" in post.review_flags


def test_approve_and_publish():
    poster = make_poster()
    post = poster.create_draft("Clean post")
    poster.approve(post.id)
    published = poster.publish_approved()
    assert len(published) == 1
    assert published[0].status == PostStatus.PUBLISHED


def test_reject():
    poster = make_poster()
    post = poster.create_draft("Another post")
    poster.reject(post.id)
    assert post.status == PostStatus.REJECTED
