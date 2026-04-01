"""
tests/test_scheduler.py  —  PyAutoKit scheduler unit tests

Tests JobRunner config loading and trigger building.
Zero real jobs are executed — the scheduler is never started.

Author: Hassan Saleem (github.com/hassansaleem-aptly)
"""

from __future__ import annotations

import textwrap
from pathlib import Path

import pytest

from pyautokit.scheduler.runner import JobRunner


@pytest.fixture
def jobs_yaml(tmp_path: Path) -> Path:
    """Write a minimal jobs YAML and return its path."""
    content = textwrap.dedent("""\
        jobs:
          - name: test-email
            module: email
            action: sort
            schedule:
              type: interval
              minutes: 15

          - name: test-notion
            module: notion
            action: sync
            schedule:
              type: cron
              hour: "9"
              minute: "0"
    """)
    p = tmp_path / "jobs.yaml"
    p.write_text(content)
    return p


@pytest.fixture
def empty_jobs_yaml(tmp_path: Path) -> Path:
    p = tmp_path / "empty_jobs.yaml"
    p.write_text("jobs: []\n")
    return p


class TestJobRunnerLoad:

    def test_loads_two_jobs(self, jobs_yaml):
        runner = JobRunner(jobs_file=jobs_yaml)
        jobs = runner._load_jobs()
        assert len(jobs) == 2

    def test_job_names_correct(self, jobs_yaml):
        runner = JobRunner(jobs_file=jobs_yaml)
        names = [j["name"] for j in runner._load_jobs()]
        assert "test-email" in names
        assert "test-notion" in names

    def test_file_not_found_raises(self, tmp_path):
        runner = JobRunner(jobs_file=tmp_path / "nonexistent.yaml")
        with pytest.raises(FileNotFoundError):
            runner._load_jobs()

    def test_empty_jobs_returns_empty_list(self, empty_jobs_yaml):
        runner = JobRunner(jobs_file=empty_jobs_yaml)
        assert runner._load_jobs() == []


class TestTriggerBuilding:

    def test_interval_trigger(self, jobs_yaml):
        from apscheduler.triggers.interval import IntervalTrigger
        runner = JobRunner(jobs_file=jobs_yaml)
        trigger = runner._build_trigger({"type": "interval", "minutes": 30})
        assert isinstance(trigger, IntervalTrigger)

    def test_cron_trigger(self, jobs_yaml):
        from apscheduler.triggers.cron import CronTrigger
        runner = JobRunner(jobs_file=jobs_yaml)
        trigger = runner._build_trigger({"type": "cron", "hour": "8", "minute": "0"})
        assert isinstance(trigger, CronTrigger)

    def test_unknown_trigger_raises(self, jobs_yaml):
        runner = JobRunner(jobs_file=jobs_yaml)
        with pytest.raises(ValueError, match="Unknown schedule type"):
            runner._build_trigger({"type": "unknown"})
