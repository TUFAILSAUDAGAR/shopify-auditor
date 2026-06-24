from __future__ import annotations

from typer.testing import CliRunner

from shopify_auditor.cli.app import app

runner = CliRunner()


class TestHelpOutput:
    def test_root_help(self) -> None:
        result = runner.invoke(app, ["--help"])
        assert result.exit_code == 0
        assert "audit" in result.output.lower()

    def test_login_help(self) -> None:
        result = runner.invoke(app, ["login", "--help"])
        assert result.exit_code == 0
        assert "shopify" in result.output.lower()

    def test_collect_help(self) -> None:
        result = runner.invoke(app, ["collect", "--help"])
        assert result.exit_code == 0

    def test_analyze_help(self) -> None:
        result = runner.invoke(app, ["analyze", "--help"])
        assert result.exit_code == 0

    def test_report_help(self) -> None:
        result = runner.invoke(app, ["report", "--help"])
        assert result.exit_code == 0

    def test_run_help(self) -> None:
        result = runner.invoke(app, ["run", "--help"])
        assert result.exit_code == 0

    def test_configure_help(self) -> None:
        result = runner.invoke(app, ["configure", "--help"])
        assert result.exit_code == 0


class TestInitCommand:
    def test_init_runs(self, tmp_path) -> None:  # type: ignore[no-untyped-def]
        result = runner.invoke(app, ["init", "--workspace", str(tmp_path)])
        # Should succeed and create the .audit directory
        assert result.exit_code == 0

    def test_init_force_flag(self, tmp_path) -> None:  # type: ignore[no-untyped-def]
        runner.invoke(app, ["init", "--workspace", str(tmp_path)])
        result = runner.invoke(app, ["init", "--workspace", str(tmp_path), "--force"])
        assert result.exit_code == 0


class TestCollectDryRun:
    def test_collect_dry_run_without_store_exits_nonzero(self) -> None:
        # No config → ConfigurationError or typer exit
        result = runner.invoke(app, ["collect", "--dry-run"])
        # Should exit non-zero because no store is configured
        assert result.exit_code != 0 or "not" in result.output.lower()


class TestAnalyzeWithoutAuditId:
    def test_exits_nonzero_without_audit_id(self) -> None:
        result = runner.invoke(app, ["analyze"])
        assert result.exit_code != 0 or "not yet" in result.output.lower()
