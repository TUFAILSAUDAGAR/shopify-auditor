from __future__ import annotations

from shopify_auditor.collectors.base import (
    CollectionContext,
    CollectionResult,
    CollectionStatus,
    HealthCheckResult,
    HealthStatus,
    ICollector,
)


class RechargeCollector(ICollector):
    """
    Collects data from the Recharge Payments REST API.

    Data collected (implementation deferred):
    - Active and cancelled subscription counts
    - MRR and total subscription revenue
    - Charge history (processed, failed, queued)
    - Shopify integration health check
    - Webhook configuration

    Authentication: API key stored in OS keychain.
    """

    @property
    def plugin_id(self) -> str:
        return "recharge"

    @property
    def display_name(self) -> str:
        return "Recharge Payments"

    async def health_check(self, store_id: str) -> HealthCheckResult:
        # TODO: call GET /shop with the Recharge API key to verify access
        return HealthCheckResult(
            plugin_id=self.plugin_id,
            status=HealthStatus.UNKNOWN,
            latency_ms=0,
            message="Not yet implemented",
        )

    async def collect(self, ctx: CollectionContext) -> CollectionResult:
        # TODO: use httpx to call Recharge REST API
        return CollectionResult(
            plugin_id=self.plugin_id,
            store_id=ctx.store_id,
            audit_run_id=ctx.audit_run_id,
            status=CollectionStatus.SKIPPED,
            error="Recharge collector not yet implemented",
        )
