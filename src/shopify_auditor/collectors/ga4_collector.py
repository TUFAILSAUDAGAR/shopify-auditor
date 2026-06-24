from __future__ import annotations

from shopify_auditor.collectors.base import (
    CollectionContext,
    CollectionResult,
    CollectionStatus,
    HealthCheckResult,
    HealthStatus,
    ICollector,
)


class GA4Collector(ICollector):
    """
    Collects data from the Google Analytics 4 Data API.

    Data collected (implementation deferred):
    - E-commerce metrics: transactions, revenue, AOV
    - Event counts: purchase, add_to_cart, begin_checkout, page_view
    - Traffic sources and attribution
    - Property + stream configuration (measurement ID, conversion events)

    Authentication: service account JSON key or OAuth2.
    """

    @property
    def plugin_id(self) -> str:
        return "ga4"

    @property
    def display_name(self) -> str:
        return "Google Analytics 4"

    async def health_check(self, store_id: str) -> HealthCheckResult:
        # TODO: call runReport with minimal date range to verify credentials
        return HealthCheckResult(
            plugin_id=self.plugin_id,
            status=HealthStatus.UNKNOWN,
            latency_ms=0,
            message="Not yet implemented",
        )

    async def collect(self, ctx: CollectionContext) -> CollectionResult:
        # TODO: call google-analytics-data BetaAnalyticsDataAsyncClient
        return CollectionResult(
            plugin_id=self.plugin_id,
            store_id=ctx.store_id,
            audit_run_id=ctx.audit_run_id,
            status=CollectionStatus.SKIPPED,
            error="GA4 collector not yet implemented",
        )
