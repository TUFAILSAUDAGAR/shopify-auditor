from __future__ import annotations

import pytest

from shopify_auditor.config.credentials import (
    CredentialManager,
    CredentialSource,
    GA4Credentials,
    GoogleAdsCredentials,
    GTMCredentials,
    RechargeCredentials,
    ShopifyCredentials,
    SOURCE_CREDENTIAL_TYPES,
    SOURCE_REQUIRED_CREDENTIALS,
)
from shopify_auditor.utils.errors import CredentialNotFoundError


class TestCredentialManagerEnvFallback:
    """Test resolution via environment variable when keychain is empty."""

    @pytest.fixture
    def manager(self) -> CredentialManager:
        return CredentialManager()

    def test_shopify_from_env(
        self, manager: CredentialManager, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv(
            "AUDIT_CONCRET_SHOPIFY_ACCESS_TOKEN", "shpat_test_token"
        )
        creds = manager.get_shopify("concret")
        assert isinstance(creds, ShopifyCredentials)
        assert creds.access_token.value == "shpat_test_token"
        assert creds.access_token.source == CredentialSource.ENV_VAR

    def test_shopify_raises_when_missing(
        self, manager: CredentialManager, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("AUDIT_CONCRET_SHOPIFY_ACCESS_TOKEN", raising=False)
        with pytest.raises(CredentialNotFoundError):
            manager.get_shopify("concret")

    def test_recharge_from_env(
        self, manager: CredentialManager, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("AUDIT_CONCRET_RECHARGE_API_KEY", "sk_recharge")
        creds = manager.get_recharge("concret")
        assert isinstance(creds, RechargeCredentials)
        assert creds.api_key.value == "sk_recharge"

    def test_google_ads_optional_fields(
        self, manager: CredentialManager, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv(
            "AUDIT_CONCRET_GOOGLE_ADS_DEVELOPER_TOKEN", "dev_token"
        )
        creds = manager.get_google_ads("concret")
        assert isinstance(creds, GoogleAdsCredentials)
        assert creds.developer_token.value == "dev_token"
        assert creds.client_id is None

    def test_ga4_all_optional(
        self, manager: CredentialManager, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("AUDIT_CONCRET_GA4_SERVICE_ACCOUNT_JSON", raising=False)
        monkeypatch.delenv("AUDIT_CONCRET_GA4_OAUTH_REFRESH_TOKEN", raising=False)
        creds = manager.get_ga4("concret")
        assert isinstance(creds, GA4Credentials)
        assert creds.service_account_json is None
        assert creds.oauth_refresh_token is None

    def test_gtm_service_account_from_env(
        self, manager: CredentialManager, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv(
            "AUDIT_CONCRET_GTM_SERVICE_ACCOUNT_JSON", "/path/to/key.json"
        )
        creds = manager.get_gtm("concret")
        assert isinstance(creds, GTMCredentials)
        assert creds.service_account_json is not None
        assert creds.service_account_json.value == "/path/to/key.json"


class TestCredentialManagerStatus:
    @pytest.fixture
    def manager(self) -> CredentialManager:
        return CredentialManager()

    def test_status_returns_dict(
        self, manager: CredentialManager, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv(
            "AUDIT_CONCRET_SHOPIFY_ACCESS_TOKEN", "shpat_test"
        )
        status = manager.status("concret", "shopify")
        assert isinstance(status, dict)
        assert status.get("access_token") is True

    def test_is_configured_true(
        self, manager: CredentialManager, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv(
            "AUDIT_CONCRET_SHOPIFY_ACCESS_TOKEN", "shpat_test"
        )
        assert manager.is_configured("concret", "shopify") is True

    def test_is_configured_false(
        self, manager: CredentialManager, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("AUDIT_CONCRET_SHOPIFY_ACCESS_TOKEN", raising=False)
        assert manager.is_configured("concret", "shopify") is False


class TestEnvVarNaming:
    def test_env_var_name_simple(self) -> None:
        name = CredentialManager.env_var_name("concret", "shopify", "access_token")
        assert name == "AUDIT_CONCRET_SHOPIFY_ACCESS_TOKEN"

    def test_env_var_name_hyphenated_store(self) -> None:
        name = CredentialManager.env_var_name("my-store", "shopify", "access_token")
        assert name == "AUDIT_MY_STORE_SHOPIFY_ACCESS_TOKEN"

    def test_env_var_name_google_ads(self) -> None:
        name = CredentialManager.env_var_name("concret", "google_ads", "developer_token")
        assert name == "AUDIT_CONCRET_GOOGLE_ADS_DEVELOPER_TOKEN"


class TestSourceCredentialMaps:
    def test_required_shopify(self) -> None:
        assert "access_token" in SOURCE_REQUIRED_CREDENTIALS["shopify"]

    def test_required_recharge(self) -> None:
        assert "api_key" in SOURCE_REQUIRED_CREDENTIALS["recharge"]

    def test_required_google_ads(self) -> None:
        assert "developer_token" in SOURCE_REQUIRED_CREDENTIALS["google_ads"]

    def test_all_sources_have_types(self) -> None:
        for source in ("shopify", "ga4", "gtm", "google_ads", "recharge"):
            assert source in SOURCE_CREDENTIAL_TYPES
            assert len(SOURCE_CREDENTIAL_TYPES[source]) > 0
