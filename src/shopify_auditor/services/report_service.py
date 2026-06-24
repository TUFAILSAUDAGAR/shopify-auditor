from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID

from shopify_auditor.models.domain.finding import Finding
from shopify_auditor.reports.formats import OutputFormat


@dataclass
class ReportResult:
    audit_run_id: UUID
    output_format: OutputFormat
    output_path: Path | None
    finding_count: int
    elapsed_seconds: float = 0.0


async def generate_report(
    audit_run_id: UUID,
    output_format: OutputFormat,
    output_path: Path | None,
    *,
    findings: list[Finding] | None = None,
) -> ReportResult:
    """
    Invoke the appropriate reporter and render the findings.

    The *findings* list will be loaded from the database once DB integration
    is complete.  Until then, the reporter renders a placeholder row.
    """
    from shopify_auditor.reports import get_reporter

    t0 = time.monotonic()
    reporter = get_reporter(output_format)
    await reporter.render(audit_run_id, output_path)

    return ReportResult(
        audit_run_id=audit_run_id,
        output_format=output_format,
        output_path=output_path,
        finding_count=len(findings) if findings is not None else 0,
        elapsed_seconds=time.monotonic() - t0,
    )


async def get_findings(audit_run_id: UUID) -> list[Finding]:
    """
    Load findings for an audit run from the local database.
    NOTE: Database query not yet implemented — returns an empty list.
    """
    # TODO: query FindingModel by audit_run_id, map rows to Finding domain objects.
    return []
