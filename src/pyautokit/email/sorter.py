#!/usr/bin/env python3
"""
Email Sorter
Automatically sort emails into folders based on configurable keyword rules.
"""

import imaplib
import email
import logging
from email.header import decode_header
from dataclasses import dataclass
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class SortRule:
    """A single sorting rule: move emails matching `keyword` to `folder`."""
    keyword: str
    folder: str


@dataclass
class EmailConfig:
    """IMAP connection configuration."""
    email: str
    password: str
    imap_server: str
    imap_port: int = 993


class EmailSorter:
    """
    Connects to an IMAP mailbox and moves emails into folders
    based on keyword rules applied to subject and body.
    """

    def __init__(self, config: EmailConfig, rules: list[SortRule]) -> None:
        self.config = config
        self.rules = rules
        self._mail: Optional[imaplib.IMAP4_SSL] = None

    # ------------------------------------------------------------------ #
    # Connection lifecycle                                                 #
    # ------------------------------------------------------------------ #

    def connect(self) -> None:
        """Open and authenticate an IMAP SSL connection."""
        self._mail = imaplib.IMAP4_SSL(
            self.config.imap_server, self.config.imap_port
        )
        self._mail.login(self.config.email, self.config.password)
        logger.info("Connected to %s", self.config.email)

    def disconnect(self) -> None:
        """Close the IMAP connection gracefully."""
        if self._mail:
            try:
                self._mail.close()
                self._mail.logout()
            except Exception:
                pass
            finally:
                self._mail = None
        logger.info("Disconnected")

    def __enter__(self) -> "EmailSorter":
        self.connect()
        return self

    def __exit__(self, *_) -> None:
        self.disconnect()

    # ------------------------------------------------------------------ #
    # Internal helpers                                                     #
    # ------------------------------------------------------------------ #

    def _get_body(self, msg: email.message.Message) -> str:
        """Return the plain-text body of an email message."""
        if msg.is_multipart():
            for part in msg.walk():
                if (
                    part.get_content_type() == "text/plain"
                    and "attachment" not in str(part.get("Content-Disposition"))
                ):
                    return part.get_payload(decode=True).decode(
                        "utf-8", errors="ignore"
                    )
        else:
            payload = msg.get_payload(decode=True)
            if payload:
                return payload.decode("utf-8", errors="ignore")
        return ""

    def _ensure_folder(self, folder: str) -> None:
        """Create an IMAP folder if it does not already exist."""
        try:
            self._mail.create(folder)
        except Exception:
            pass  # Folder already exists — that's fine.

    # ------------------------------------------------------------------ #
    # Public API                                                           #
    # ------------------------------------------------------------------ #

    def sort(self, source_folder: str = "INBOX", limit: int = 100) -> int:
        """
        Fetch up to `limit` emails from `source_folder` and apply sort rules.

        Returns the number of emails moved.
        """
        if not self._mail:
            raise RuntimeError("Not connected. Call connect() first.")

        self._mail.select(source_folder)
        _, messages = self._mail.search(None, "ALL")
        email_ids = messages[0].split()[-limit:]

        moved = 0
        for email_id in email_ids:
            _, msg_data = self._mail.fetch(email_id, "(RFC822)")
            for part in msg_data:
                if not isinstance(part, tuple):
                    continue

                msg = email.message_from_bytes(part[1])
                subject = msg.get("subject", "")
                body = self._get_body(msg)
                combined = f"{subject} {body}".lower()

                for rule in self.rules:
                    if rule.keyword.lower() in combined:
                        self._ensure_folder(rule.folder)
                        self._mail.copy(email_id, rule.folder)
                        self._mail.store(email_id, "+FLAGS", "\\Deleted")
                        logger.info(
                            "Moved '%s…' → %s", subject[:50], rule.folder
                        )
                        moved += 1
                        break  # First matching rule wins.

        self._mail.expunge()
        logger.info("Sorted %d email(s)", moved)
        return moved
