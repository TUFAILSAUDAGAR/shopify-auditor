"""
Entry point for direct execution: python main.py

The installed CLI entry point is the `audit` command defined in pyproject.toml:
    [project.scripts]
    audit = "shopify_auditor.cli.app:main"

Quick start:
    uv sync
    uv run audit --help
    uv run audit init
"""

from shopify_auditor.cli.app import main

if __name__ == "__main__":
    main()
