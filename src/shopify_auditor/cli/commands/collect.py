from __future__ import annotations

import asyncio
import time
from datetime import date, timedelta
from typing import Annotated
from uuid import UUID

import typer
from rich.table import Table

from shopify_auditor.collectors import registry
from shopify_auditor.config.manager import ConfigManager
from shopify_auditor.services.collect_service import (
    CollectResult,
    CollectorOutcome,
    run_collection,
)
from shopify_auditor.utils.console import (
    console,
    create_progress,
    exception_handler,
    print_info,
    print_success,
    print_warning,
)


def cmd(
    store: Annotated[
        str | None,
        typer.Option("--store", "-s", help="Store ID.  Uses default_store from config if omitted."),
    ] = None,
    source: Annotated[
        str | None,
        typer.Option(
            "--source",
            help="Restrict to one collector: shopify | ga4 | gtm | google_ads | recharge",
        ),
    ] = None,
    date_from: Annotated[
        str | None,
        typer.Option("--from", help="Start date YYYY-MM-DD.  Defaults to 30 days ago."),
    ] = None,
    date_to: Annotated[
        str | None,
        typer.Option("--to", help="End date YYYY-MM-DD.  Defaults to today."),
    ] = None,
    dry_run: Annotated[
        bool,
        typer.Option("--dry-run", help="Health-check only; make no API calls."),
    ] = False,
    verbose: Annotated[
        bool,
        typer.Option("--verbose", "-v", help="Show debug output."),
    ] = False,
) -> None:
    """Collect raw analytics data from configured sources for a store."""
    with exception_handler():
        asyncio.run(
            _collect(
                store_id=store,
                source=source,
                date_from=date_from,
                date_to=date_to,
                dry_run=dry_run,
                verbose=verbose,
            )
        )


async def _collect(
    *,
    store_id: str | None,
    source: str | None,
    date_from: str | None,
    date_to: str | None,
    dry_run: bool,
    verbose: bool,
) -> None:
    from shopify_auditor.utils.logging_setup import setup_logging

    setup_logging(verbose=verbose)

    config_manager = ConfigManager()
    store_cfg = config_manager.resolve_store(store_id)

    resolved_from = date_from or (date.today() - timedelta(days=30)).isoformat()
    resolved_to = date_to or date.today().isoformat()
    collector_ids = [source] if source else store_cfg.enabled_collectors

    collectors = registry.for_store(collector_ids)
    if not collectors:
        print_warning("No collectors matched.  Check --source or store config.")
        raise typer.Exit(1)

    console.rule(
        f"[bold cyan]{'Health Check' if dry_run else 'Collecting'}[/bold cyan]"
        f"  ·  {store_cfg.display_name}"
    )
    console.print()
    print_info(f"Date range:  {resolved_from} → {resolved_to}")
    if dry_run:
        print_warning("DRY RUN — health checks only, no API calls.")
    console.print()

    # ── Run with per-collector progress bar ───────────────────────────────────
    t0 = time.monotonic()

    with create_progress() as progress:
        task = progress.add_task("Preparing...", total=len(collectors))

        def on_start(plugin_id: str, display_name: str) -> None:
            verb = "Checking" if dry_run else "Collecting"
            progress.update(task, description=f"{verb}: [cyan]{display_name}[/cyan]")

        def on_done(outcome: CollectorOutcome) -> None:
            progress.advance(task)

        result = await run_collection(
            store_cfg=store_cfg,
            collector_ids=collector_ids,
            registry=registry,
            date_from=resolved_from,
            date_to=resolved_to,
            dry_run=dry_run,
            on_collector_start=on_start,
            on_collector_done=on_done,
        )

    # ── Results table ─────────────────────────────────────────────────────────
    console.print()
    _render_outcomes_table(result)
    console.print()

    elapsed = time.monotonic() - t0
    n = len(result.outcomes)
    print_success(
        f"{'Health check' if dry_run else 'Collection'} complete  ·  "
        f"{n} collector(s)  ·  {result.failed} failed  ·  {elapsed:.2f}s"
    )
    console.print()
    print_info(f"Audit run ID: [bold]{result.audit_run_id}[/bold]")
    print_info(f"  Next: [cyan]audit analyze --audit-id {result.audit_run_id}[/cyan]")


# ─── Helpers ──────────────────────────────────────────────────────────────────


def _status_str(status: str, dry_run: bool) -> str:
    """Map a collector status string to a coloured Rich markup label."""
    s = status.lower()
    if s in ("success", "healthy"):
        return "[success]✓ ok[/success]"
    if s in ("skipped", "unknown"):
        return "[muted]— skip[/muted]"
    if s in ("partial", "degraded"):
        return "[warning]~ partial[/warning]"
    return "[error]✗ error[/error]"


def _render_outcomes_table(result: CollectResult) -> None:
    table = Table(
        title="Collector Status",
        show_header=True,
        header_style="bold magenta",
        border_style="dim",
    )
    table.add_column("Collector", style="bold", min_width=22)
    table.add_column("Status", width=14, no_wrap=True)
    table.add_column("Latency", justify="right", width=10)
    table.add_column("Notes")

    for o in result.outcomes:
        latency = f"{o.latency_ms:.0f} ms" if o.latency_ms is not None else "—"
        table.add_row(
            o.display_name,
            _status_str(o.status, dry_run=False),
            latency,
            o.error or "",
        )

    console.print(table)
