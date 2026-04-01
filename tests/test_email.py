"""
Tests for EmailSorter.
Run with:  pytest tests/ -v
"""

from pyautokit.email.sorter import EmailConfig, SortRule, EmailSorter


def test_sort_rule_dataclass():
    rule = SortRule(keyword="invoice", folder="Invoices")
    assert rule.keyword == "invoice"
    assert rule.folder == "Invoices"


def test_email_config_defaults():
    cfg = EmailConfig(email="a@b.com", password="secret", imap_server="imap.b.com")
    assert cfg.imap_port == 993
