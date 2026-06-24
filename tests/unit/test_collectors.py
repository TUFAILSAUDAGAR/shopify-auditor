from __future__ import annotations

from uuid import uuid4

import pytest

from shopify_auditor.collectors.base import (
    CollectionContext,
    CollectionStatus,
    HealthStatus,
)
from shopify_auditor.collectors.ga4_collector import GA4Collector
from shopify_auditor.collectors.google_ads_collector import GoogleAdsCollector
from shopify_auditor.collectors.gtm_collector import GTMCollector
from shopify_auditor.collectors.recharge_collector import RechargeCollector
from shopify_auditor.collectors.registry import CollectorRegistry
from shopify_auditor.collectors.shopify_collector import ShopifyCollector
from shopify_auditor.utils.errors import PluginError


# ─── Registry tests ───────────────────────────────────────────────────────────

class TestCollectorRegistry:
    def test_register_and_get(self, fresh_registry: CollectorRegistry) -> None:
        collector = ShopifyCollector()
        fresh_registry.register(collector)
        assert fresh_registry.get("shopify") is collector

    def test_duplicate_registration_raises(self, fresh_registry: CollectorRegistry) -> None:
        fresh_registry.register(ShopifyCollector())
        with pytest.raises(PluginError, match="already registered"):
            fresh_registry.register(ShopifyCollector())

    def test_get_missing_raises(self, fresh_registry: CollectorRegistry) -> None:
        with pytest.raises(PluginError, match="No collector registered"):
            fresh_registry.get("nonexistent")

    def test_all_returns_all(self, fresh_registry: CollectorRegistry) -> None:
        fresh_registry.register(ShopifyCollector())
        fresh_registry.register(GA4Collector())
        assert len(fresh_registry.all()) == 2

    def test_for_store_filters(self, fresh_registry: CollectorRegistry) -> None:
        fresh_registry.register(ShopifyCollector())
        fresh_registry.register(GA4Collector())
        fresh_registry.register(GTMCollector())
        result = fresh_registry.for_store(["shopify", "ga4"])
        ids = [c.plugin_id for c in result]
        assert "shopify" in ids
        assert "ga4" in ids
        assert "gtm" not in ids

    def test_len(self, fresh_registry: CollectorRegistry) -> None:
        fresh_registry.register(RechargeCollector())
        assert len(fresh_registry) == 1


# ─── Collector interface tests ────────────────────────────────────────────────

def _make_ctx(dry_run: bool = False) -> CollectionContext:
    return CollectionContext(
        store_id="test-store",
        shopify_domain="test-store.myshopify.com",
        date_from="2024-01-01",
        date_to="2024-01-31",
        audit_run_id=uuid4(),
        dry_run=dry_run,
    )


@pytest.mark.asyncio
async def test_shopify_collector_health_check() -> None:
    result = await ShopifyCollector().health_check("test-store")
    assert result.plugin_id == "shopify"
    assert result.status == HealthStatus.UNKNOWN


@pytest.mark.asyncio
async def test_ga4_collector_returns_skipped() -> None:
    result = await GA4Collector().collect(_make_ctx())
    assert result.status == CollectionStatus.SKIPPED
    assert result.plugin_id == "ga4"


@pytest.mark.asyncio
async def test_gtm_collector_requires_browser() -> None:
    assert GTMCollector().requires_browser is True


@pytest.mark.asyncio
async def test_google_ads_collector_returns_skipped() -> None:
    result = await GoogleAdsCollector().collect(_make_ctx())
    assert result.status == CollectionStatus.SKIPPED


@pytest.mark.asyncio
async def test_recharge_collector_returns_skipped() -> None:
    result = await RechargeCollector().collect(_make_ctx())
    assert result.status == CollectionStatus.SKIPPED
    assert result.error is not None    # stub populates error message


# ─── register_all smoke test ──────────────────────────────────────────────────

def test_register_all_populates_registry() -> None:
    from shopify_auditor.collectors.registry import CollectorRegistry
    from shopify_auditor.collectors import register_all

    r = CollectorRegistry()
    # Temporarily replace module-level registry to avoid duplicate errors
    import shopify_auditor.collectors as collectors_pkg
    original = collectors_pkg.registry
    collectors_pkg.registry = r

    try:
        register_all()
        assert "shopify" in r.plugin_ids()
        assert "ga4" in r.plugin_ids()
        assert "gtm" in r.plugin_ids()
        assert "google_ads" in r.plugin_ids()
        assert "recharge" in r.plugin_ids()
    finally:
        collectors_pkg.registry = original
