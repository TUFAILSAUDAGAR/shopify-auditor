from __future__ import annotations

import os
from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING


# ─── Value objects ────────────────────────────────────────────────────────────


class CredentialSource(StrEnum):
    """Where a resolved credential was found."""

    KEYCHAIN = "keychain"
    ENV_VAR = "env_var"


@dataclass(frozen=True)
class ResolvedCredential:
    """
    An individual credential that has been located and read.

    ``value`` is the secret; ``source`` tells you where it came from
    (OS keychain or environment variable); ``key`` is the lookup key used
    (keychain username or env var name).
    """

    value: str
    source: CredentialSource
    key: str


# ─── Per-source credential bundles ───────────────────────────────────────────


@dataclass
class ShopifyCredentials:
    access_token: ResolvedCredential
    webhook_secret: ResolvedCredential | None = None


@dataclass
class GA4Credentials:
    """Exactly one of service_account_json or oauth_refresh_token should be set."""

    service_account_json: ResolvedCredential | None = None
    oauth_refresh_token: ResolvedCredential | None = None
    oauth_client_id: ResolvedCredential | None = None
    oauth_client_secret: ResolvedCredential | None = None


@dataclass
class GTMCredentials:
    service_account_json: ResolvedCredential | None = None


@dataclass
class GoogleAdsCredentials:
    developer_token: ResolvedCredential
    client_id: ResolvedCredential | None = None
    client_secret: ResolvedCredential | None = None
    refresh_token: ResolvedCredential | None = None


@dataclass
class RechargeCredentials:
    api_key: ResolvedCredential


# ─── Known credential types per source ───────────────────────────────────────

#: Declares every credential type that each source may store.
#: Used for health checks and status display.
SOURCE_CREDENTIAL_TYPES: dict[str, list[str]] = {
    "shopify": ["access_token", "webhook_secret"],
    "ga4": [
        "service_account_json",
        "oauth_refresh_token",
        "oauth_client_id",
        "oauth_client_secret",
    ],
    "gtm": ["service_account_json"],
    "google_ads": ["developer_token", "client_id", "client_secret", "refresh_token"],
    "recharge": ["api_key"],
}

#: Which credential types are *required* for each source to function.
SOURCE_REQUIRED_CREDENTIALS: dict[str, list[str]] = {
    "shopify": ["access_token"],
    "ga4": [],                  # either service_account_json OR oauth_refresh_token
    "gtm": [],                  # service_account_json optional for public containers
    "google_ads": ["developer_token"],
    "recharge": ["api_key"],
}


# ─── Credential manager ───────────────────────────────────────────────────────


