from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any
from uuid import UUID, uuid4


class FindingSeverity(StrEnum):
    CRITICAL = "critical"   # >50 % delta or complete data absence
    HIGH = "high"           # 20–50 % delta
    MEDIUM = "medium"       # 5–20 % delta
    LOW = "low"             # 1–5 % delta
    INFO = "info"           # configuration observation; no numeric delta


@dataclass
class Finding:
    """
    A detected discrepancy between the same metric from two different sources.

    Produced by the AnalysisEngine and persisted in the local database for
    later report generation.
    """

    audit_run_id: UUID
    metric_name: str         # e.g. "transactions", "revenue", "purchase_events"
    source_a: str            # DataSource identifier, e.g. "shopify"
    value_a: Any
    source_b: str            # DataSource identifier, e.g. "ga4"
    value_b: Any
    delta_percentage: float  # |value_a - value_b| / baseline * 100
    severity: FindingSeverity

    id: UUID = field(default_factory=uuid4)
    context: dict[str, Any] = field(default_factory=dict)
    remediation: str | None = None
