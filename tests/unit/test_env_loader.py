from __future__ import annotations

import os
from pathlib import Path
from textwrap import dedent

import pytest

from shopify_auditor.config.env_loader import EnvOverrideLoader, load_dotenv


class TestLoadDotenv:
    def test_loads_base_env(self, tmp_path: Path) -> None:
        env_file = tmp_path / ".env"
        env_file.write_text("AUDIT_DEFAULT_STORE=concret\n", encoding="utf-8")

        loaded = load_dotenv(tmp_path)

        assert loaded.get("AUDIT_DEFAULT_STORE") == "concret"
        assert os.environ.get("AUDIT_DEFAULT_STORE") == "concret"

    def test_env_local_overrides_base(self, tmp_path: Path) -> None:
        (tmp_path / ".env").write_text("MY_VAR=base\n", encoding="utf-8")
        (tmp_path / ".env.local").write_text("MY_VAR=local\n", encoding="utf-8")

        loaded = load_dotenv(tmp_path, override=True)

        assert loaded["MY_VAR"] == "local"
        assert os.environ["MY_VAR"] == "local"

    def test_does_not_override_existing_env_by_default(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("KEEP_ME", "original")
        (tmp_path / ".env").write_text("KEEP_ME=overwritten\n", encoding="utf-8")

        load_dotenv(tmp_path)

        assert os.environ["KEEP_ME"] == "original"

    def test_missing_files_are_ignored(self, tmp_path: Path) -> None:
        # No .env files exist → should return empty dict without error
        loaded = load_dotenv(tmp_path)
        assert loaded == {}

    def test_returns_merged_dict(self, tmp_path: Path) -> None:
        (tmp_path / ".env").write_text("A=1\nB=2\n", encoding="utf-8")
        (tmp_path / ".env.local").write_text("B=20\nC=3\n", encoding="utf-8")

        loaded = load_dotenv(tmp_path, override=True)

        assert loaded["A"] == "1"
        assert loaded["B"] == "20"
        assert loaded["C"] == "3"

    def test_audit_env_specific_file(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("AUDIT_ENV", "staging")
        (tmp_path / ".env.staging").write_text("STAGING_ONLY=yes\n", encoding="utf-8")

        loaded = load_dotenv(tmp_path, override=True)

        assert loaded.get("STAGING_ONLY") == "yes"


class TestEnvOverrideLoader:
    def test_get_global_overrides_empty(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("AUDIT_DEFAULT_STORE", raising=False)
        monkeypatch.delenv("AUDIT_DEFAULT_DATE_RANGE_DAYS", raising=False)
        loader = EnvOverrideLoader()
        assert loader.get_global_overrides() == {}

    def test_get_global_overrides(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("AUDIT_DEFAULT_STORE", "phd")
        loader = EnvOverrideLoader()
        overrides = loader.get_global_overrides()
        assert overrides["default_store"] == "phd"

    def test_get_store_overrides_empty(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("AUDIT_CONCRET_GA4_PROPERTY_ID", raising=False)
        loader = EnvOverrideLoader()
        assert loader.get_store_overrides("concret") == {}

    def test_get_store_overrides_ga4_property(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("AUDIT_CONCRET_GA4_PROPERTY_ID", "999888777")
        loader = EnvOverrideLoader()
        overrides = loader.get_store_overrides("concret")
        assert overrides == {"ga4": {"property_id": "999888777"}}

    def test_store_id_with_hyphen(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("AUDIT_MY_STORE_SHOPIFY_DOMAIN", "my-store.myshopify.com")
        loader = EnvOverrideLoader()
        overrides = loader.get_store_overrides("my-store")
        assert overrides == {"shopify": {"domain": "my-store.myshopify.com"}}

    def test_apply_to_store_merges_nested(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("AUDIT_CONCRET_GA4_PROPERTY_ID", "111222333")
        loader = EnvOverrideLoader()
        store_data = {
            "store_id": "concret",
            "display_name": "CON-CRET",
            "ga4": {"property_id": "000000000", "timezone": "UTC"},
        }
        result = loader.apply_to_store("concret", store_data)
        assert result["ga4"]["property_id"] == "111222333"
        assert result["ga4"]["timezone"] == "UTC"  # preserved

    def test_apply_to_store_no_overrides_unchanged(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("AUDIT_CONCRET_GA4_PROPERTY_ID", raising=False)
        loader = EnvOverrideLoader()
        store_data = {"store_id": "concret", "display_name": "CON-CRET"}
        result = loader.apply_to_store("concret", store_data)
        assert result == store_data
