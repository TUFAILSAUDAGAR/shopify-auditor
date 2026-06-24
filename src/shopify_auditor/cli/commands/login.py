from __future__ import annotations

from typing import Annotated

import typer

from shopify_auditor.services.login_service import credential_exists, store_credential
from shopify_auditor.utils.console import (
    console,
    exception_handler,
    print_info,
    print_success,
    print_warning,
)

app = typer.Typer(
    help="Authenticate with a data source and store credentials in the OS keychain.",
    no_args_is_help=True,
    rich_markup_mode="rich",
)


# ─── audit login shopify ──────────────────────────────────────────────────────


@app.command("shopify")
def login_shopify(
    store: Annotated[str, typer.Option("--store", "-s", help="Store ID.")],
    token: Annotated[
        str | None,
        typer.Option(
            "--token",
            help="Shopify Admin API access token.  Prompted securely if omitted.",
            show_default=False,
        ),
    ] = None,
    overwrite: Annotated[
        bool,
        typer.Option("--overwrite", help="Replace an existing credential."),
    ] = False,
) -> None:
    """Store a Shopify Admin API access token in the OS keychain."""
    with exception_handler():
        console.rule(f"[bold cyan]Shopify Login[/bold cyan]  ·  {store}")

        if not overwrite and credential_exists(store, "shopify", "access_token"):
            print_warning("Credential already stored.  Use --overwrite to replace.")
            raise typer.Exit(0)

        resolved = token or typer.prompt("  Access token", hide_input=True)
        info = store_credential(store, "shopify", "access_token", resolved)

        print_success(
            f"Shopify token stored in OS keychain  ·  store=[bold]{info.store_id}[/bold]"
        )
        print_info(
            f"  Verify: [cyan]audit collect --source shopify --dry-run --store {store}[/cyan]"
        )


# ─── audit login ga4 ──────────────────────────────────────────────────────────


@app.command("ga4")
def login_ga4(
    store: Annotated[str, typer.Option("--store", "-s", help="Store ID.")],
    property_id: Annotated[
        str, typer.Option("--property-id", "-p", help="GA4 numeric property ID.")
    ],
    service_account: Annotated[
        str | None,
        typer.Option("--service-account", help="Absolute path to service account JSON file."),
    ] = None,
    overwrite: Annotated[bool, typer.Option("--overwrite", help="Replace existing credentials.")] = False,
) -> None:
    """Store GA4 property ID (and optional service account path) in the OS keychain."""
    with exception_handler():
        console.rule(f"[bold cyan]GA4 Login[/bold cyan]  ·  property {property_id}")

        if not overwrite and credential_exists(store, "ga4", "property_id"):
            print_warning("Credential already stored.  Use --overwrite to replace.")
            raise typer.Exit(0)

        store_credential(store, "ga4", "property_id", property_id)
        print_success(f"GA4 property ID stored  ·  store=[bold]{store}[/bold]")

        if service_account:
            store_credential(store, "ga4", "service_account_path", service_account)
            print_success(f"GA4 service account path stored  ·  store=[bold]{store}[/bold]")
        else:
            print_info(
                "  No service account provided.  "
                "Add later with --service-account or configure OAuth2."
            )

        print_info(
            f"  Verify: [cyan]audit collect --source ga4 --dry-run --store {store}[/cyan]"
        )


# ─── audit login gtm ──────────────────────────────────────────────────────────


@app.command("gtm")
def login_gtm(
    store: Annotated[str, typer.Option("--store", "-s", help="Store ID.")],
    account_id: Annotated[str, typer.Option("--account-id", help="GTM account ID.")],
    container_id: Annotated[str, typer.Option("--container-id", help="GTM container ID.")],
    service_account: Annotated[
        str | None,
        typer.Option("--service-account", help="Path to service account JSON file."),
    ] = None,
    overwrite: Annotated[bool, typer.Option("--overwrite")] = False,
) -> None:
    """Store GTM account/container IDs (and optional service account) in the OS keychain."""
    with exception_handler():
        console.rule(f"[bold cyan]GTM Login[/bold cyan]  ·  container {container_id}")

        if not overwrite and credential_exists(store, "gtm", "account_id"):
            print_warning("Credential already stored.  Use --overwrite to replace.")
            raise typer.Exit(0)

        store_credential(store, "gtm", "account_id", account_id)
        store_credential(store, "gtm", "container_id", container_id)

        if service_account:
            store_credential(store, "gtm", "service_account_path", service_account)

        print_success(f"GTM credentials stored  ·  store=[bold]{store}[/bold]")
        print_info(
            f"  Verify: [cyan]audit collect --source gtm --dry-run --store {store}[/cyan]"
        )


# ─── audit login google-ads ───────────────────────────────────────────────────


@app.command("google-ads")
def login_google_ads(
    store: Annotated[str, typer.Option("--store", "-s", help="Store ID.")],
    customer_id: Annotated[str, typer.Option("--customer-id", help="Google Ads customer ID.")],
    overwrite: Annotated[bool, typer.Option("--overwrite")] = False,
) -> None:
    """Store a Google Ads customer ID in the OS keychain."""
    with exception_handler():
        console.rule(f"[bold cyan]Google Ads Login[/bold cyan]  ·  customer {customer_id}")

        if not overwrite and credential_exists(store, "google_ads", "customer_id"):
            print_warning("Credential already stored.  Use --overwrite to replace.")
            raise typer.Exit(0)

        store_credential(store, "google_ads", "customer_id", customer_id)
        print_success(f"Google Ads customer ID stored  ·  store=[bold]{store}[/bold]")
        print_info(
            "  OAuth2 tokens: configure via GOOGLE_ADS_* environment variables "
            "until the PKCE flow is implemented."
        )


# ─── audit login recharge ─────────────────────────────────────────────────────


@app.command("recharge")
def login_recharge(
    store: Annotated[str, typer.Option("--store", "-s", help="Store ID.")],
    api_key: Annotated[
        str | None,
        typer.Option(
            "--api-key",
            help="Recharge API key.  Prompted securely if omitted.",
            show_default=False,
        ),
    ] = None,
    overwrite: Annotated[bool, typer.Option("--overwrite")] = False,
) -> None:
    """Store a Recharge Payments API key in the OS keychain."""
    with exception_handler():
        console.rule(f"[bold cyan]Recharge Login[/bold cyan]  ·  {store}")

        if not overwrite and credential_exists(store, "recharge", "api_key"):
            print_warning("Credential already stored.  Use --overwrite to replace.")
            raise typer.Exit(0)

        resolved = api_key or typer.prompt("  Recharge API key", hide_input=True)
        store_credential(store, "recharge", "api_key", resolved)

        print_success(f"Recharge API key stored  ·  store=[bold]{store}[/bold]")
        print_info(
            f"  Verify: [cyan]audit collect --source recharge --dry-run --store {store}[/cyan]"
        )

