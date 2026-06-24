from __future__ import annotations

import pytest

from shopify_auditor.config.models import GlobalConfig, StoreConfig
from shopify_auditor.config.source_configs import GA4SourceConfig, ShopifySourceConfig
from shopify_auditor.collectors.registry import CollectorRegistry


# ─── Config fixtures ──────────────────────────────────────────────────────────

@pytest.fixture
def sample_store() -> StoreConfig:
    return StoreConfig(
        store_id="test-store",
        display_name="Test Store",
        enabled_collectors=["shopify", "ga4", "gtm", "google_ads", "recharge"],
        shopify=ShopifySourceConfig(domain="test-store.myshopify.com"),
        ga4=GA4SourceConfig(property_id="123456789"),
    )


@pytest.fixture
def sample_config(sample_store: StoreConfig) -> GlobalConfig:
    return GlobalConfig(
        default_store="test-store",
        stores={"test-store": sample_store},
    )


# ─── Registry fixture (isolated from module singleton) ───────────────────────

@pytest.fixture
def fresh_registry() -> CollectorRegistry:
    """Return a clean registry instance with no pre-registered collectors."""
    return CollectorRegistry()
