from __future__ import annotations

import pytest

from shopify_auditor.config.source_configs import (
    GA4SourceConfig,
    GoogleAdsSourceConfig,
    GTMSourceConfig,
    RechargeSourceConfig,
    ShopifySourceConfig,
)


class TestShopifySourceConfig:
    def test_bare_domain(self) -> None:
        s = ShopifySourceConfig(domain="my-store.myshopify.com")
        assert s.domain == "my-store.myshopify.com"

    def test_strips_https_scheme(self) -> None:
        s = ShopifySourceConfig(domain="https://my-store.myshopify.com")
        assert s.domain == "my-store.myshopify.com"

    def test_strips_http_scheme(self) -> None:
        s = ShopifySourceConfig(domain="http://my-store.myshopify.com/")
        assert s.domain == "my-store.myshopify.com"

    def test_strips_whitespace(self) -> None:
        s = ShopifySourceConfig(domain="  my-store.myshopify.com  ")
        assert s.domain == "my-store.myshopify.com"

    def test_strips_trailing_slash(self) -> None:
        s = ShopifySourceConfig(domain="https://my-store.myshopify.com/")
        assert s.domain == "my-store.myshopify.com"

    def test_default_api_version(self) -> None:
        s = ShopifySourceConfig(domain="x.myshopify.com")
        assert s.api_version == "2024-10"

    def test_default_rate_limit(self) -> None:
        s = ShopifySourceConfig(domain="x.myshopify.com")
        assert s.rate_limit_per_second == 2

    def test_default_scopes_present(self) -> None:
        s = ShopifySourceConfig(domain="x.myshopify.com")
        assert "read_orders" in s.scopes


class TestGA4SourceConfig:
    def test_required_property_id(self) -> None:
        g = GA4SourceConfig(property_id="123456789")
        assert g.property_id == "123456789"

    def test_optional_fields_default_none(self) -> None:
        g = GA4SourceConfig(property_id="123")
        assert g.measurement_id is None
        assert g.service_account_path is None

    def test_default_timezone(self) -> None:
        g = GA4SourceConfig(property_id="123")
        assert g.timezone == "UTC"


class TestGTMSourceConfig:
    def test_required_fields(self) -> None:
        g = GTMSourceConfig(account_id="123", container_id="GTM-XXXXX")
        assert g.account_id == "123"
        assert g.container_id == "GTM-XXXXX"

    def test_default_workspace_id(self) -> None:
        g = GTMSourceConfig(account_id="123", container_id="GTM-X")
        assert g.workspace_id == "1"


class TestGoogleAdsSourceConfig:
    def test_required_customer_id(self) -> None:
        g = GoogleAdsSourceConfig(customer_id="123-456-7890")
        assert g.customer_id == "123-456-7890"

    def test_optional_login_customer_id(self) -> None:
        g = GoogleAdsSourceConfig(customer_id="123")
        assert g.login_customer_id is None


class TestRechargeSourceConfig:
    def test_defaults(self) -> None:
        r = RechargeSourceConfig()
        assert r.enabled is True
        assert r.api_version == "2021-11"

    def test_can_disable(self) -> None:
        r = RechargeSourceConfig(enabled=False)
        assert r.enabled is False
