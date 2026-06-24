from __future__ import annotations

import json
from pathlib import Path
from uuid import UUID

from shopify_auditor.reports.base import IReporter
from shopify_auditor.utils.console import console


class JsonReporter(IReporter):
    """
    Renders audit findings as a JSON document.

    Suitable for programmatic consumption, CI/CD pipelines, and
    passing results to external tools.
    """

    @property
    def format_id(self) -> str:
        return "json"

    async def render(self, audit_run_id: UUID, output_path: Path | None = None) -> None:
        # TODO: load findings from database and serialise
        payload = {
            "audit_run_id": str(audit_run_id),
            "findings": [],
            "summary": {
                "total": 0,
                "critical": 0,
                "high": 0,
                "medium": 0,
                "low": 0,
                "info": 0,
            },
        }

        output = json.dumps(payload, indent=2, default=str)

        if output_path:
            output_path.write_text(output, encoding="utf-8")
            console.print(f"[success]✓[/success]  Report written to: {output_path}")
        else:
            console.print_json(output)
