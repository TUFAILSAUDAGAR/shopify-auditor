from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import Any
from uuid import UUID, uuid4


# ─── Status enums ─────────────────────────────────────────────────────────────


class CollectionStatus(StrEnum):
    SUCCESS = "success"
    PARTIAL = "partial"
    FAILED = "failed"
    SKIPPED = "skipped"


class HealthStatus(StrEnum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


# ─── Value objects ────────────────────────────────────────────────────────────


@dataclass
class CollectionContext:
    """
    Inputs provided to every collector at runtime.

    Constructed by the CLI and passed unchanged into ``ICollector.collect()``.
    """

    store_id: str
    shopify_domain: str
    date_from: str           # ISO 8601: "2024-01-01"
    date_to: str             # ISO 8601: "2024-01-31"
    audit_run_id: UUID
    dry_run: bool = False
    options: dict[str, Any] = field(default_factory=dict)


@dataclass
class CollectionResult:
    """
    Raw payload returned by a collector after one run.

    Errors are captured inside this object — ``collect()`` must NEVER raise.
    The calling code checks ``status`` and ``error`` to decide how to proceed.
    """

    plugin_id: str
    store_id: str
    audit_run_id: UUID
    status: CollectionStatus

    id: UUID = field(default_factory=uuid4)
    collected_at: datetime = field(default_factory=datetime.utcnow)
    raw_data: dict[str, Any] = field(default_factory=dict)
    error: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class HealthCheckResult:
    """Result of a lightweight liveness check before data collection."""

    plugin_id: str
    status: HealthStatus
    latency_ms: int
    message: str = ""


# ─── Interface ────────────────────────────────────────────────────────────────


class ICollector(ABC):
    """
    Contract that every data-source collector must satisfy.

    Implementations live in their respective sub-modules and are
    registered in ``collectors/__init__.py`` via ``register_all()``.

    Rules:
    - ``collect()`` must NEVER raise — capture errors in ``CollectionResult``.
    - ``health_check()`` must be fast (< 5 s timeout expected by caller).
    - Credentials are retrieved from the OS keychain inside the implementation;
      they are NEVER passed in as arguments.
    """

    @property
    @abstractmethod
    def plugin_id(self) -> str:
        """Unique machine-readable identifier.  e.g. 'shopify', 'ga4'."""
        ...

    @property
    @abstractmethod
    def display_name(self) -> str:
        """Human-readable name shown in CLI output."""
        ...

    @property
    def requires_browser(self) -> bool:
        """
        Return True if this collector needs a Playwright browser instance.

        The CLI will initialise PlaywrightAdapter before calling ``collect()``
        and pass it via ``CollectionContext.options['browser']``.
        """
        return False

    @abstractmethod
    async def health_check(self, store_id: str) -> HealthCheckResult:
        """
        Verify credentials and API availability without collecting data.

        Should be idempotent and side-effect free.
        """
        ...

    @abstractmethod
    async def collect(self, ctx: CollectionContext) -> CollectionResult:
        """
        Collect raw data from the source.

        Must return a ``CollectionResult`` — never raise an exception.
        Set ``status=FAILED`` and populate ``error`` for any failure.
        """
        ...
