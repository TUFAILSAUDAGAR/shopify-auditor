from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Annotated
from uuid import UUID

import typer

from shopify_auditor.reports import OutputFormat
from shopify_auditor.services.analyze_service import get_latest_audit_run_id
from shopify_auditor.services.report_service import generate_report
from shopify_auditor.utils.console import (
    console,
    exception_handler,
    print_info,
    print_success,
    print_warning,
)


def cmd(
    audit_id: Annotated[
        str | None,
        typer.Option(
            "--audit-id", "-a",
            help="Audit run ID (UUID).  Uses the most recent run if omitted.",
        ),
    ] = None,
    output_format: Annotated[
        OutputFormat,
        typer.Option("--format", "-f", help="Output format.", show_default=True),
    ] = OutputFormat.TABLE,
    output_path: Annotated[
        Path | None,
        typer.Option("--output", "-o", help="File path to write the report.  Stdout if omitted."),
    ] = None,
    store: Annotated[
        str | None,
        typer.Option("--store", "-s", help="Store ID — used to look up the latest run."),
    ] = None,
    verbose: Annotated[
        bool,
        typer.Option("--verbose", "-v", help="Show debug output."),
    ] = False,
) -> None:
    """Generate and render an audit report from analysis results."""
    with exception_handler():
        asyncio.run(
            _report(
                audit_id=audit_id,
                output_format=output_format,
                output_path=output_path,
                store=store,
                verbose=verbose,
            )
        )


async def _report(
    *,
    audit_id: str | None,
    output_format: OutputFormat,
    output_path: Path | None,
    store: str | None,
    verbose: bool,
) -> None:
    from shopify_auditor.utils.logging_setup import setup_logging

    setup_logging(verbose=verbose)

    # ── Resolve audit run ID ──────────────────────────────────────────────────
    run_uuid: UUID

    if audit_id is None:
        latest = await get_latest_audit_run_id(store)
        if latest is None:
            print_warning("No --audit-id supplied and no previous runs found in the database.")
            print_info("  Run [cyan]audit collect --store <id>[/cyan] first.")
            raise typer.Exit(1)
        run_uuid = latest
        print_info(f"Using most recent run: [bold]{run_uuid}[/bold]")
    else:
        try:
            run_uuid = UUID(audit_id)
        except ValueError:
            print_warning(f"Invalid audit ID: [bold]{audit_id!r}[/bold]  (expected a UUID)")
            raise typer.Exit(1)

    # ── Generate report ───────────────────────────────────────────────────────
    console.rule(
        f"[bold cyan]Report[/bold cyan]  ·  {run_uuid}  ·  format={output_format}"
    )
    console.print()

    with console.status("[bold cyan]Generating report...[/bold cyan]", spinner="dots"):
        result = await generate_report(
            audit_run_id=run_uuid,
            output_format=output_format,
            output_path=output_path,
        )

    console.print()
    if output_path:
        print_success(
            f"Report written to [bold]{output_path}[/bold]  ·  {result.elapsed_seconds:.2f}s"
        )
    else:
        print_success(
            f"Report rendered  ·  format={output_format}  ·  {result.elapsed_seconds:.2f}s"
        )

