from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from uuid import UUID


class IReporter(ABC):
    """
    Interface for all report renderers.

    One implementation per output format: table, JSON, HTML, CSV.
    """

    @property
    @abstractmethod
    def format_id(self) -> str:
        """Matches an ``OutputFormat`` value.  e.g. 'table', 'json'."""
        ...

    @abstractmethod
    async def render(self, audit_run_id: UUID, output_path: Path | None = None) -> None:
        """
        Load findings for ``audit_run_id`` and render the report.

        - If ``output_path`` is None, write to stdout / terminal.
        - If ``output_path`` is provided, write to that file.

        Must NOT raise — log errors and exit gracefully.
        """
        ...
