from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from uuid import uuid4

from shopify_auditor.collectors.registry import CollectorRegistry
from shopify_auditor.config.models import StoreConfig
from shopify_auditor.reports.formats import OutputFormat
from shopify_auditor.services.analyze_service import AnalyzeResult, run_analysis
from shopify_auditor.services.collect_service import (
    CollectResult,
    CollectorOutcome,
    run_collection,
)
from shopify_auditor.services.report_service import ReportResult, generate_report


@dataclass
class PhaseSummary:
    phase: int
    name: str
    summary: str
    elapsed_seconds: float


@dataclass
class RunResult:
    collect_result: CollectResult
    analyze_result: AnalyzeResult
    report_result: ReportResult


async def run_pipeline(
    store_cfg: StoreConfig,
    registry: CollectorRegistry,
    date_from: str | None,
    date_to: str | None,
    output_format: OutputFormat,
    output_path: Path | None,
    *,
    dry_run: bool,
    on_phase_start: Callable[[int, str], None] | None = None,
    on_phase_end: Callable[[PhaseSummary], None] | None = None,
    on_collector_start: Callable[[str, str], None] | None = None,
    on_collector_done: Callable[[CollectorOutcome], None] | None = None,
) -> RunResult:
    """
    Execute the full collect → analyze → report pipeline.

    The ``audit_run_id`` generated during collection is threaded through
    analysis and reporting so all records share the same correlation ID.

    Progress hooks let the CLI layer update a Rich display without coupling
    the service to the terminal:
    - ``on_phase_start(phase_num, description)``  — called before each phase
    - ``on_phase_end(PhaseSummary)``               — called after each phase
    - ``on_collector_start(plugin_id, name)``      — forwarded to run_collection
    - ``on_collector_done(outcome)``               — forwarded to run_collection
    """
    resolved_from = date_from or (date.today() - timedelta(days=30)).isoformat()
    resolved_to = date_to or date.today().isoformat()
    audit_run_id = uuid4()

    # ── Phase 1: Collect ──────────────────────────────────────────────────────
    if on_phase_start:
        on_phase_start(1, "Collecting data from all sources")

    collect_result = await run_collection(
        store_cfg=store_cfg,
        collector_ids=store_cfg.enabled_collectors,
        registry=registry,
        date_from=resolved_from,
        date_to=resolved_to,
        dry_run=dry_run,
        audit_run_id=audit_run_id,
        on_collector_start=on_collector_start,
        on_collector_done=on_collector_done,
    )

    if on_phase_end:
        on_phase_end(
            PhaseSummary(
                phase=1,
                name="Collection",
                summary=(
                    f"{len(collect_result.outcomes)} collectors · "
                    f"{collect_result.failed} failed"
                ),
                elapsed_seconds=collect_result.elapsed_seconds,
            )
        )

    # ── Phase 2: Analyze ──────────────────────────────────────────────────────
    if on_phase_start:
        on_phase_start(2, "Analyzing collected data")

    analyze_result = await run_analysis(audit_run_id)

    if on_phase_end:
        on_phase_end(
            PhaseSummary(
                phase=2,
                name="Analysis",
                summary=f"{analyze_result.finding_count} finding(s)",
                elapsed_seconds=analyze_result.elapsed_seconds,
            )
        )

    # ── Phase 3: Report ───────────────────────────────────────────────────────
    if on_phase_start:
        on_phase_start(3, "Generating report")

    report_result = await generate_report(
        audit_run_id=audit_run_id,
        output_format=output_format,
        output_path=output_path,
        findings=analyze_result.findings,
    )

    if on_phase_end:
        on_phase_end(
            PhaseSummary(
                phase=3,
                name="Report",
                summary=f"format={output_format}",
                elapsed_seconds=report_result.elapsed_seconds,
            )
        )

    return RunResult(
        collect_result=collect_result,
        analyze_result=analyze_result,
        report_result=report_result,
    )
