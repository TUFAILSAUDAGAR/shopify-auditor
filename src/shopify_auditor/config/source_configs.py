from __future__ import annotations

from pydantic import BaseModel, Field, field_validator


# ─── Shopify ──────────────────────────────────────────────────────────────────


class ShopifySourceConfig(BaseModel):
    """
    Non-secret configuration for the Shopify Admin API collector.

    Credentials (access token, webhook secret) are stored in the OS keychain
    or resolved from environment variables by ``CredentialManager``.
    """

    domain: str                                 # e.g. "my-store.myshopify.com"
    api_version: str = "2024-10"
    scopes: list[str] = Field(
        default_factory=lambda: [
            "read_orders",
            "read_customers",
            "read_products",
            "read_inventory",
        ]
    )
    rate_limit_per_second: int = 2              # Shopify leaky-bucket: 2 req/s

    @field_validator("domain")
    @classmethod
    def normalise_domain(cls, v: str) -> str:
        """Strip URL scheme and trailing slashes if accidentally included."""
        v = v.strip().rstrip("/")
        for prefix in ("https://", "http://"):
            if v.startswith(prefix):
                v = v[len(prefix):]
        return v


# ─── Google Analytics 4 ───────────────────────────────────────────────────────


class GA4SourceConfig(BaseModel):
    """
    Non-secret configuration for the GA4 Data API collector.

    Credentials (service account JSON path or OAuth2 refresh token) are
    resolved by ``CredentialManager``.
    """

    property_id: str                            # numeric, e.g. "123456789"
    measurement_id: str | None = None           # G-XXXXXXXX for data streams
    service_account_path: str | None = None     # path to service account JSON (non-secret reference)
    date_field: str = "date"                    # GA4 date dimension name
    timezone: str = "UTC"


# ─── Google Tag Manager ───────────────────────────────────────────────────────


class GTMSourceConfig(BaseModel):
    """
    Non-secret configuration for the Google Tag Manager API collector.

    Credentials (service account JSON path) are resolved by
    ``CredentialManager``.
    """

    account_id: str
    container_id: str                           # e.g. "GTM-XXXXX"
    workspace_id: str = "1"
    service_account_path: str | None = None     # non-secret path reference


# ─── Google Ads ───────────────────────────────────────────────────────────────


class GoogleAdsSourceConfig(BaseModel):
    """
    Non-secret configuration for the Google Ads API collector.

    Credentials (developer token, OAuth client/refresh) are resolved by
    ``CredentialManager``.
    """

    customer_id: str                            # e.g. "123-456-7890" or "1234567890"
    login_customer_id: str | None = None        # MCC / manager account if applicable


# ─── Recharge ─────────────────────────────────────────────────────────────────


class RechargeSourceConfig(BaseModel):
    """
    Non-secret configuration for the Recharge Payments API collector.

    Credentials (API key) are resolved by ``CredentialManager``.
    """

    enabled: bool = True
    api_version: str = "2021-11"
