#!/usr/bin/env python3
"""
scripts/check_env.py  —  PyAutoKit environment pre-flight checker

Verifies Python version, installed packages, and required env vars
before running PyAutoKit for the first time.

Usage:
    python scripts/check_env.py
    # or:
    make check-env

Author: Hassan Saleem (github.com/hassansaleem-aptly)
"""

from __future__ import annotations

import importlib
import os
import sys


def _ok(msg: str)   -> None: print(f"  \033[32m✓\033[0m  {msg}")
def _warn(msg: str) -> None: print(f"  \033[33m⚠\033[0m  {msg}")
def _fail(msg: str) -> None: print(f"  \033[31m✗\033[0m  {msg}")
def _head(title: str) -> None:
    print(f"\n\033[1m{title}\033[0m")
    print("─" * 46)


def check_python() -> bool:
    _head("Python Version")
    major, minor = sys.version_info[:2]
    ver = f"{major}.{minor}.{sys.version_info[2]}"
    if major == 3 and minor >= 11:
        _ok(f"Python {ver} — supported")
        return True
    _fail(f"Python {ver} — PyAutoKit requires 3.11+")
    return False


def check_env_file() -> None:
    _head(".env File")
    if os.path.exists(".env"):
        _ok(".env found")
    else:
        _warn(".env not found — copy config/.env.example to .env")


def check_env_vars() -> bool:
    _head("Environment Variables")
    groups = {
        "Email":  ["EMAIL_ADDRESS", "EMAIL_PASSWORD", "IMAP_SERVER"],
        "Notion": ["NOTION_API_KEY", "NOTION_DATABASE_ID"],
        "Social": ["TWITTER_API_KEY", "LINKEDIN_CLIENT_ID"],
    }
    any_set = False
    for group, keys in groups.items():
        set_count = sum(1 for k in keys if os.getenv(k, "").strip())
        if set_count == len(keys):
            _ok(f"{group}: all variables set")
            any_set = True
        elif set_count > 0:
            _warn(f"{group}: {set_count}/{len(keys)} variables set")
            any_set = True
        else:
            _warn(f"{group}: no variables set (module will not work)")
    return any_set


def check_packages() -> bool:
    _head("Dependencies")
    required = [
        ("fastapi",      "FastAPI"),
        ("uvicorn",      "Uvicorn"),
        ("pydantic",     "Pydantic"),
        ("pdfplumber",   "pdfplumber"),
        ("apscheduler",  "APScheduler"),
        ("typer",        "Typer"),
        ("rich",         "Rich"),
        ("notion_client","notion-client"),
        ("gspread",      "gspread"),
        ("dotenv",       "python-dotenv"),
    ]
    all_ok = True
    for mod, display in required:
        try:
            importlib.import_module(mod)
            _ok(display)
        except ImportError:
            _fail(f"{display} — not installed  (run: pip install -e .)")
            all_ok = False
    return all_ok


def main() -> None:
    print("\n\033[1m🤖 PyAutoKit Environment Check\033[0m")
    print("=" * 46)

    py_ok   = check_python()
    check_env_file()
    check_env_vars()
    deps_ok = check_packages()

    print("\n" + "=" * 46)
    if py_ok and deps_ok:
        print("\033[32m\n✅ Ready — run `pak serve` to start the API!\033[0m\n")
        sys.exit(0)
    else:
        print("\033[31m\n❌ Fix the issues above before running PyAutoKit.\033[0m\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
