"""
pyautokit/scheduler/runner.py
------------------------------
APScheduler-backed job runner for PyAutoKit.

Reads a YAML jobs config and schedules each automation module
to run on an interval or cron schedule.

Author: Hassan Saleem (github.com/hassansaleem-aptly)
"""

from __future__ import annotations

import logging
import signal
import time
from pathlib import Path
from typing import Any

import yaml
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger

from pyautokit.logging_utils import get_logger

logger = get_logger(__name__)


# ── Job dispatch ──────────────────────────────────────────────────────────────

def _run_email_sort() -> None:
    """Run email sort using environment-based config."""
    import json, os
    from pyautokit.email.sorter import EmailConfig, SortRule, EmailSorter

    config_path = os.getenv("EMAIL_CONFIG_FILE", "config/email_config.example.json")
    with open(config_path) as f:
        cfg = json.load(f)

    email_config = EmailConfig(
        email=cfg["email"],
        password=cfg["password"],
        imap_server=cfg["imap_server"],
        imap_port=cfg.get("imap_port", 993),
    )
    rules = [SortRule(**r) for r in cfg.get("rules", [])]
    with EmailSorter(email_config, rules) as sorter:
        moved = sorter.sort()
    logger.info("[scheduler] email-sort: moved %d emails", moved)


def _run_notion_sync() -> None:
    """Run Notion → Sheets sync using environment config."""
    from pyautokit.notion.sync import NotionSheetsSync, SyncConfig

    sync = NotionSheetsSync(SyncConfig.from_env())
    sync.run()
    logger.info("[scheduler] notion-sync: complete")


_JOB_ACTIONS: dict[str, Any] = {
    "email.sort":   _run_email_sort,
    "notion.sync":  _run_notion_sync,
}


# ── JobRunner ─────────────────────────────────────────────────────────────────

class JobRunner:
    """
    Reads a YAML jobs config and runs each job on schedule using APScheduler.

    YAML format:
        jobs:
          - name: inbox-cleanup
            module: email
            action: sort
            schedule:
              type: interval
              minutes: 30

          - name: notion-daily
            module: notion
            action: sync
            schedule:
              type: cron
              hour: "8"
              minute: "0"
    """

    def __init__(self, jobs_file: str | Path = "config/jobs.yaml") -> None:
        self.jobs_file = Path(jobs_file)
        self._scheduler = BlockingScheduler(timezone="UTC")

    def _load_jobs(self) -> list[dict]:
        if not self.jobs_file.exists():
            raise FileNotFoundError(f"Jobs config not found: {self.jobs_file}")
        with open(self.jobs_file) as f:
            return yaml.safe_load(f).get("jobs", [])

    def _build_trigger(self, schedule: dict):
        stype = schedule.get("type", "interval")
        if stype == "interval":
            return IntervalTrigger(
                minutes=schedule.get("minutes", 30),
                hours=schedule.get("hours", 0),
            )
        elif stype == "cron":
            return CronTrigger(
                hour=schedule.get("hour", "*"),
                minute=schedule.get("minute", "0"),
                day_of_week=schedule.get("day_of_week", "*"),
            )
        raise ValueError(f"Unknown schedule type: {stype!r}")

    def _register(self, job_def: dict) -> None:
        name   = job_def.get("name", "unnamed")
        module = job_def.get("module", "")
        action = job_def.get("action", "")
        key    = f"{module}.{action}"

        func = _JOB_ACTIONS.get(key)
        if func is None:
            logger.warning("No handler for job '%s' (key=%s) — skipping", name, key)
            return

        trigger = self._build_trigger(job_def.get("schedule", {}))
        self._scheduler.add_job(func, trigger, id=name, name=name, replace_existing=True)
        logger.info("Registered job '%s' — %s", name, trigger)

    def start(self) -> None:
        """Load all jobs from YAML and start the blocking scheduler."""
        jobs = self._load_jobs()
        if not jobs:
            logger.warning("No jobs found in %s", self.jobs_file)
            return

        for job_def in jobs:
            self._register(job_def)

        logger.info("PyAutoKit scheduler starting with %d job(s)…", len(jobs))

        # Graceful shutdown on SIGINT / SIGTERM
        def _shutdown(signum, frame):
            logger.info("Shutting down scheduler…")
            self._scheduler.shutdown(wait=False)

        signal.signal(signal.SIGINT,  _shutdown)
        signal.signal(signal.SIGTERM, _shutdown)

        self._scheduler.start()
