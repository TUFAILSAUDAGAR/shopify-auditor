from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, timedelta
from uuid import UUID, uuid4

from shopify_auditor.collectors.base import CollectionStatus, HealthStatus
from shopify_auditor.collectors.registry import CollectorRegistry
from shopify_auditor.config.models import StoreConfig


@dataclass
class CollectorOutcome:
    plugin_id: str
    display_name: str
    status: str                  # CollectionStatus or HealthStatus string value
    records_collected: int = 0
    error: str | None = None
    latency_ms: float | None = None


@dataclass
class CollectResult:
    audit_run_id: UUID
    store_id: str
    date_from: str
    date_to: str
    outcomes: list[CollectorOutcome] = field(default_factory=list)
    elapsed_seconds: float = 0.0

    @property
    def succeeded(self) -> int:
        return sum(1 for o in self.outcomes if o.status == CollectionStatus.SUCCESS)

    @property
    def failed(self) -> int:
        return sum(1 for o in self.outcomes if o.status == CollectionStatus.FAILED)

    @property
    def skipped(self) -> int:
        return sum(1 for o in self.outcomes if o.status == CollectionStatus.SKIPPED)


async def run_collection(
    store_cfg: StoreConfig,
    collector_ids: list[str],
    registry: CollectorRegistry,
    date_from: str | None,
    date_to: str | None,
    *,
    dry_run: bool,
    audit_run_id: UUID | None = None,
    on_collector_start: Callable[[str, str], None] | None = None,
    on_collector_done: Callable[[CollectorOutcome], None] | None = None,
) -> CollectResult:
    """
    Run all selected collectors for a given store and date range.

    - In *dry_run* mode, ``health_check()`` is called instead of ``collect()``.
    - ``collect()`` must never raise; errors are captured inside
      ``CollectionResult`` and surfaced in ``CollectorOutcome.error``.
    - ``on_collector_start(plugin_id, display_name)`` is called before each
      collector; ``on_collector_done(outcome)`` is called after.  These hooks
      let callers drive a Rich progress bar without coupling the service to the
      CLI layer.
    """
    from shopify_auditor.collectors.base import CollectionContext

    t0 = time.monotonic()
    resolved_from = date_from or (date.today() - timedelta(days=30)).isoformat()
    resolved_to = date_to or date.today().isoformat()
    run_id = audit_run_id or uuid4()

    collectors = registry.for_store(collector_ids)

    ctx = CollectionContext(
        store_id=store_cfg.store_id,
        shopify_domain=store_cfg.shopify_domain,
        date_from=resolved_from,
        date_to=resolved_to,
        audit_run_id=run_id,
        dry_run=dry_run,
    )

    outcomes: list[CollectorOutcome] = []

    for collector in collectors:
        if on_collector_start:
            on_collector_start(collector.plugin_id, collector.display_name)

        c_start = time.monotonic()

        if dry_run:
            health = await collector.health_check(store_cfg.store_id)
            outcome = CollectorOutcome(
                plugin_id=collector.plugin_id,
                display_name=collector.display_name,
                status=str(health.status),
                latency_ms=float(health.latency_ms),
                error=(
                    health.message
                    if health.status not in (HealthStatus.HEALTHY, HealthStatus.UNKNOWN)
                    else None
                ),
            )
        else:
            result = await collector.collect(ctx)
            outcome = CollectorOutcome(
                plugin_id=collector.plugin_id,
                display_name=collector.display_name,
                status=str(result.status),
                error=result.error,
                latency_ms=(time.monotonic() - c_start) * 1000,
            )

        outcomes.append(outcome)

        if on_collector_done:
            on_collector_done(outcome)

    return CollectResult(
        audit_run_id=run_id,
        store_id=store_cfg.store_id,
        date_from=resolved_from,
        date_to=resolved_to,
        outcomes=outcomes,
        elapsed_seconds=time.monotonic() - t0,
    )
