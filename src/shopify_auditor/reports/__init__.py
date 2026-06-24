from __future__ import annotations

from shopify_auditor.reports.base import IReporter
from shopify_auditor.reports.formats import OutputFormat
from shopify_auditor.reports.html_reporter import HtmlReporter
from shopify_auditor.reports.json_reporter import JsonReporter
from shopify_auditor.reports.table_reporter import TableReporter

_REPORTERS: dict[OutputFormat, IReporter] = {
    OutputFormat.TABLE: TableReporter(),
    OutputFormat.JSON: JsonReporter(),
    OutputFormat.HTML: HtmlReporter(),
}


def get_reporter(fmt: OutputFormat) -> IReporter:
    """Return the reporter for the requested format."""
    return _REPORTERS[fmt]


__all__ = [
    "IReporter",
    "OutputFormat",
    "TableReporter",
    "JsonReporter",
    "HtmlReporter",
    "get_reporter",
]