class CredentialManager:
    """
    Resolves credentials for a (store_id, source) pair.

    Resolution order:
        1. OS keychain  — set via ``audit login <source>``
        2. Environment variable — ``AUDIT_{STORE}_{SOURCE}_{TYPE}``
           (loaded from ``.env`` by ``EnvLoader`` before this class is used)

    Secrets are **never** logged, printed, or serialised to disk.

    Environment variable naming convention::

        AUDIT_<STORE_ID>_<SOURCE>_<CRED_TYPE>

    where each component is upper-cased and hyphens/spaces replaced with ``_``.

    Examples::

        AUDIT_CONCRET_SHOPIFY_ACCESS_TOKEN=shpat_...
        AUDIT_PHD_SHOPIFY_ACCESS_TOKEN=shpat_...
        AUDIT_CONCRET_GA4_SERVICE_ACCOUNT_JSON=/path/to/key.json
        AUDIT_CONCRET_GA4_OAUTH_REFRESH_TOKEN=ya29...
        AUDIT_CONCRET_RECHARGE_API_KEY=sk_...
        AUDIT_CONCRET_GOOGLE_ADS_DEVELOPER_TOKEN=...
    """

    def __init__(self) -> None:
        from shopify_auditor.utils.auth import AuthManager

        self._auth = AuthManager()

    # ─── Public resolution methods ────────────────────────────────────────────

    def get_shopify(self, store_id: str) -> ShopifyCredentials:
        return ShopifyCredentials(
            access_token=self._require(store_id, "shopify", "access_token"),
            webhook_secret=self._optional(store_id, "shopify", "webhook_secret"),
        )

    def get_ga4(self, store_id: str) -> GA4Credentials:
        return GA4Credentials(
            service_account_json=self._optional(store_id, "ga4", "service_account_json"),
            oauth_refresh_token=self._optional(store_id, "ga4", "oauth_refresh_token"),
            oauth_client_id=self._optional(store_id, "ga4", "oauth_client_id"),
            oauth_client_secret=self._optional(store_id, "ga4", "oauth_client_secret"),
        )

    def get_gtm(self, store_id: str) -> GTMCredentials:
        return GTMCredentials(
            service_account_json=self._optional(store_id, "gtm", "service_account_json"),
        )

    def get_google_ads(self, store_id: str) -> GoogleAdsCredentials:
        return GoogleAdsCredentials(
            developer_token=self._require(store_id, "google_ads", "developer_token"),
            client_id=self._optional(store_id, "google_ads", "client_id"),
            client_secret=self._optional(store_id, "google_ads", "client_secret"),
            refresh_token=self._optional(store_id, "google_ads", "refresh_token"),
        )

    def get_recharge(self, store_id: str) -> RechargeCredentials:
        return RechargeCredentials(
            api_key=self._require(store_id, "recharge", "api_key"),
        )

    # ─── Introspection ────────────────────────────────────────────────────────

    def status(self, store_id: str, source: str) -> dict[str, bool]:
        """
        Return ``{cred_type: exists}`` for every known credential type of
        *source* for the given store.  Checks keychain then env var.
        """
        return {
            cred_type: self._resolve(store_id, source, cred_type) is not None
            for cred_type in SOURCE_CREDENTIAL_TYPES.get(source, [])
        }

    def is_configured(self, store_id: str, source: str) -> bool:
        """
        Return True if *all* required credentials for *source* are present
        in the keychain or in environment variables.
        """
        for cred_type in SOURCE_REQUIRED_CREDENTIALS.get(source, []):
            cred = self._resolve(store_id, source, cred_type)
            if cred is None:
                return False
        return True

    # ─── Private helpers ──────────────────────────────────────────────────────

    @staticmethod
    def env_var_name(store_id: str, source: str, cred_type: str) -> str:
        """
        Return the environment variable name for a credential triple.

        Pattern: ``AUDIT_{STORE}_{SOURCE}_{TYPE}`` (all uppercase,
        hyphens and spaces replaced with underscores).
        """
        store_key = store_id.upper().replace("-", "_").replace(" ", "_")
        return f"AUDIT_{store_key}_{source.upper()}_{cred_type.upper()}"

    def _resolve(
        self,
        store_id: str,
        source: str,
        cred_type: str,
    ) -> ResolvedCredential | None:
        """Try keychain then env var; return None if not found anywhere."""
        from shopify_auditor.utils.errors import CredentialNotFoundError

        # 1. OS keychain
        try:
            value = self._auth.retrieve(store_id, source, cred_type)
            return ResolvedCredential(
                value=value,
                source=CredentialSource.KEYCHAIN,
                key=self._auth._build_key(store_id, source, cred_type),
            )
        except CredentialNotFoundError:
            pass

        # 2. Environment variable (shell + .env already loaded into os.environ)
        env_key = self.env_var_name(store_id, source, cred_type)
        env_value = os.environ.get(env_key)
        if env_value:
            return ResolvedCredential(
                value=env_value,
                source=CredentialSource.ENV_VAR,
                key=env_key,
            )

        return None

    def _require(
        self,
        store_id: str,
        source: str,
        cred_type: str,
    ) -> ResolvedCredential:
        """Resolve or raise ``CredentialNotFoundError``."""
        from shopify_auditor.utils.errors import CredentialNotFoundError

        cred = self._resolve(store_id, source, cred_type)
        if cred is None:
            env_key = self.env_var_name(store_id, source, cred_type)
            raise CredentialNotFoundError(
                f"No credential found: store='{store_id}'  source='{source}'  "
                f"type='{cred_type}'.",
                hint=(
                    f"Run:  audit login {source} --store {store_id}\n"
                    f"  or  set environment variable: {env_key}"
                ),
            )
        return cred

    def _optional(
        self,
        store_id: str,
        source: str,
        cred_type: str,
    ) -> ResolvedCredential | None:
        """Resolve or return None (no error)."""
        return self._resolve(store_id, source, cred_type)
