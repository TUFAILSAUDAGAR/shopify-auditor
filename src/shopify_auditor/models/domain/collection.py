from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import Any
from uuid import UUID, uuid4


class CollectionStatus(StrEnum):
    SUCCESS = "success"
    PARTIAL = "partial"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class Collection:
    """
    Raw data payload returned by a single collector during one AuditRun.

    ``raw_data`` is intentionally untyped here — each collector owns its
    own schema (defined in collectors/<name>/schemas.py).
    """

    audit_run_id: UUID
    plugin_id: str               # e.g. "shopify", "ga4"
    store_id: str
    status: CollectionStatus

    id: UUID = field(default_factory=uuid4)
    collected_at: datetime = field(default_factory=datetime.utcnow)
    raw_data: dict[str, Any] = field(default_factory=dict)
    error: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
