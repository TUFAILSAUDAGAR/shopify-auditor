from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from shopify_auditor.models.domain.finding import Finding


class IAnalyzer(ABC):
    """
    Interface for a single cross-source analysis component.

    Each IAnalyzer implementation compares one pair of data sources
    (e.g. Shopify vs GA4) for a specific set of metrics and produces
    a list of Findings.

    Implementations are registered with AnalysisEngine.
    """

    @property
    @abstractmethod
    def analyzer_id(self) -> str:
        """Unique identifier.  e.g. 'shopify_vs_ga4_transactions'."""
        ...

    @property
    @abstractmethod
    def description(self) -> str:
        """One-line description shown in CLI output."""
        ...

    @abstractmethod
    async def analyze(self, audit_run_id: UUID) -> list[Finding]:
        """
        Load Collection records for ``audit_run_id`` from the database
        and return zero or more Finding objects.

        Must NOT raise — return an empty list on any error.
        """
        ...
