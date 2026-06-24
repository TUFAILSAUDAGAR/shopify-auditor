from __future__ import annotations

from shopify_auditor.collectors.base import (
    CollectionContext,
    CollectionResult,
    CollectionStatus,
    HealthCheckResult,
    HealthStatus,
    ICollector,
)


class GoogleAdsCollector(ICollector):
    """
    Collects data from the Google Ads API.

    Data collected (implementation deferred):
    - Campaign performance: impressions, clicks, cost, conversions, ROAS
    - Conversion actions: type, category, counting method, status
    - Auto-tagging enabled/disabled status
    - Conversion tracking linked to GA4

    Authentication: OAuth2 (developer token + refresh token).
    """

    @property
    def plugin_id(self) -> str:
        return "google_ads"

    @property
    def display_name(self) -> str:
        return "Google Ads"

    async def health_check(self, store_id: str) -> HealthCheckResult:
        # TODO: call GoogleAdsClient.get_service("GoogleAdsService").search()
        return HealthCheckResult(
            plugin_id=self.plugin_id,
            status=HealthStatus.UNKNOWN,
            latency_ms=0,
            message="Not yet implemented",
        )

    async def collect(self, ctx: CollectionContext) -> CollectionResult:
        # TODO: use google-ads client to query campaigns and conversions
        return CollectionResult(
            plugin_id=self.plugin_id,
            store_id=ctx.store_id,
            audit_run_id=ctx.audit_run_id,
            status=CollectionStatus.SKIPPED,
            error="Google Ads collector not yet implemented",
        )
