# =============================================================
# PyAutoKit — Production Dockerfile
# Author: Hassan Saleem (github.com/hassansaleem-aptly)
#
# Multi-stage build:
#   Stage 1 (builder) — install deps
#   Stage 2 (runtime) — lean image, no build tools
# =============================================================

# ── Stage 1: Builder ──────────────────────────────────────────
FROM python:3.11-slim AS builder

WORKDIR /app

# Install build tools
RUN pip install --no-cache-dir --upgrade pip setuptools wheel

# Copy only dependency manifest first (better layer caching)
COPY pyproject.toml ./
COPY src/ src/

# Install into a prefix so we can copy it cleanly
RUN pip install --no-cache-dir --prefix=/install ".[dev]" 2>/dev/null || \
    pip install --no-cache-dir --prefix=/install .


# ── Stage 2: Runtime ──────────────────────────────────────────
FROM python:3.11-slim AS runtime

LABEL maintainer="Hassan Saleem <github.com/hassansaleem-aptly>"
LABEL description="PyAutoKit — Python automation toolkit REST API"
LABEL version="2.0.0"

WORKDIR /app

# Copy installed packages from builder
COPY --from=builder /install /usr/local

# Copy application source
COPY src/         src/
COPY config/      config/

# Runtime environment
ENV PYTHONPATH="/app/src" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"

CMD ["uvicorn", "pyautokit.api.app:app", \
     "--host", "0.0.0.0", \
     "--port", "8000", \
     "--workers", "1", \
     "--log-level", "info"]
