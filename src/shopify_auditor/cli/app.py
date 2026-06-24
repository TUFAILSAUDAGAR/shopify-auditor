from __future__ import annotations

import typer

from shopify_auditor.cli.commands.analyze import cmd as analyze_cmd
from shopify_auditor.cli.commands.collect import cmd as collect_cmd
from shopify_auditor.cli.commands.configure import cmd as configure_cmd
from shopify_auditor.cli.commands.init import cmd as init_cmd
from shopify_auditor.cli.commands.login import app as login_app
from shopify_auditor.cli.commands.report import cmd as report_cmd
from shopify_auditor.cli.commands.run import cmd as run_cmd

# ─── Root Typer app ───────────────────────────────────────────────────────────

app = typer.Typer(
    name="audit",
    help=(
        "[bold]Shopify Analytics Auditor[/bold]\n\n"
        "Compare analytics data across Shopify, GA4, GTM, Google Ads, and Recharge.\n"
        "Run [bold cyan]audit init[/bold cyan] to get started."
    ),
    add_completion=True,
    rich_markup_mode="rich",
    no_args_is_help=True,
    pretty_exceptions_enable=True,
    pretty_exceptions_show_locals=False,
    pretty_exceptions_short=True,
)

# ─── Sub-app: audit login <source> ────────────────────────────────────────────

app.add_typer(login_app, name="login")

# ─── Commands ─────────────────────────────────────────────────────────────────

app.command("init", help="Initialise a new audit workspace.")(init_cmd)
app.command("configure", help="Configure stores and collector settings.")(configure_cmd)
app.command("collect", help="Collect data from all configured sources.")(collect_cmd)
app.command("analyze", help="Analyze collected data and identify discrepancies.")(analyze_cmd)
app.command("report", help="Generate an audit report from analysis results.")(report_cmd)
app.command("run", help="Full pipeline: collect → analyze → report.")(run_cmd)


# ─── Entry point ──────────────────────────────────────────────────────────────


def main() -> None:
    """
    CLI entry point registered in pyproject.toml:
        [project.scripts]
        audit = "shopify_auditor.cli.app:main"

    Also callable directly: python main.py
    """
    from shopify_auditor.collectors import register_all
    from shopify_auditor.utils.logging_setup import setup_logging

    # Suppress loguru's default DEBUG-level stderr handler before collectors
    # register (which emit DEBUG messages).  Individual commands call
    # setup_logging() again with the user's --verbose flag.
    setup_logging(verbose=False)
    register_all()
    app()
