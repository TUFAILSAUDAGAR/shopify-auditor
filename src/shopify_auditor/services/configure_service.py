from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from shopify_auditor.config.manager import ConfigManager
from shopify_auditor.config.models import GlobalConfig, StoreConfig
from shopify_auditor.utils.errors import ConfigurationError


@dataclass
class StoreUpsertResult:
    store_id: str
    action: Literal["created", "updated"]


def get_config(workspace: Path | None = None) -> GlobalConfig:
    """Load the merged GlobalConfig (global layer → workspace layer)."""
    return ConfigManager(workspace).load()


def list_stores(workspace: Path | None = None) -> list[StoreConfig]:
    """Return all configured stores in insertion order."""
    return list(get_config(workspace).stores.values())


def upsert_store(
    store_cfg: StoreConfig,
    workspace: Path | None = None,
    *,
    global_scope: bool = True,
) -> StoreUpsertResult:
    """
    Add or update a store in the config file.

    If no ``default_store`` is set, the first store added becomes the default.
    """
    manager = ConfigManager(workspace)
    config = manager.load()

    action: Literal["created", "updated"] = (
        "updated" if store_cfg.store_id in config.stores else "created"
    )
    config.stores[store_cfg.store_id] = store_cfg

    if config.default_store is None:
        config.default_store = store_cfg.store_id

    manager.save(config, global_scope=global_scope)
    return StoreUpsertResult(store_id=store_cfg.store_id, action=action)


def delete_store(store_id: str, workspace: Path | None = None) -> None:
    """
    Remove a store from config.

    Raises:
        ConfigurationError: if the store_id is not found.
    """
    manager = ConfigManager(workspace)
    config = manager.load()

    if store_id not in config.stores:
        available = ", ".join(config.stores) or "<none>"
        raise ConfigurationError(
            f"Store '{store_id}' not found.",
            hint=f"Available stores: {available}.",
        )

    del config.stores[store_id]

    if config.default_store == store_id:
        config.default_store = next(iter(config.stores), None)

    manager.save(config, global_scope=True)
