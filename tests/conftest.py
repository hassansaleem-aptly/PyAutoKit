"""
Shared pytest fixtures available to all test modules.
"""

import pytest
from pathlib import Path


@pytest.fixture
def tmp_dir(tmp_path: Path) -> Path:
    """Alias for tmp_path — a fresh temporary directory per test."""
    return tmp_path


@pytest.fixture
def sample_sort_rules():
    from pyautokit.email.sorter import SortRule
    return [
        SortRule(keyword="invoice", folder="Invoices"),
        SortRule(keyword="newsletter", folder="Newsletters"),
        SortRule(keyword="receipt", folder="Invoices"),
    ]


@pytest.fixture
def default_poster():
    from pyautokit.social.poster import SocialPoster
    return SocialPoster()
