from __future__ import annotations

from loguru import logger

from shopify_auditor.collectors.base import ICollector
from shopify_auditor.utils.errors import PluginError


class CollectorRegistry:
    """
    Central registry for all data-source collectors.

    Built-in collectors are registered at startup via ``register_all()``.
    Third-party collectors can add themselves using Python entry-points
    under the group ``"shopify_auditor.collectors"``.

    Usage:
        from shopify_auditor.collectors import registry

        collectors = registry.for_store(store_config.enabled_collectors)
    """

    def __init__(self) -> None:
        self._collectors: dict[str, ICollector] = {}

    def register(self, collector: ICollector) -> None:
        """
        Register a collector instance.

        Raises:
            PluginError: if a collector with the same ``plugin_id`` is already registered.
        """
        if collector.plugin_id in self._collectors:
            raise PluginError(
                f"Collector already registered: '{collector.plugin_id}'.",
                hint="Each collector must have a unique plugin_id.",
            )
        self._collectors[collector.plugin_id] = collector
        logger.debug(f"Registered collector: {collector.plugin_id} ({collector.display_name})")

    def get(self, plugin_id: str) -> ICollector:
        """
        Retrieve a collector by plugin_id.

        Raises:
            PluginError: if no collector is registered for the given id.
        """
        collector = self._collectors.get(plugin_id)
        if collector is None:
            available = ", ".join(self._collectors) or "<none>"
            raise PluginError(
                f"No collector registered for: '{plugin_id}'.",
                hint=f"Available collectors: {available}.",
            )
        return collector

    def all(self) -> list[ICollector]:
        """Return all registered collectors."""
        return list(self._collectors.values())

    def for_store(self, enabled_ids: list[str]) -> list[ICollector]:
        """Return only collectors whose plugin_id appears in ``enabled_ids``."""
        return [self._collectors[cid] for cid in enabled_ids if cid in self._collectors]

    def plugin_ids(self) -> list[str]:
        return list(self._collectors.keys())

    def __len__(self) -> int:
        return len(self._collectors)


# ─── Module-level singleton ───────────────────────────────────────────────────

registry = CollectorRegistry()
