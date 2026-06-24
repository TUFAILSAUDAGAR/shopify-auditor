from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path

from shopify_auditor.config.paths import database_file, log_dir, workspace_dir
from shopify_auditor.models.db.database import Database
from shopify_auditor.utils.errors import ConfigurationError


@dataclass
class InitResult:
    workspace_path: Path
    config_path: Path
    db_path: Path
    log_path: Path
    already_existed: bool
    elapsed_seconds: float


async def initialize_workspace(workspace: Path, *, force: bool) -> InitResult:
    """
    Bootstrap a new audit workspace.

    Creates:
    - ``.audit/config.yaml``  — skeleton workspace config
    - Platform database directory + SQLite tables
    - Platform log directory

    Raises:
        ConfigurationError: if the workspace already exists and *force* is False.
    """
    t0 = time.monotonic()

    ws = workspace_dir(workspace)
    cfg_path = ws / "config.yaml"
    already_existed = cfg_path.exists()

    if already_existed and not force:
        raise ConfigurationError(
            f"Workspace already exists at {ws.resolve()}",
            hint="Use --force to reinitialize.",
        )

    _log_dir = log_dir()
    _db_path = database_file()

    ws.mkdir(parents=True, exist_ok=True)

    db = Database(_db_path)
    db.initialize()
    await db.create_tables()
    await db.close()

    cfg_path.write_text(
        "version: '1'\n"
        "# Add your stores here.  Run: audit configure\n"
        "stores: {}\n",
        encoding="utf-8",
    )

    return InitResult(
        workspace_path=ws.resolve(),
        config_path=cfg_path.resolve(),
        db_path=_db_path,
        log_path=_log_dir,
        already_existed=already_existed,
        elapsed_seconds=time.monotonic() - t0,
    )
