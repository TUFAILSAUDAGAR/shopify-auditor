from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from shopify_auditor.config.manager import ConfigManager
from shopify_auditor.config.models import GlobalConfig, StoreConfig
from shopify_auditor.config.source_configs import GA4SourceConfig, ShopifySourceConfig
from shopify_auditor.utils.errors import ConfigurationError


class TestGlobalConfig:
    def test_defaults(self) -> None:
        config = GlobalConfig()
        assert config.version == "2"
        assert config.stores == {}
        assert config.default_date_range_days == 30
        assert config.default_store is None

    def test_with_store(self, sample_config: GlobalConfig) -> None:
        assert "test-store" in sample_config.stores
        assert sample_config.default_store == "test-store"

    def test_model_dump_roundtrip(self, sample_config: GlobalConfig) -> None:
        dumped = sample_config.model_dump(exclude_none=True)
        restored = GlobalConfig(**dumped)
        assert restored.default_store == sample_config.default_store
        assert "test-store" in restored.stores


class TestStoreConfig:
    def test_creation(self, sample_store: StoreConfig) -> None:
        assert sample_store.store_id == "test-store"
        assert sample_store.shopify_domain == "test-store.myshopify.com"

    def test_default_collectors(self, sample_store: StoreConfig) -> None:
        assert "shopify" in sample_store.enabled_collectors
        assert "ga4" in sample_store.enabled_collectors

    def test_api_version_default(self, sample_store: StoreConfig) -> None:
        assert sample_store.shopify_api_version == "2024-10"

    def test_shopify_source_config(self, sample_store: StoreConfig) -> None:
        assert sample_store.shopify is not None
        assert sample_store.shopify.domain == "test-store.myshopify.com"

    def test_ga4_source_config(self, sample_store: StoreConfig) -> None:
        assert sample_store.ga4 is not None
        assert sample_store.ga4.property_id == "123456789"

    def test_domain_normalisation(self) -> None:
        s = ShopifySourceConfig(domain="  https://my-store.myshopify.com/ ")
        assert s.domain == "my-store.myshopify.com"


class TestConfigManager:
    def test_load_returns_default_when_no_file(self, tmp_path: Path) -> None:
        manager = ConfigManager(workspace=tmp_path)
        # Monkeypatch global_config_file to point nowhere
        import shopify_auditor.config.paths as paths_module
        original = paths_module.global_config_file

        def _missing() -> Path:
            return tmp_path / "nonexistent" / "config.yaml"

        paths_module.global_config_file = _missing  # type: ignore[assignment]
        try:
            config = manager.load()
            assert isinstance(config, GlobalConfig)
        finally:
            paths_module.global_config_file = original

    def test_save_and_reload(self, tmp_path: Path) -> None:
        # Patch the reference used inside config.manager (not the source module)
        import shopify_auditor.config.manager as manager_module

        cfg_file = tmp_path / "config.yaml"
        original = manager_module.global_config_file
        manager_module.global_config_file = lambda: cfg_file  # type: ignore[assignment]

        try:
            manager = ConfigManager(workspace=tmp_path)
            config = GlobalConfig(default_store="acme", default_date_range_days=14)
            manager.save(config, global_scope=True)

            assert cfg_file.exists()
            data = yaml.safe_load(cfg_file.read_text())
            assert data["default_store"] == "acme"
            assert data["default_date_range_days"] == 14
        finally:
            manager_module.global_config_file = original

    def test_resolve_store_raises_when_not_found(self, sample_config: GlobalConfig, tmp_path: Path) -> None:
        import shopify_auditor.config.paths as paths_module

        cfg_file = tmp_path / "config.yaml"
        with cfg_file.open("w") as f:
            yaml.safe_dump(sample_config.model_dump(exclude_none=True), f)

        paths_module.global_config_file = lambda: cfg_file  # type: ignore[assignment]

        try:
            manager = ConfigManager(workspace=tmp_path)
            with pytest.raises(ConfigurationError, match="not found"):
                manager.get_store("nonexistent-store")
        finally:
            import importlib
            import shopify_auditor.config.paths as p
            importlib.reload(p)
