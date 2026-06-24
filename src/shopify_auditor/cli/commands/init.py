from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Annotated

import typer

from shopify_auditor.services.init_service import InitResult, initialize_workspace
from shopify_auditor.utils.console import (
    console,
    exception_handler,
    print_info,
    print_step,
    success_panel,
)


def cmd(
    workspace: Annotated[
        Path,
        typer.Option("--workspace", "-w", help="Directory to initialise.", show_default=True),
    ] = Path("."),
    force: Annotated[
        bool,
        typer.Option("--force", "-f", help="Overwrite existing workspace configuration."),
    ] = False,
) -> None:
    """Initialise a new audit workspace (config directory, database, log directory)."""
    with exception_handler():
        asyncio.run(_init(workspace=workspace, force=force))


async def _init(workspace: Path, force: bool) -> None:
    from shopify_auditor.utils.logging_setup import setup_logging

    setup_logging(verbose=False)

    console.rule("[bold cyan]Initializing Shopify Analytics Auditor[/bold cyan]")
    console.print()

    with console.status("[bold cyan]Setting up workspace...[/bold cyan]", spinner="dots"):
        result: InitResult = await initialize_workspace(workspace, force=force)

    print_step(1, 3, f"Workspace directory    [muted]{result.workspace_path}[/muted]")
    print_step(2, 3, f"Database               [muted]{result.db_path}[/muted]")
    print_step(3, 3, f"Log directory          [muted]{result.log_path}[/muted]")
    console.print()

    action = "Reinitialized" if result.already_existed else "Initialized"
    success_panel(
        f"{action} successfully",
        f"Workspace: [bold]{result.workspace_path}[/bold]\n"
        f"Config:    [bold]{result.config_path}[/bold]\n"
        f"Elapsed:   {result.elapsed_seconds * 1000:.0f}ms",
    )

    console.print()
    print_info("[bold]Next steps:[/bold]")
    print_info("  [cyan]audit configure[/cyan]                   Add a store")
    print_info("  [cyan]audit login shopify --store <id>[/cyan]  Authenticate")
    print_info("  [cyan]audit run --store <id>[/cyan]            Run a full audit")

