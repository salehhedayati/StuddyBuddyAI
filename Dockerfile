# syntax=docker/dockerfile:1
FROM python:3.12-slim-bookworm

# ── Use official pre-built uv ───────────────────────────────
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_SYSTEM_PYTHON=1 \
    UV_COMPILE_BYTECODE=1 \
    PIP_NO_CACHE_DIR=off \
    PIP_DISABLE_PIP_VERSION_CHECK=on

WORKDIR /app

# Copy only dependency files first → best caching
COPY pyproject.toml uv.lock* ./

# Install dependencies only (without project itself)
RUN uv sync --frozen --no-install-project --no-dev

# Now copy full source code
COPY . .

# Finally install the project package itself
RUN uv sync --frozen --no-dev

# Streamlit runs on 8501 by default
EXPOSE 8501

# Very important for Kubernetes
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Recommended production flags
CMD ["streamlit", "run", "application.py",
     "--server.port=8501",
     "--server.address=0.0.0.0",
     "--server.headless=true",
     "--server.enableCORS=false",
     "--server.enableXsrfProtection=true"]