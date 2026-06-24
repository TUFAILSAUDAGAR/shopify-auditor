from __future__ import annotations

from pathlib import Path
from uuid import UUID

from shopify_auditor.models.domain.finding import FindingSeverity
from shopify_auditor.reports.base import IReporter
from shopify_auditor.utils.console import console, make_findings_table

_SEVERITY_STYLES = {
    FindingSeverity.CRITICAL: "[severity.critical]CRITICAL[/severity.critical]",
    FindingSeverity.HIGH: "[severity.high]HIGH    [/severity.high]",
    FindingSeverity.MEDIUM: "[severity.medium]MEDIUM  [/severity.medium]",
    FindingSeverity.LOW: "[severity.low]LOW     [/severity.low]",
    FindingSeverity.INFO: "[severity.info]INFO    [/severity.info]",
}


class TableReporter(IReporter):
    """
    Renders audit findings as a Rich table in the terminal.

    This is the default output format for interactive use.
    Colour-codes rows by severity.
    """

    @property
    def format_id(self) -> str:
        return "table"

    async def render(self, audit_run_id: UUID, output_path: Path | None = None) -> None:
        table = make_findings_table(title=f"Audit Findings  |  run {audit_run_id}")

        # TODO: load findings from the database by audit_run_id
        # For now, render an empty table as a structural placeholder.
        table.add_row(
            "[muted]—[/muted]",
            "[muted]No findings yet — run audit collect + audit analyze first.[/muted]",
            "", "", "", "", "",
        )

        console.print(table)
