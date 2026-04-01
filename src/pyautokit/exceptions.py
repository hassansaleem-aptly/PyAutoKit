"""
Custom exceptions for the automation toolkit.

Raising specific exceptions (rather than generic ValueError / RuntimeError)
lets callers catch only what they care about.
"""


class AutomationError(Exception):
    """Base class for all toolkit errors."""


class RemoteConnectionError(AutomationError):
    """Raised when a remote connection (IMAP, Notion, Sheets) fails."""


class ConfigurationError(AutomationError):
    """Raised when required config values are missing or invalid."""


class ExtractionError(AutomationError):
    """Raised when PDF text or table extraction fails."""


class ModerationError(AutomationError):
    """Raised when a post is blocked by moderation rules."""


class SyncError(AutomationError):
    """Raised when a Notion → Sheets sync operation fails."""
