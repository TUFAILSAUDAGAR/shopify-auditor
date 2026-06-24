from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import yaml
from loguru import logger

from shopify_auditor.config.models import GlobalConfig, StoreConfig
from shopify_auditor.config.paths import global_config_file, workspace_config_file
from shopify_auditor.utils.errors import ConfigurationError, WorkspaceNotInitializedError


class ConfigManager:
    """
    Manages the three-layer configuration stack and exposes credential access.

    Loading order (each layer overrides the previous)::

        Layer 1  ~/.config/shopify-auditor/config.yaml   — global defaults
        Layer 2  .audit/config.yaml                      — workspace overrides
        Layer 3  AUDIT_* environment variables            — CI/CD injection

    ``.env`` files are loaded by ``EnvLoader.load_dotenv()`` before this class
    is used (called from ``cli/app.py:main()``).

    Usage::

        manager = ConfigManager(workspace=Path("."))
        config  = manager.load()
        store   = manager.resolve_store("concret")
        creds   = manager.credentials.get_shopify("concret")
    """

    def __init__(self, workspace: Path | None = None) -> None:
        self._workspace = workspace
        self._config: GlobalConfig | None = None

    # ─── Credential access ────────────────────────────────────────────────────

    @property
    def credentials(self):  # noqa: ANN201 — avoid circular import at module level
        """
        Return a ``CredentialManager`` instance for resolving secrets.

        Credentials are resolved in order: OS keychain → environment variable.
        """
        from shopify_auditor.config.credentials import CredentialManager

        return CredentialManager()

    # ─── Config loading ───────────────────────────────────────────────────────

    def load(self) -> GlobalConfig:
        """
        Return the merged ``GlobalConfig`` (cached after the first call).

        Call ``invalidate()`` to force a reload (e.g. after saving).
        """
        if self._config is not None:
            return self._config

        config = GlobalConfig()

        # Layer 1: global config file
        g_path = global_config_file()
        if g_path.exists():
            config = self._load_and_merge(config, g_path)
            logger.debug(f"Loaded global config: {g_path}")

        # Layer 2: workspace-local override
        w_path = workspace_config_file(self._workspace)
        if w_path.exists():
            config = self._load_and_merge(config, w_path)
            logger.debug(f"Loaded workspace config: {w_path}")

        # Layer 3: environment variable overrides
        config = self._apply_env_overrides(config)

        self._config = config
        return self._config

    def save(self, config: GlobalConfig, *, global_scope: bool = True) -> None:
        """Persist *config* to disk and invalidate the in-memory cache."""
        target = global_config_file() if global_scope else workspace_config_file(self._workspace)
        target.parent.mkdir(parents=True, exist_ok=True)

        data = self._to_yaml_dict(config)

        with target.open("w", encoding="utf-8") as fh:
            yaml.safe_dump(data, fh, default_flow_style=False, sort_keys=True)

        logger.debug(f"Saved config: {target}")
        self.invalidate()

    def invalidate(self) -> None:
        """Clear the cached config, forcing a reload on next ``load()``."""
        self._config = None

    # ─── Store resolution ─────────────────────────────────────────────────────

    def get_store(self, store_id: str) -> StoreConfig:
        """
        Retrieve a store by ID.

        Raises:
            WorkspaceNotInitializedError: if no config file has been created.
            ConfigurationError: if *store_id* is not found.
        """
        config = self.load()

        if not global_config_file().exists():
            raise WorkspaceNotInitializedError(
                "No global config found.  Run `audit init` first."
            )

        store = config.stores.get(store_id)
        if store is None:
            available = ", ".join(config.stores) or "<none>"
            raise ConfigurationError(
                f"Store '{store_id}' not found in config.",
                hint=(
                    f"Available stores: {available}.  "
                    "Run `audit configure` to add one."
                ),
            )
        return store

    def resolve_store(self, store_id: str | None) -> StoreConfig:
        """
        Resolve the target store.

        Uses *store_id* if provided, otherwise falls back to
        ``default_store`` from the merged config.

        Raises:
            ConfigurationError: if no store can be resolved.
        """
        config = self.load()
        resolved = store_id or config.default_store

        if resolved is None:
            raise ConfigurationError(
                "No store specified and no default_store configured.",
                hint="Pass --store <id> or set default_store in your config.",
            )

        return self.get_store(resolved)

    # ─── Private helpers ──────────────────────────────────────────────────────

    def _load_and_merge(self, base: GlobalConfig, path: Path) -> GlobalConfig:
        """Load a YAML file and deep-merge it onto *base*."""
        try:
            with path.open(encoding="utf-8") as fh:
                data: dict[str, Any] = yaml.safe_load(fh) or {}
        except yaml.YAMLError as exc:
            raise ConfigurationError(f"YAML parse error in {path}: {exc}") from exc

        return self._deep_merge_config(base, data)

    def _deep_merge_config(
        self,
        base: GlobalConfig,
        override: dict[str, Any],
    ) -> GlobalConfig:
        """
        Deep-merge *override* dict onto *base* ``GlobalConfig``.

        Top-level scalar fields are replaced; ``stores`` and ``collectors``
        dicts are merged at the store/collector level so that an override
        file can update *one* store without erasing the others.
        """
        base_dict = base.model_dump(exclude_none=True)

        # Merge top-level scalars
        for key in ("version", "default_store", "default_date_range_days"):
            if key in override:
                base_dict[key] = override[key]

        # Deep-merge stores: each store entry is merged individually
        if "stores" in override:
            merged_stores: dict[str, Any] = dict(base_dict.get("stores", {}))
            for store_id, store_data in (override["stores"] or {}).items():
                if store_id in merged_stores and store_data:
                    merged_stores[store_id] = _deep_merge(
                        merged_stores[store_id], store_data
                    )
                else:
                    # New store: inject store_id and accept as-is
                    entry = dict(store_data or {})
                    entry.setdefault("store_id", store_id)
                    entry.setdefault("display_name", store_id)
                    merged_stores[store_id] = entry
            base_dict["stores"] = merged_stores

        # Merge collectors at the collector level
        if "collectors" in override:
            merged_cols: dict[str, Any] = dict(base_dict.get("collectors", {}))
            for col_id, col_data in (override["collectors"] or {}).items():
                if col_id in merged_cols and col_data:
                    merged_cols[col_id] = _deep_merge(merged_cols[col_id], col_data)
                else:
                    merged_cols[col_id] = col_data or {}
            base_dict["collectors"] = merged_cols

        # Inject store_id into each store entry from its dict key
        for sid, sdata in base_dict.get("stores", {}).items():
            if isinstance(sdata, dict):
                sdata.setdefault("store_id", sid)
                sdata.setdefault("display_name", sid)

        try:
            return GlobalConfig(**base_dict)
        except ValueError as exc:
            raise ConfigurationError(f"Invalid config structure: {exc}") from exc

    def _apply_env_overrides(self, config: GlobalConfig) -> GlobalConfig:
        """Layer 3: apply non-secret config values from AUDIT_* env vars."""
        from shopify_auditor.config.env_loader import EnvOverrideLoader

        loader = EnvOverrideLoader()

        # Global overrides
        global_overrides = loader.get_global_overrides()
        if not global_overrides and not config.stores:
            return config

        base_dict = config.model_dump(exclude_none=True)

        for key, value in global_overrides.items():
            base_dict[key] = value

        # Per-store overrides
        for store_id in list(base_dict.get("stores", {}).keys()):
            store_overrides = loader.get_store_overrides(store_id)
            if store_overrides:
                store_data = base_dict["stores"][store_id]
                if isinstance(store_data, dict):
                    base_dict["stores"][store_id] = loader.apply_to_store(
                        store_id, store_data
                    )
                    logger.debug(
                        f"Applied env overrides for store '{store_id}': "
                        f"{list(store_overrides.keys())}"
                    )

        try:
            return GlobalConfig(**base_dict)
        except ValueError as exc:
            raise ConfigurationError(f"Env-var config override is invalid: {exc}") from exc

    @staticmethod
    def _to_yaml_dict(config: GlobalConfig) -> dict[str, Any]:
        """
        Serialise *config* to a plain dict suitable for ``yaml.safe_dump``.

        The ``store_id`` field is redundant in YAML (it is the dict key) so
        it is removed from each store's serialised representation.
        """
        data = config.model_dump(exclude_none=True)

        # Remove the redundant store_id from each store entry
        for store_data in data.get("stores", {}).values():
            if isinstance(store_data, dict):
                store_data.pop("store_id", None)

        return data


# ─── Utility: recursive dict deep-merge ──────────────────────────────────────


def _deep_merge(base: Any, override: Any) -> Any:
    """
    Recursively merge *override* into *base*.

    - If both values are dicts, merge at each key.
    - Otherwise, *override* wins.
    """
    if isinstance(base, dict) and isinstance(override, dict):
        result = copy.deepcopy(base)
        for key, val in override.items():
            result[key] = _deep_merge(result.get(key), val)
        return result
    return copy.deepcopy(override) if override is not None else base

