from __future__ import annotations

import os
from pathlib import Path

from loguru import logger


# ─── .env file loader ─────────────────────────────────────────────────────────


def load_dotenv(
    workspace: Path | None = None,
    *,
    override: bool = False,
) -> dict[str, str]:
    """
    Load environment variables from ``.env`` files into ``os.environ``.

    Files are loaded in ascending priority order (later files win):

        1. ``.env``          — base defaults, committed to VCS (no secrets)
        2. ``.env.local``    — local overrides, **git-ignored**, may contain secrets
        3. ``.env.<env>``    — environment-specific  (e.g. ``.env.production``)

    By default, existing ``os.environ`` entries are **not** overwritten.
    Pass ``override=True`` to let the files take precedence.

    Returns a dict of all key-value pairs that were loaded (across all files).
    Entries with no value are skipped.

    Typical ``.env`` (non-secret, safe to commit)::

        # .env
        AUDIT_DEFAULT_DATE_RANGE_DAYS=30
        AUDIT_ENV=development

    Typical ``.env.local`` (secrets, **never commit**)::

        # .env.local
        AUDIT_CONCRET_SHOPIFY_ACCESS_TOKEN=shpat_...
        AUDIT_PHD_SHOPIFY_ACCESS_TOKEN=shpat_...
        AUDIT_CONCRET_GA4_SERVICE_ACCOUNT_JSON=/path/to/key.json
        AUDIT_CONCRET_RECHARGE_API_KEY=sk_...
    """
    from dotenv import dotenv_values

    base = workspace or Path.cwd()
    env_name = os.environ.get("AUDIT_ENV")

    candidates: list[Path] = [
        base / ".env",
        base / ".env.local",
    ]
    if env_name:
        candidates.append(base / f".env.{env_name}")

    merged: dict[str, str] = {}
    for path in candidates:
        if path.exists():
            values = dotenv_values(path)
            new_entries = {k: v for k, v in values.items() if v is not None}
            merged.update(new_entries)
            logger.debug(f"Loaded {len(new_entries)} var(s) from {path}")

    # Apply to os.environ
    applied = 0
    for key, value in merged.items():
        if override or key not in os.environ:
            os.environ[key] = value
            applied += 1

    if applied:
        logger.debug(f"Applied {applied} environment variable(s) from .env files")

    return merged


# ─── Config overrides from environment variables ──────────────────────────────


class EnvOverrideLoader:
    """
    Reads non-secret *config* values from environment variables and returns
    them as a nested dict that can be deep-merged into ``GlobalConfig``.

    This allows CI/CD pipelines to override YAML config without editing files:

    .. code-block:: bash

        export AUDIT_CONCRET_GA4_PROPERTY_ID=123456789
        export AUDIT_CONCRET_SHOPIFY_API_VERSION=2025-01

    Pattern: ``AUDIT_<STORE_ID>_<SOURCE>_<FIELD>`` (uppercase, hyphens → ``_``).

    Only non-secret fields are supported here.  Credentials (tokens, API keys)
    are handled by ``CredentialManager``.
    """

    #: Maps env-var suffix → (source_key_in_StoreConfig, field_name_in_source_model)
    _STORE_CONFIG_KEYS: dict[str, tuple[str, str]] = {
        "SHOPIFY_DOMAIN": ("shopify", "domain"),
        "SHOPIFY_API_VERSION": ("shopify", "api_version"),
        "GA4_PROPERTY_ID": ("ga4", "property_id"),
        "GA4_MEASUREMENT_ID": ("ga4", "measurement_id"),
        "GTM_ACCOUNT_ID": ("gtm", "account_id"),
        "GTM_CONTAINER_ID": ("gtm", "container_id"),
        "GTM_WORKSPACE_ID": ("gtm", "workspace_id"),
        "GOOGLE_ADS_CUSTOMER_ID": ("google_ads", "customer_id"),
        "GOOGLE_ADS_LOGIN_CUSTOMER_ID": ("google_ads", "login_customer_id"),
    }

    #: Maps env-var name → GlobalConfig top-level field name
    _GLOBAL_CONFIG_KEYS: dict[str, str] = {
        "AUDIT_DEFAULT_STORE": "default_store",
        "AUDIT_DEFAULT_DATE_RANGE_DAYS": "default_date_range_days",
    }

    def get_global_overrides(self) -> dict[str, object]:
        """Return any env-var overrides for top-level ``GlobalConfig`` fields."""
        overrides: dict[str, object] = {}
        for env_key, field_name in self._GLOBAL_CONFIG_KEYS.items():
            value = os.environ.get(env_key)
            if value is not None:
                overrides[field_name] = value
        return overrides

    def get_store_overrides(self, store_id: str) -> dict[str, dict[str, object]]:
        """
        Return nested ``{source: {field: value}}`` env-var overrides for the
        given store.  Only keys that are actually set in the environment are
        included.
        """
        prefix = (
            "AUDIT_"
            + store_id.upper().replace("-", "_").replace(" ", "_")
            + "_"
        )
        overrides: dict[str, dict[str, object]] = {}

        for suffix, (source, field) in self._STORE_CONFIG_KEYS.items():
            env_key = prefix + suffix
            value = os.environ.get(env_key)
            if value is not None:
                if source not in overrides:
                    overrides[source] = {}
                overrides[source][field] = value

        return overrides

    def apply_to_store(
        self,
        store_id: str,
        store_data: dict[str, object],
    ) -> dict[str, object]:
        """
        Merge env-var overrides into *store_data* (a raw dict representation
        of ``StoreConfig``) and return the merged dict.
        """
        import copy

        result = copy.deepcopy(store_data)
        env_overrides = self.get_store_overrides(store_id)

        for source, fields in env_overrides.items():
            existing = result.get(source) or {}
            if isinstance(existing, dict):
                existing.update(fields)
            else:
                existing = fields  # type: ignore[assignment]
            result[source] = existing

        return result
