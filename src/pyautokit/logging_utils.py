"""
Shared logging helpers for the automation toolkit.
"""

import logging
import sys


def get_logger(name: str) -> logging.Logger:
    """Return a module-level logger. Caller passes __name__."""
    return logging.getLogger(name)


def configure_root_logger(level: int = logging.INFO) -> None:
    """
    Set up a sensible default handler on the root logger.
    Call this once from your application entry point (e.g. the CLI).
    Libraries should never call this — they just use get_logger().
    """
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(
        logging.Formatter(
            fmt="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
            datefmt="%H:%M:%S",
        )
    )
    root = logging.getLogger()
    root.setLevel(level)
    if not root.handlers:
        root.addHandler(handler)
