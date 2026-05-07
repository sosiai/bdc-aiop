FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1
ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy

WORKDIR /app/

# Install poppler for pdf2image
RUN apt-get update && apt-get install -y --no-install-recommends poppler-utils && rm -rf /var/lib/apt/lists/*

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
ENV PATH="/app/.venv/bin:$PATH"

# Copy project files
COPY services/archive-api/pyproject.toml services/archive-api/README.md ./
COPY services/archive-api/alembic.ini ./
COPY services/archive-api/app/ ./app/
COPY packages/shared ./packages/shared

# Fix the path in pyproject.toml for local container paths
RUN sed -i 's|"../../packages/shared"|"./packages/shared"|g' pyproject.toml

# Install dependencies (remove lock file first to regenerate with all dependencies)
RUN rm -f uv.lock && uv sync

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
