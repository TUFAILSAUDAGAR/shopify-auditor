from __future__ import annotations

import asyncio
from typing import Annotated
from uuid import UUID

import typer

from shopify_auditor.services.analyze_service import (
    get_latest_audit_run_id,
    run_analysis,
)
from shopify_auditor.utils.console import (
    console,
    exception_handler,
    make_findings_table,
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
    store: Annotated[
        str | None,
        typer.Option("--store", "-s", help="Store ID — used to look up the latest run."),
    ] = None,
    verbose: Annotated[
        bool,
        typer.Option("--verbose", "-v", help="Show debug output."),
    ] = False,
) -> None:
    """Analyze collected data and identify discrepancies across sources."""
    with exception_handler():
        asyncio.run(_analyze(audit_id=audit_id, store=store, verbose=verbose))


async def _analyze(*, audit_id: str | None, store: str | None, verbose: bool) -> None:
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

    # ── Run analysis ──────────────────────────────────────────────────────────
    console.rule(f"[bold cyan]Analysis[/bold cyan]  ·  {run_uuid}")
    console.print()

    with console.status("[bold cyan]Running analyzers...[/bold cyan]", spinner="dots"):
        result = await run_analysis(run_uuid)

    # ── Show findings ─────────────────────────────────────────────────────────
    if result.findings:
        table = make_findings_table(title=f"Findings  |  {run_uuid}")
        for f in result.findings:
            severity_style = f"severity.{f.severity}"
            table.add_row(
                f"[{severity_style}]{f.severity.upper()}[/{severity_style}]",
                f.metric_name,
                f.source_a,
                str(f.value_a),
                f.source_b,
                str(f.value_b),
                f"{f.delta_percentage:.1f}%",
            )
        console.print(table)
        console.print()
        print_warning(
            f"{result.finding_count} discrepancy(ies) found  "
            f"({result.critical_count} critical, {result.high_count} high)  ·  "
            f"{result.elapsed_seconds:.2f}s"
        )
    else:
        print_success(
            f"No discrepancies detected  ·  "
            f"{len(result.analyzer_ids)} analyzer(s)  ·  {result.elapsed_seconds:.2f}s"
        )

    console.print()
    print_info(f"  Next: [cyan]audit report --audit-id {run_uuid}[/cyan]")

