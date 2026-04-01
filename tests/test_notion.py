"""
Tests for NotionSheetsSync.
"""

import json
import os
import tempfile
from pathlib import Path

import pytest

from pyautokit.notion.sync import NotionSheetsSync, SyncConfig


def make_sync(tmp_path: Path) -> NotionSheetsSync:
    config = SyncConfig(
        notion_api_key="secret_test",
        database_id="db_test_id",
    )
    return NotionSheetsSync(config, cache_path=tmp_path / "cache.json")


def test_sync_config_from_env(monkeypatch):
    monkeypatch.setenv("NOTION_API_KEY", "key123")
    monkeypatch.setenv("NOTION_DATABASE_ID", "db456")
    monkeypatch.setenv("SYNC_INTERVAL_MINUTES", "15")

    cfg = SyncConfig.from_env()
    assert cfg.notion_api_key == "key123"
    assert cfg.database_id == "db456"
    assert cfg.sync_interval_minutes == 15


def test_sync_config_missing_env_raises(monkeypatch):
    monkeypatch.delenv("NOTION_API_KEY", raising=False)
    monkeypatch.delenv("NOTION_DATABASE_ID", raising=False)
    with pytest.raises(KeyError):
        SyncConfig.from_env()


def test_detect_changes_no_pages(tmp_path):
    """With an empty stub, detect_changes returns no changes."""
    sync = make_sync(tmp_path)
    changes = sync.detect_changes()
    assert changes == []


def test_cache_is_written_after_sync(tmp_path):
    sync = make_sync(tmp_path)
    sync.detect_changes()
    assert (tmp_path / "cache.json").exists()


def test_parse_properties_title():
    page = {
        "properties": {
            "Name": {
                "type": "title",
                "title": [{"plain_text": "Hello"}],
            }
        }
    }
    result = NotionSheetsSync._parse_properties(page)
    assert result["Name"] == "Hello"


def test_parse_properties_checkbox():
    page = {
        "properties": {
            "Done": {"type": "checkbox", "checkbox": True}
        }
    }
    result = NotionSheetsSync._parse_properties(page)
    assert result["Done"] is True


def test_parse_properties_multi_select():
    page = {
        "properties": {
            "Tags": {
                "type": "multi_select",
                "multi_select": [{"name": "python"}, {"name": "automation"}],
            }
        }
    }
    result = NotionSheetsSync._parse_properties(page)
    assert result["Tags"] == "python, automation"


def test_run_no_changes_does_not_push(tmp_path, capsys):
    """run() with no changes should log 'No changes' and not call push."""
    sync = make_sync(tmp_path)
    # Patch _push_to_sheets to detect if it's called
    pushed = []
    sync._push_to_sheets = lambda rows: pushed.append(rows)
    sync.run()
    assert pushed == []
