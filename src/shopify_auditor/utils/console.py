from __future__ import annotations

from contextlib import contextmanager
from typing import TYPE_CHECKING, Generator

from rich.console import Console
from rich.panel import Panel
from rich.progress import (
    BarColumn,
    MofNCompleteColumn,
    Progress,
    SpinnerColumn,
    TaskProgressColumn,
    TextColumn,
    TimeElapsedColumn,
)
from rich.table import Table
from rich.theme import Theme

# ─── Themed console singleton ─────────────────────────────────────────────────

_THEME = Theme(
    {
        "info": "bold cyan",
        "success": "bold green",
        "warning": "bold yellow",
        "error": "bold red",
        "muted": "dim white",
        "highlight": "bold magenta",
        "severity.critical": "bold red",
        "severity.high": "red",
        "severity.medium": "yellow",
        "severity.low": "cyan",
        "severity.info": "dim white",
    }
)

console = Console(theme=_THEME, highlight=True)


# ─── Print helpers ────────────────────────────────────────────────────────────


def print_success(message: str) -> None:
    console.print(f"[success]✓[/success]  {message}")


def print_error(message: str, hint: str | None = None) -> None:
    console.print(f"[error]✗[/error]  {message}")
    if hint:
        console.print(f"   [muted]→ {hint}[/muted]")


def print_warning(message: str) -> None:
    console.print(f"[warning]⚠[/warning]  {message}")


def print_info(message: str) -> None:
    console.print(f"[info]▶[/info]  {message}")


def print_step(step: int, total: int, message: str) -> None:
    console.print(f"[muted][{step}/{total}][/muted] {message}")


def error_panel(title: str, message: str, hint: str | None = None) -> None:
    body = message
    if hint:
        body += f"\n\n[muted]Hint:[/muted] {hint}"
    console.print(Panel(body, title=f"[error]{title}[/error]", border_style="red", padding=(1, 2)))


def success_panel(title: str, message: str) -> None:
    console.print(Panel(message, title=f"[success]{title}[/success]", border_style="green", padding=(1, 2)))


# ─── Progress bar ─────────────────────────────────────────────────────────────


@contextmanager
def create_progress() -> Generator[Progress, None, None]:
    """Context manager that yields a Rich Progress bar."""
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        MofNCompleteColumn(),
        TimeElapsedColumn(),
        console=console,
        transient=False,
    ) as progress:
        yield progress


# ─── Table factories ──────────────────────────────────────────────────────────


def make_findings_table(title: str = "Audit Findings") -> Table:
    table = Table(title=title, show_header=True, header_style="bold magenta", border_style="dim")
    table.add_column("Severity", style="bold", width=10, no_wrap=True)
    table.add_column("Metric", style="cyan", min_width=25)
    table.add_column("Source A", width=22, no_wrap=True)
    table.add_column("Value A", justify="right", width=14)
    table.add_column("Source B", width=22, no_wrap=True)
    table.add_column("Value B", justify="right", width=14)
    table.add_column("Δ %", justify="right", width=8)
    return table


def make_stores_table() -> Table:
    table = Table(title="Configured Stores", show_header=True, header_style="bold magenta")
    table.add_column("Store ID", style="bold cyan")
    table.add_column("Domain")
    table.add_column("Display Name")
    table.add_column("Collectors")
    table.add_column("Active", justify="center")
    return table


def make_collectors_table() -> Table:
    table = Table(title="Collector Status", show_header=True, header_style="bold magenta", border_style="dim")
    table.add_column("Collector", style="bold", min_width=22)
    table.add_column("Status", width=14, no_wrap=True)
    table.add_column("Latency", justify="right", width=10)
    table.add_column("Notes")
    return table


# ─── Global error handler ─────────────────────────────────────────────────────


@contextmanager
def exception_handler() -> Generator[None, None, None]:
    """
    Context manager for CLI command functions.

    Catches structured ``AuditorError`` subclasses and renders a Rich error
    panel before exiting with the error's exit code.  Keyboard interrupts
    are shown as a clean one-liner.  ``typer.Exit`` is always re-raised so
    Typer can manage its own exit flow.

    Usage::

        def cmd(...) -> None:
            with exception_handler():
                asyncio.run(_async_impl(...))
    """
    import typer

    from shopify_auditor.utils.errors import AuditorError

    try:
        yield
    except typer.Exit:
        raise
    except AuditorError as exc:
        error_panel(type(exc).__name__, str(exc), exc.hint)
        raise typer.Exit(exc.exit_code)
    except KeyboardInterrupt:
        console.print("\n[warning]⚠  Interrupted.[/warning]")
        raise typer.Exit(130)
