from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from shopify_auditor.config.models import StoreConfig
from shopify_auditor.config.source_configs import (
    GA4SourceConfig,
    GoogleAdsSourceConfig,
    GTMSourceConfig,
    RechargeSourceConfig,
    ShopifySourceConfig,
)
from shopify_auditor.services.configure_service import (
    delete_store,
    get_config,
    list_stores,
    upsert_store,
)
from shopify_auditor.utils.console import (
    console,
    exception_handler,
    make_stores_table,
    print_info,
    print_success,
    print_warning,
)


def cmd(
    store: Annotated[
        str | None,
        typer.Option(
            "--store", "-s",
            help="Store ID to configure. Starts interactive wizard if omitted.",
        ),
    ] = None,
    edit: Annotated[
        bool,
        typer.Option("--edit", help="Open the global config file in $EDITOR."),
    ] = False,
    show: Annotated[
        bool,
        typer.Option("--show", help="Print current configuration (secrets redacted)."),
    ] = False,
    delete: Annotated[
        bool,
        typer.Option("--delete", help="Remove a store from config (requires --store)."),
    ] = False,
) -> None:
    """Configure stores, collectors, and global settings interactively."""
    with exception_handler():
        _configure(store=store, edit=edit, show=show, delete=delete)


# ─── Sub-actions ──────────────────────────────────────────────────────────────


def _configure(
    *,
    store: str | None,
    edit: bool,
    show: bool,
    delete: bool,
) -> None:
    if show:
        _show_config()
        return

    if edit:
        _open_editor()
        return

    if delete:
        if store is None:
            print_warning("--delete requires --store <id>.")
            raise typer.Exit(1)
        _delete_store(store)
        return

    _wizard(prefill_store_id=store)


def _show_config() -> None:
    console.rule("[bold cyan]Current Configuration[/bold cyan]")
    config = get_config()

    console.print()
    console.print(
        f"  [bold]Default store:[/bold]     "
        f"{config.default_store or '[muted]not set[/muted]'}"
    )
    console.print(f"  [bold]Date range (days):[/bold] {config.default_date_range_days}")
    console.print()

    stores = list_stores()
    if not stores:
        print_warning("No stores configured yet.  Run [bold]audit configure[/bold] to add one.")
        return

    table = make_stores_table()
    for s in stores:
        table.add_row(
            s.store_id,
            s.shopify_domain,
            s.display_name,
            ", ".join(s.enabled_collectors),
            "[success]✓[/success]",
        )
    console.print(table)


def _open_editor() -> None:
    import os
    import subprocess

    from shopify_auditor.config.paths import global_config_file

    path = global_config_file()
    if not path.exists():
        print_warning("No config file found.  Run [bold]audit init[/bold] first.")
        raise typer.Exit(1)

    editor = os.environ.get("EDITOR", "notepad" if os.name == "nt" else "nano")
    subprocess.run([editor, str(path)], check=False)


def _delete_store(store_id: str) -> None:
    typer.confirm(f"Delete store '{store_id}' from config?", abort=True)
    delete_store(store_id)
    print_success(f"Store [bold]{store_id}[/bold] removed from config.")


# ─── Interactive wizard ───────────────────────────────────────────────────────


def _prompt_required(prompt_text: str) -> str:
    """Prompt until the user enters a non-empty value."""
    while True:
        value = typer.prompt(prompt_text).strip()
        if value:
            return value
        print_warning("This field is required.")


def _wizard(prefill_store_id: str | None = None) -> None:
    console.rule("[bold cyan]Store Configuration Wizard[/bold cyan]")
    console.print()
    print_info("Press [bold]Ctrl+C[/bold] at any time to cancel.\n")

    # ── Basic store info ──────────────────────────────────────────────────────
    store_id: str
    if prefill_store_id:
        store_id = prefill_store_id
        console.print(f"  Configuring store: [bold cyan]{store_id}[/bold cyan]")
    else:
        store_id = _prompt_required("  Store ID [e.g. my-store]")

    domain = _prompt_required("  Shopify domain [e.g. my-store.myshopify.com]")
    display_name = typer.prompt(
        "  Display name",
        default=store_id.replace("-", " ").title(),
    ).strip()

    default_collectors = "shopify,ga4,gtm,google_ads,recharge"
    collectors_raw = typer.prompt(
        "  Enable collectors (comma-separated)",
        default=default_collectors,
    ).strip()
    collector_ids = [c.strip() for c in collectors_raw.split(",") if c.strip()]

    # ── GA4 ───────────────────────────────────────────────────────────────────
    ga4_cfg: GA4SourceConfig | None = None
    if "ga4" in collector_ids:
        console.print()
        console.rule("[dim]Google Analytics 4[/dim]")
        ga4_property_id = typer.prompt(
            "  GA4 Property ID [e.g. 123456789, blank to skip]",
            default="",
        ).strip()
        if ga4_property_id:
            ga4_cfg = GA4SourceConfig(property_id=ga4_property_id)

    # ── GTM ───────────────────────────────────────────────────────────────────
    gtm_cfg: GTMSourceConfig | None = None
    if "gtm" in collector_ids:
        console.print()
        console.rule("[dim]Google Tag Manager[/dim]")
        gtm_account = typer.prompt("  GTM Account ID [blank to skip]", default="").strip()
        gtm_container = typer.prompt("  GTM Container ID [blank to skip]", default="").strip()
        if gtm_account and gtm_container:
            gtm_cfg = GTMSourceConfig(account_id=gtm_account, container_id=gtm_container)

    # ── Google Ads ────────────────────────────────────────────────────────────
    gads_cfg: GoogleAdsSourceConfig | None = None
    if "google_ads" in collector_ids:
        console.print()
        console.rule("[dim]Google Ads[/dim]")
        customer_id = typer.prompt(
            "  Google Ads Customer ID [blank to skip]", default=""
        ).strip()
        if customer_id:
            gads_cfg = GoogleAdsSourceConfig(customer_id=customer_id)

    # ── Build & save ──────────────────────────────────────────────────────────
    store_cfg = StoreConfig(
        store_id=store_id,
        display_name=display_name,
        enabled_collectors=collector_ids,
        shopify=ShopifySourceConfig(domain=domain) if domain else None,
        ga4=ga4_cfg,
        gtm=gtm_cfg,
        google_ads=gads_cfg,
        recharge=RechargeSourceConfig(),
    )

    result = upsert_store(store_cfg)

    console.print()
    print_success(
        f"Store [bold]{store_id}[/bold] {result.action} and saved to config."
    )
    console.print()
    print_info("[bold]Configure credentials next:[/bold]")
    for source in collector_ids:
        cmd_name = "google-ads" if source == "google_ads" else source
        print_info(f"  [cyan]audit login {cmd_name} --store {store_id}[/cyan]")

