from __future__ import annotations

from shopify_auditor.utils.auth import AuthManager
from shopify_auditor.utils.console import (
    console,
    create_progress,
    error_panel,
    exception_handler,
    make_collectors_table,
    make_findings_table,
    make_stores_table,
    print_error,
    print_info,
    print_step,
    print_success,
    print_warning,
    success_panel,
)
from shopify_auditor.utils.errors import (
    AnalysisError,
    ApiPermissionError,
    AuditorError,
    AuthenticationError,
    CollectionError,
    ConfigurationError,
    CredentialNotFoundError,
    NetworkError,
    PluginError,
    RateLimitError,
    ReportError,
    TokenExpiredError,
    WorkspaceNotInitializedError,
)
from shopify_auditor.utils.logging_setup import setup_logging

__all__ = [
    # console
    "console",
    "create_progress",
    "error_panel",
    "exception_handler",
    "make_collectors_table",
    "make_findings_table",
    "make_stores_table",
    "print_error",
    "print_info",
    "print_step",
    "print_success",
    "print_warning",
    "success_panel",
    # auth
    "AuthManager",
    # errors
    "AuditorError",
    "AnalysisError",
    "ApiPermissionError",
    "AuthenticationError",
    "CollectionError",
    "ConfigurationError",
    "CredentialNotFoundError",
    "NetworkError",
    "PluginError",
    "RateLimitError",
    "ReportError",
    "TokenExpiredError",
    "WorkspaceNotInitializedError",
    # logging
    "setup_logging",
]
