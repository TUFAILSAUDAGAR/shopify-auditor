from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from uuid import UUID, uuid4


class AuditRunStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    PARTIAL = "partial"    # some collectors failed
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class AuditRun:
    """
    Represents a single end-to-end audit execution.

    Created by ``audit collect`` (or ``audit run``) and referenced by
    all Collection and Finding records produced during that run.
    """

    store_id: str
    date_from: str           # ISO 8601: "2024-01-01"
    date_to: str             # ISO 8601: "2024-01-31"

    id: UUID = field(default_factory=uuid4)
    status: AuditRunStatus = AuditRunStatus.PENDING
    started_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: datetime | None = None
    error: str | None = None
    collector_ids: list[str] = field(default_factory=list)
