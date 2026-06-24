from __future__ import annotations

from pathlib import Path
from uuid import UUID

from shopify_auditor.reports.base import IReporter


class HtmlReporter(IReporter):
    """
    Renders audit findings as a self-contained HTML report.

    Uses a Jinja2 template (templates/report.html.j2) — implementation deferred.
    The rendered file is suitable for sharing with non-technical stakeholders.
    """

    @property
    def format_id(self) -> str:
        return "html"

    async def render(self, audit_run_id: UUID, output_path: Path | None = None) -> None:
        # TODO: render Jinja2 template with findings data
        raise NotImplementedError(
            "HTML reporter is not yet implemented. Use --format table or --format json."
        )
