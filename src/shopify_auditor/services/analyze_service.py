from __future__ import annotations

import time
from dataclasses import dataclass, field
from uuid import UUID

from shopify_auditor.analyzers.engine import AnalysisEngine
from shopify_auditor.models.domain.finding import Finding, FindingSeverity


@dataclass
class AnalyzeResult:
    audit_run_id: UUID
    findings: list[Finding] = field(default_factory=list)
    analyzer_ids: list[str] = field(default_factory=list)
    elapsed_seconds: float = 0.0

    @property
    def finding_count(self) -> int:
        return len(self.findings)

    @property
    def critical_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == FindingSeverity.CRITICAL)

    @property
    def high_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == FindingSeverity.HIGH)


async def run_analysis(audit_run_id: UUID) -> AnalyzeResult:
    """
    Run all registered analyzers for the given audit run.

    The engine silently captures per-analyzer exceptions so that one
    failing analyzer does not block the rest.

    Concrete analyzers are registered here as they are implemented:
        engine.register(ShopifyVsGA4Analyzer())
    """
    t0 = time.monotonic()
    engine = AnalysisEngine()
    # TODO: register concrete analyzers as they are implemented.

    findings = await engine.run(audit_run_id)

    return AnalyzeResult(
        audit_run_id=audit_run_id,
        findings=findings,
        analyzer_ids=engine.registered_ids(),
        elapsed_seconds=time.monotonic() - t0,
    )


async def get_latest_audit_run_id(store_id: str | None = None) -> UUID | None:
    """
    Return the UUID of the most recent audit run, optionally filtered by store.

    Returns None if no runs exist in the local database.
    NOTE: Database query not yet implemented.
    """
    # TODO: query AuditRunModel ORDER BY started_at DESC, optionally filter by store_id.
    return None
