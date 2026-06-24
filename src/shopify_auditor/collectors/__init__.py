from __future__ import annotations

from shopify_auditor.collectors.base import (
    CollectionContext,
    CollectionResult,
    CollectionStatus,
    HealthCheckResult,
    HealthStatus,
    ICollector,
)
from shopify_auditor.collectors.ga4_collector import GA4Collector
from shopify_auditor.collectors.google_ads_collector import GoogleAdsCollector
from shopify_auditor.collectors.gtm_collector import GTMCollector
from shopify_auditor.collectors.recharge_collector import RechargeCollector
from shopify_auditor.collectors.registry import CollectorRegistry, registry
from shopify_auditor.collectors.shopify_collector import ShopifyCollector


def register_all() -> None:
    """
    Register all built-in collectors with the module-level registry.

    Called once at CLI startup (inside ``main()`` in cli/app.py) before
    any command runs.  Importing this module does NOT auto-register —
    explicit call is required to avoid side effects at import time.
    """
    registry.register(ShopifyCollector())
    registry.register(GA4Collector())
    registry.register(GTMCollector())
    registry.register(GoogleAdsCollector())
    registry.register(RechargeCollector())


__all__ = [
    "ICollector",
    "CollectionContext",
    "CollectionResult",
    "CollectionStatus",
    "HealthCheckResult",
    "HealthStatus",
    "CollectorRegistry",
    "registry",
    "register_all",
    "ShopifyCollector",
    "GA4Collector",
    "GTMCollector",
    "GoogleAdsCollector",
    "RechargeCollector",
]
