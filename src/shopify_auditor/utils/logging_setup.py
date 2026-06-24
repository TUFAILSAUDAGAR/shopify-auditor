from __future__ import annotations

import sys
from pathlib import Path

from loguru import logger


# ─── PII / secret scrubber ────────────────────────────────────────────────────

_SENSITIVE_SUBSTRINGS = frozenset(
    {
        "password",
        "token",
        "secret",
        "api_key",
        "apikey",
        "access_token",
        "refresh_token",
        "client_secret",
        "developer_token",
    }
)


def _pii_filter(record: dict) -> bool:  # type: ignore[type-arg]
    """
    Loguru sink filter — prevents secrets from reaching any sink.

    Does NOT block the log record; it replaces the message text if a
    sensitive keyword is detected in the *key* of any extra fields.
    """
    extras: dict = record.get("extra", {})
    for key in list(extras.keys()):
        if any(s in key.lower() for s in _SENSITIVE_SUBSTRINGS):
            record["extra"][key] = "***REDACTED***"
    return True


# ─── Setup ────────────────────────────────────────────────────────────────────

_CONSOLE_FORMAT = (
    "<green>{time:HH:mm:ss}</green> | "
    "<level>{level: <8}</level> | "
    "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
    "{message}"
)

_FILE_FORMAT = (
    "{time:YYYY-MM-DDTHH:mm:ssZ} | {level} | "
    "{name}:{function}:{line} | {message} | {extra}"
)


def setup_logging(*, verbose: bool = False, log_dir: Path | None = None) -> None:
    """
    Configure loguru sinks.

    - Console: WARNING+ in normal mode; DEBUG+ with --verbose.
    - File:    INFO+, JSON-serialised, rotating 10 MB, 7-day retention.
               Only created when log_dir is supplied (i.e. after audit init).
    """
    logger.remove()  # Remove loguru's default stderr handler

    console_level = "DEBUG" if verbose else "WARNING"
    logger.add(
        sys.stderr,
        level=console_level,
        format=_CONSOLE_FORMAT,
        colorize=True,
        filter=_pii_filter,
    )

    if log_dir:
        log_file = log_dir / "audit_{time:YYYY-MM-DD}.log"
        logger.add(
            str(log_file),
            level="INFO",
            rotation="10 MB",
            retention="7 days",
            compression="gz",
            format=_FILE_FORMAT,
            serialize=True,      # structured JSON output
            filter=_pii_filter,
            enqueue=True,        # non-blocking writes
        )
