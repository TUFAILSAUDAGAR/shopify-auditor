from __future__ import annotations


class AuditorError(Exception):
    """
    Base exception for all Shopify Auditor errors.

    Every subclass declares:
    - ``exit_code`` — Unix exit code returned to the shell.
    - ``hint``      — Actionable guidance shown to the user (no stack trace).
    """

    exit_code: int = 1
    hint: str = "Run [bold]audit --help[/bold] for usage information."

    def __init__(self, message: str, *, hint: str | None = None) -> None:
        super().__init__(message)
        if hint is not None:
            self.hint = hint


# ─── Configuration ────────────────────────────────────────────────────────────


class ConfigurationError(AuditorError):
    """Config file missing, invalid, or structurally incompatible."""

    exit_code = 2
    hint = "Run [bold]audit init[/bold] then [bold]audit configure[/bold]."


class WorkspaceNotInitializedError(ConfigurationError):
    hint = "Run [bold]audit init[/bold] to initialise a workspace first."


# ─── Authentication ───────────────────────────────────────────────────────────


class AuthenticationError(AuditorError):
    """Credential not found, expired, or rejected by the remote API."""

    exit_code = 3
    hint = "Run [bold]audit login <source>[/bold] to authenticate."


class CredentialNotFoundError(AuthenticationError):
    hint = "Run [bold]audit login <source> --store <store-id>[/bold] to add credentials."


class TokenExpiredError(AuthenticationError):
    hint = "Your token has expired. Run [bold]audit login <source>[/bold] to re-authenticate."


# ─── Collection ───────────────────────────────────────────────────────────────


class CollectionError(AuditorError):
    """An API call during data collection failed."""

    exit_code = 4
    hint = "Check credentials with [bold]audit login[/bold] and verify network connectivity."


class RateLimitError(CollectionError):
    """HTTP 429 received. Retry logic will handle this automatically."""

    hint = "Rate limit hit. The collector will retry automatically with back-off."


class ApiPermissionError(CollectionError):
    """HTTP 403 — the token lacks required scopes."""

    hint = "Insufficient API permissions. Verify scopes in your Shopify / Google account."


class NetworkError(CollectionError):
    hint = "Network error. Check your internet connection and try again."


# ─── Analysis ─────────────────────────────────────────────────────────────────


class AnalysisError(AuditorError):
    """Analysis engine encountered an unrecoverable error."""

    exit_code = 5
    hint = "Run [bold]audit collect[/bold] first to ensure fresh data is available."


# ─── Reporting ────────────────────────────────────────────────────────────────


class ReportError(AuditorError):
    """Report generation or file write failed."""

    exit_code = 6
    hint = "Check write permissions for the output path."


# ─── Plugin / Collector ───────────────────────────────────────────────────────


class PluginError(AuditorError):
    """Plugin load, registration, or execution error."""

    exit_code = 7
    hint = "Ensure all required collectors are installed and properly configured."
