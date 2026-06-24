from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from shopify_auditor.config.source_configs import (
    GA4SourceConfig,
    GoogleAdsSourceConfig,
    GTMSourceConfig,
    RechargeSourceConfig,
    ShopifySourceConfig,
)

# Re-export source configs so existing imports from config.models still resolve.
# Deprecated aliases — prefer importing from config.source_configs directly.
GA4Config = GA4SourceConfig
GTMConfig = GTMSourceConfig
GoogleAdsConfig = GoogleAdsSourceConfig
RechargeConfig = RechargeSourceConfig


# ─── Per-store config ─────────────────────────────────────────────────────────


class StoreConfig(BaseModel):
    """
    Complete non-secret configuration for a single Shopify store.

    Each data source (shopify, ga4, gtm, google_ads, recharge) is represented
    by a typed sub-model.  Credentials (tokens, API keys) are **never** stored
    here — they live in the OS keychain or environment variables, and are
    resolved at runtime by ``CredentialManager``.

    Example YAML representation::

        stores:
          concret:
            display_name: "CON-CRET"
            shopify:
              domain: concret.myshopify.com
              api_version: "2024-10"
            ga4:
              property_id: "123456789"
            gtm:
              account_id: "123456"
              container_id: GTM-XXXXX
            google_ads:
              customer_id: "123-456-7890"
            recharge:
              enabled: true
    """

    store_id: str                               # populated from the dict key on load
    display_name: str
    enabled_collectors: list[str] = Field(
        default_factory=lambda: ["shopify", "ga4", "gtm", "google_ads", "recharge"]
    )

    shopify: ShopifySourceConfig | None = None
    ga4: GA4SourceConfig | None = None
    gtm: GTMSourceConfig | None = None
    google_ads: GoogleAdsSourceConfig | None = None
    recharge: RechargeSourceConfig = Field(default_factory=RechargeSourceConfig)

    # ── Backward-compatibility properties ─────────────────────────────────────

    @property
    def shopify_domain(self) -> str:
        """Convenience accessor — delegates to ``shopify.domain``."""
        return self.shopify.domain if self.shopify else ""

    @property
    def shopify_api_version(self) -> str:
        """Convenience accessor — delegates to ``shopify.api_version``."""
        return self.shopify.api_version if self.shopify else "2024-10"


# ─── Per-collector runtime tuning ─────────────────────────────────────────────


class CollectorConfig(BaseModel):
    """Runtime tuning for a specific collector (timeouts, retries, etc.)."""

    enabled: bool = True
    timeout_seconds: int = 30
    max_retries: int = 3
    retry_backoff_seconds: float = 1.0
    options: dict[str, Any] = Field(default_factory=dict)


# ─── Global config root ───────────────────────────────────────────────────────


class GlobalConfig(BaseModel):
    """
    Root configuration object.

    Loaded from three layers (later layers win):

        Layer 1  ``~/.config/shopify-auditor/config.yaml``  — global defaults
        Layer 2  ``.audit/config.yaml``                     — workspace overrides
        Layer 3  Environment variables ``AUDIT_*``           — CI/CD injection

    Example ``config.yaml``::

        version: "2"
        default_store: concret

        stores:
          concret:
            display_name: "CON-CRET"
            shopify:
              domain: concret.myshopify.com
            ga4:
              property_id: "123456789"
            gtm:
              account_id: "123456"
              container_id: GTM-XXXXX
            recharge:
              enabled: true

          phd:
            display_name: "pH-D Feminine Health"
            shopify:
              domain: phd.myshopify.com
            ga4:
              property_id: "987654321"
            recharge:
              enabled: true

        collectors:
          shopify:
            timeout_seconds: 30
          ga4:
            timeout_seconds: 60

        default_date_range_days: 30
    """

    version: str = "2"
    default_store: str | None = None
    default_date_range_days: int = 30

    stores: dict[str, StoreConfig] = Field(default_factory=dict)
    collectors: dict[str, CollectorConfig] = Field(default_factory=dict)

