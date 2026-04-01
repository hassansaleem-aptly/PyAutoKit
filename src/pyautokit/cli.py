#!/usr/bin/env python3
"""
PyAutoKit CLI  (pak)
---------------------
Provides sub-commands for every automation module.

Usage:
    pak email-sort  --config config.json [--limit 100]
    pak pdf-extract <file.pdf> [--output-dir DIR] [--format text|csv|both]
    pak social-post --content "..." [--platform twitter]
    pak notion-sync [--interval 30]
    pak scheduler   start --jobs config/jobs.yaml
    pak serve       [--host 0.0.0.0] [--port 8000] [--reload]

Author: Hassan Saleem (github.com/hassansaleem-aptly)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint
from dotenv import load_dotenv

load_dotenv()

app = typer.Typer(
    name="pak",
    help="PyAutoKit — Python automation toolkit.",
    add_completion=False,
    no_args_is_help=True,
)
console = Console()


# ── email-sort ────────────────────────────────────────────────────────────────

@app.command("email-sort")
def email_sort(
    config: str = typer.Option(..., "--config", "-c", help="Path to email config JSON."),
    limit:  int = typer.Option(100, "--limit", "-l",  help="Max emails to process."),
):
    """Sort IMAP inbox emails into folders based on keyword rules."""
    from pyautokit.email.sorter import EmailConfig, SortRule, EmailSorter

    with open(config) as f:
        cfg = json.load(f)

    email_config = EmailConfig(
        email=cfg["email"],
        password=cfg["password"],
        imap_server=cfg["imap_server"],
        imap_port=cfg.get("imap_port", 993),
    )
    rules = [SortRule(**r) for r in cfg.get("rules", [])]

    console.print(Panel(
        f"[bold]Account:[/bold]  {email_config.email}\n"
        f"[bold]Rules  :[/bold]  {len(rules)}\n"
        f"[bold]Limit  :[/bold]  {limit}",
        title="[bold cyan]📧 Email Sorter[/bold cyan]",
        border_style="cyan",
    ))

    with EmailSorter(email_config, rules) as sorter:
        moved = sorter.sort(limit=limit)

    rprint(f"\n[bold green]✓ Moved {moved} email(s).[/bold green]")


# ── pdf-extract ───────────────────────────────────────────────────────────────

@app.command("pdf-extract")
def pdf_extract(
    file:       str = typer.Argument(..., help="Path to PDF file."),
    output_dir: str = typer.Option(".", "--output-dir", "-o", help="Output directory."),
    fmt:        str = typer.Option("both", "--format", "-f",
                                   help="Output format: text | csv | both"),
):
    """Extract text and/or tables from a PDF file."""
    from pyautokit.pdf.extractor import PDFExtractor

    pdf_path = Path(file)
    if not pdf_path.exists():
        rprint(f"[red]✗ File not found: {pdf_path}[/red]")
        raise typer.Exit(1)

    extractor = PDFExtractor(pdf_path)
    out_dir   = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    console.print(Panel(
        f"[bold]File  :[/bold]  {pdf_path}\n"
        f"[bold]Output:[/bold]  {out_dir.resolve()}\n"
        f"[bold]Format:[/bold]  {fmt}",
        title="[bold yellow]📄 PDF Extractor[/bold yellow]",
        border_style="yellow",
    ))

    if fmt in ("text", "both"):
        out = out_dir / (pdf_path.stem + ".txt")
        extractor.save_text(out)
        rprint(f"[green]✓ Text saved →[/green] {out}")

    if fmt in ("csv", "both"):
        saved = extractor.save_tables_to_csv(output_dir)
        if saved:
            for p in saved:
                rprint(f"[green]✓ Table saved →[/green] {p}")
        else:
            rprint("[yellow]⚠ No tables found in this PDF.[/yellow]")


# ── social-post ───────────────────────────────────────────────────────────────

@app.command("social-post")
def social_post(
    content:  str = typer.Option(..., "--content", "-c", help="Post content."),
    platform: str = typer.Option("all", "--platform", "-p", help="Target platform."),
):
    """Draft, moderate, and publish a social media post."""
    from pyautokit.social.poster import SocialPoster, PostStatus

    poster = SocialPoster()
    post   = poster.create_draft(content, platform=platform)

    # Build a status table
    table = Table(show_header=False, box=None)
    table.add_row("[bold]Post ID :[/bold]", post.id)
    table.add_row("[bold]Platform:[/bold]", post.platform)
    table.add_row("[bold]Status  :[/bold]", post.status.name)
    table.add_row("[bold]Content :[/bold]", content[:80])
    console.print(Panel(table, title="[bold magenta]📱 Social Post[/bold magenta]", border_style="magenta"))

    if post.status == PostStatus.BLOCKED:
        rprint(f"[red]✗ Post blocked:[/red] {post.block_reason}")
        raise typer.Exit(1)

    if post.status == PostStatus.NEEDS_REVIEW:
        rprint(f"[yellow]⚠ Flagged for review — keywords: {post.review_flags}[/yellow]")
        answer = typer.confirm("Approve and publish?")
        if not answer:
            poster.reject(post.id)
            rprint("[yellow]Post rejected.[/yellow]")
            raise typer.Exit(0)

    poster.approve(post.id)
    poster.publish_approved()
    rprint("[bold green]✓ Post published.[/bold green]")


# ── notion-sync ───────────────────────────────────────────────────────────────

@app.command("notion-sync")
def notion_sync(
    interval: Optional[int] = typer.Option(None, "--interval", "-i",
                                            help="Override sync interval (minutes)."),
):
    """Sync a Notion database to Google Sheets."""
    from pyautokit.notion.sync import NotionSheetsSync, SyncConfig

    config = SyncConfig.from_env()
    if interval:
        config.sync_interval_minutes = interval

    console.print(Panel(
        f"[bold]Database     :[/bold]  {config.database_id}\n"
        f"[bold]Sync interval:[/bold]  {config.sync_interval_minutes} min",
        title="[bold blue]🗃️  Notion Sync[/bold blue]",
        border_style="blue",
    ))

    sync = NotionSheetsSync(config)
    sync.run()
    rprint("[bold green]✓ Sync complete.[/bold green]")


# ── scheduler ─────────────────────────────────────────────────────────────────

scheduler_app = typer.Typer(help="Manage scheduled automation jobs.")
app.add_typer(scheduler_app, name="scheduler")


@scheduler_app.command("start")
def scheduler_start(
    jobs: str = typer.Option("config/jobs.yaml", "--jobs", "-j",
                              help="Path to jobs YAML config."),
):
    """Start the job scheduler from a YAML config file."""
    from pyautokit.scheduler.runner import JobRunner

    rprint(f"[bold green]⏰ Starting scheduler — config: {jobs}[/bold green]")
    runner = JobRunner(jobs_file=jobs)
    runner.start()


# ── serve ─────────────────────────────────────────────────────────────────────

@app.command("serve")
def serve(
    host:    str  = typer.Option("0.0.0.0", "--host"),
    port:    int  = typer.Option(8000, "--port", "-p"),
    reload:  bool = typer.Option(False, "--reload", help="Dev hot-reload."),
    workers: int  = typer.Option(1, "--workers", "-w"),
):
    """Launch the PyAutoKit REST API server."""
    import uvicorn

    display = "localhost" if host == "0.0.0.0" else host
    console.print(Panel(
        f"[bold]Host   :[/bold]  {host}\n"
        f"[bold]Port   :[/bold]  {port}\n"
        f"[bold]Docs   :[/bold]  http://{display}:{port}/docs\n"
        f"[bold]Reload :[/bold]  {reload}",
        title="[bold green]🌐 PyAutoKit API Server[/bold green]",
        border_style="green",
    ))

    uvicorn.run(
        "pyautokit.api.app:app",
        host=host,
        port=port,
        reload=reload,
        workers=workers if not reload else 1,
        log_level="info",
    )


# ── Entry point ───────────────────────────────────────────────────────────────

def main() -> None:
    app()


if __name__ == "__main__":
    main()
