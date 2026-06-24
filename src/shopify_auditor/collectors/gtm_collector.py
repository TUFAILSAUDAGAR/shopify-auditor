from __future__ import annotations

from shopify_auditor.collectors.base import (
    CollectionContext,
    CollectionResult,
    CollectionStatus,
    HealthCheckResult,
    HealthStatus,
    ICollector,
)


class GTMCollector(ICollector):
    """
    Collects data from the Google Tag Manager API and browser data-layer.

    Data collected (implementation deferred):
    - Container configuration: tags, triggers, variables
    - GA4 tag presence and configuration
    - Conversion tracking tag presence (Google Ads)
    - Unpublished workspace changes
    - Browser-side: dataLayer event capture via Playwright
    - Network requests to analytics endpoints

    Authentication: service account JSON key.
    Requires browser: Yes (for data-layer capture).
    """

    @property
    def plugin_id(self) -> str:
        return "gtm"

    @property
    def display_name(self) -> str:
        return "Google Tag Manager"

    @property
    def requires_browser(self) -> bool:
        return True

    async def health_check(self, store_id: str) -> HealthCheckResult:
        # TODO: call accounts.containers.list to verify API access
        return HealthCheckResult(
            plugin_id=self.plugin_id,
            status=HealthStatus.UNKNOWN,
            latency_ms=0,
            message="Not yet implemented",
        )

    async def collect(self, ctx: CollectionContext) -> CollectionResult:
        # TODO: call GTM Management API + Playwright data-layer capture
        return CollectionResult(
            plugin_id=self.plugin_id,
            store_id=ctx.store_id,
            audit_run_id=ctx.audit_run_id,
            status=CollectionStatus.SKIPPED,
            error="GTM collector not yet implemented",
        )
