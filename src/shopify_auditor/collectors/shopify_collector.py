from __future__ import annotations

from shopify_auditor.collectors.base import (
    CollectionContext,
    CollectionResult,
    CollectionStatus,
    HealthCheckResult,
    HealthStatus,
    ICollector,
)


class ShopifyCollector(ICollector):
    """
    Collects data from the Shopify Admin GraphQL API.

    Data collected (implementation deferred):
    - Orders (revenue, transaction count, line items)
    - Customers (total, new vs returning)
    - Web Pixels (registered pixels, sandbox pixels)
    - Webhooks (configured topics, active state)
    - Customer Events configuration
    """

    @property
    def plugin_id(self) -> str:
        return "shopify"

    @property
    def display_name(self) -> str:
        return "Shopify Admin API"

    async def health_check(self, store_id: str) -> HealthCheckResult:
        # TODO: call GET /admin/api/{version}/shop.json and measure latency
        return HealthCheckResult(
            plugin_id=self.plugin_id,
            status=HealthStatus.UNKNOWN,
            latency_ms=0,
            message="Not yet implemented",
        )

    async def collect(self, ctx: CollectionContext) -> CollectionResult:
        # TODO: execute GraphQL queries against the Admin API
        return CollectionResult(
            plugin_id=self.plugin_id,
            store_id=ctx.store_id,
            audit_run_id=ctx.audit_run_id,
            status=CollectionStatus.SKIPPED,
            error="Shopify collector not yet implemented",
        )
