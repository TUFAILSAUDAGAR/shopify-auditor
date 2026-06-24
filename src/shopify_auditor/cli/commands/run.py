from __future__ import annotations

import asyncio
from datetime import date, timedelta
from pathlib import Path
from typing import Annotated

import typer

from shopify_auditor.collectors import registry
from shopify_auditor.config.manager import ConfigManager
from shopify_auditor.reports import OutputFormat
from shopify_auditor.services.run_service import PhaseSummary, run_pipeline
from shopify_auditor.utils.console import (
    console,
    exception_handler,
    print_info,
    print_success,
    print_warning,
    success_panel,
)


def cmd(
    store: Annotated[
        str | None,
        typer.Option("--store", "-s", help="Store ID.  Uses default_store from config if omitted."),
    ] = None,
    date_from: Annotated[
        str | None,
        typer.Option("--from", help="Start date YYYY-MM-DD.  Defaults to 30 days ago."),
    ] = None,
    date_to: Annotated[
        str | None,
        typer.Option("--to", help="End date YYYY-MM-DD.  Defaults to today."),
    ] = None,
    output_format: Annotated[
        OutputFormat,
        typer.Option("--format", "-f", help="Report output format.", show_default=True),
    ] = OutputFormat.TABLE,
    output_path: Annotated[
        Path | None,
        typer.Option("--output", "-o", help="File path for the report.  Stdout if omitted."),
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
    """Full audit pipeline: collect → analyze → report in a single command."""
    with exception_handler():
        asyncio.run(
            _run(
                store_id=store,
                date_from=date_from,
                date_to=date_to,
                output_format=output_format,
                output_path=output_path,
                dry_run=dry_run,
                verbose=verbose,
            )
        )


async def _run(
    *,
    store_id: str | None,
    date_from: str | None,
    date_to: str | None,
    output_format: OutputFormat,
    output_path: Path | None,
    dry_run: bool,
    verbose: bool,
) -> None:
    from shopify_auditor.utils.logging_setup import setup_logging

    setup_logging(verbose=verbose)

    config_manager = ConfigManager()
    store_cfg = config_manager.resolve_store(store_id)

    resolved_from = date_from or (date.today() - timedelta(days=30)).isoformat()
    resolved_to = date_to or date.today().isoformat()

    # ── Header ────────────────────────────────────────────────────────────────
    console.rule(
        f"[bold cyan]Audit Pipeline[/bold cyan]  ·  {store_cfg.display_name}"
    )
    console.print()
    print_info(f"Store:   [bold]{store_cfg.store_id}[/bold] ({store_cfg.shopify_domain})")
    print_info(f"Period:  {resolved_from} → {resolved_to}")
    if dry_run:
        print_warning("DRY RUN — health checks only, no API calls.")
    console.print()

    # ── Phase callbacks (Terraform-style step output) ─────────────────────────
    def on_phase_start(phase: int, description: str) -> None:
        print_info(f"[{phase}/3] {description}...")

    def on_phase_end(summary: PhaseSummary) -> None:
        print_success(
            f"    [bold]{summary.summary}[/bold]  ({summary.elapsed_seconds:.2f}s)"
        )
        console.print()

    # ── Execute pipeline ──────────────────────────────────────────────────────
    result = await run_pipeline(
        store_cfg=store_cfg,
        registry=registry,
        date_from=resolved_from,
        date_to=resolved_to,
        output_format=output_format,
        output_path=output_path,
        dry_run=dry_run,
        on_phase_start=on_phase_start,
        on_phase_end=on_phase_end,
    )

    # ── Summary panel ─────────────────────────────────────────────────────────
    cr = result.collect_result
    ar = result.analyze_result
    rr = result.report_result

    report_line = (
        f"Report:      saved to [bold]{output_path}[/bold]"
        if output_path
        else f"Report:      rendered to stdout  (format={output_format})"
    )

    success_panel(
        "Audit Complete",
        f"Audit run ID: [bold]{cr.audit_run_id}[/bold]\n"
        f"Collectors:   {cr.succeeded}/{len(cr.outcomes)} succeeded\n"
        f"Findings:     {ar.finding_count} detected\n"
        f"{report_line}",
    )

