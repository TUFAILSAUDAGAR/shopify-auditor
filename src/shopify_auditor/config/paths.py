from __future__ import annotations

from pathlib import Path

from platformdirs import user_config_dir, user_data_dir, user_log_dir

_APP_NAME = "shopify-auditor"
_APP_AUTHOR = "shopify-auditor"


# ─── Global platform directories ──────────────────────────────────────────────


def config_dir() -> Path:
    """
    Global config directory.

    - Linux/macOS: ~/.config/shopify-auditor/
    - Windows:     %APPDATA%\\shopify-auditor\\
    """
    path = Path(user_config_dir(_APP_NAME, _APP_AUTHOR))
    path.mkdir(parents=True, exist_ok=True)
    return path


def data_dir() -> Path:
    """
    Application data directory (audit database, cached data).

    - Linux/macOS: ~/.local/share/shopify-auditor/
    - Windows:     %APPDATA%\\shopify-auditor\\
    """
    path = Path(user_data_dir(_APP_NAME, _APP_AUTHOR))
    path.mkdir(parents=True, exist_ok=True)
    return path


def log_dir() -> Path:
    """
    Log file directory.

    - Linux/macOS: ~/.local/share/shopify-auditor/logs/
    - Windows:     %APPDATA%\\shopify-auditor\\logs\\
    """
    path = Path(user_log_dir(_APP_NAME, _APP_AUTHOR))
    path.mkdir(parents=True, exist_ok=True)
    return path


# ─── Derived paths ────────────────────────────────────────────────────────────


def global_config_file() -> Path:
    """~/.config/shopify-auditor/config.yaml"""
    return config_dir() / "config.yaml"


def database_file() -> Path:
    """~/.local/share/shopify-auditor/auditor.db"""
    return data_dir() / "auditor.db"


def workspace_config_file(workspace: Path | None = None) -> Path:
    """
    Project-level config override.

    Looks for .audit/config.yaml in the workspace directory (defaults to cwd).
    This layer overrides the global config for per-project customisation.
    """
    base = workspace or Path.cwd()
    return base / ".audit" / "config.yaml"


def workspace_dir(workspace: Path | None = None) -> Path:
    """Return (and create) the .audit/ workspace directory."""
    base = workspace or Path.cwd()
    path = base / ".audit"
    path.mkdir(parents=True, exist_ok=True)
    return path
