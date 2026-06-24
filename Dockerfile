# ─── Stage 1: UV installer ───────────────────────────────────────────────────
FROM ghcr.io/astral-sh/uv:0.5 AS uv-bin

# ─── Stage 2: Builder ─────────────────────────────────────────────────────────
FROM python:3.12-slim AS builder

WORKDIR /app

# Copy uv binary from the official image
COPY --from=uv-bin /uv /usr/local/bin/uv

# Install system deps needed for some Python packages
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy only dependency manifests for layer caching
COPY pyproject.toml .
COPY .python-version .

# Sync production dependencies only (no dev extras)
RUN uv sync --no-dev --frozen --no-install-project

# ─── Stage 3: Runtime ─────────────────────────────────────────────────────────
FROM python:3.12-slim AS runtime

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    # Tell playwright where Chromium lives
    PLAYWRIGHT_BROWSERS_PATH=/usr/bin \
    PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 \
    PATH="/app/.venv/bin:$PATH"

# Install Chromium for Playwright-based collectors (GTM, Customer Events)
RUN apt-get update && apt-get install -y --no-install-recommends \
    chromium \
    ca-certificates \
    fonts-liberation \
    libnss3 \
    libatk-bridge2.0-0 \
    libgbm1 \
    libasound2 \
    && rm -rf /var/lib/apt/lists/*

# Copy virtual environment from builder
COPY --from=builder /app/.venv /app/.venv

# Copy application source
COPY src/ ./src/
COPY main.py .

# Non-root user for security
RUN groupadd --system auditor && useradd --system --gid auditor --home /home/auditor auditor \
    && mkdir -p /home/auditor/.config /home/auditor/.local \
    && chown -R auditor:auditor /home/auditor /app

USER auditor

ENTRYPOINT ["audit"]
CMD ["--help"]
