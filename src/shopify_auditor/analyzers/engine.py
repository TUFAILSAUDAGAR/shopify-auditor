from __future__ import annotations

from uuid import UUID

from loguru import logger

from shopify_auditor.analyzers.base import IAnalyzer
from shopify_auditor.models.domain.finding import Finding


class AnalysisEngine:
    """
    Orchestrates all registered IAnalyzer instances for a given AuditRun.

    Usage:
        engine = AnalysisEngine()
        engine.register(ShopifyVsGA4Analyzer(db))
        engine.register(GTMTagPresenceAnalyzer(db))

        findings = await engine.run(audit_run_id)
    """

    def __init__(self) -> None:
        self._analyzers: list[IAnalyzer] = []

    def register(self, analyzer: IAnalyzer) -> None:
        self._analyzers.append(analyzer)
        logger.debug(f"Registered analyzer: {analyzer.analyzer_id}")

    def registered_ids(self) -> list[str]:
        return [a.analyzer_id for a in self._analyzers]

    async def run(self, audit_run_id: UUID) -> list[Finding]:
        """
        Run all analyzers sequentially and aggregate their findings.

        Individual analyzer failures are logged and skipped so that
        one bad analyzer does not block the rest.
        """
        all_findings: list[Finding] = []

        for analyzer in self._analyzers:
            logger.debug(f"Running analyzer: {analyzer.analyzer_id}")
            try:
                findings = await analyzer.analyze(audit_run_id)
                all_findings.extend(findings)
                logger.debug(f"Analyzer {analyzer.analyzer_id} produced {len(findings)} finding(s)")
            except Exception as exc:
                logger.error(f"Analyzer {analyzer.analyzer_id} failed: {exc}")

        return all_findings
