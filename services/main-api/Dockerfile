FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1
ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy

WORKDIR /app/

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
ENV PATH="/app/.venv/bin:$PATH"

# Copy project files
COPY services/main-api/pyproject.toml services/main-api/uv.lock services/main-api/README.md ./
COPY services/main-api/alembic.ini ./
COPY services/main-api/app/ ./app/
COPY services/main-api/scripts/ ./scripts/
COPY packages/shared ./packages/shared

# Fix the path in pyproject.toml and uv.lock for local container paths
RUN sed -i 's|"../../packages/shared"|"./packages/shared"|g' pyproject.toml && \
    sed -i 's|directory = "../../packages/shared"|directory = "./packages/shared"|g' uv.lock

# Install dependencies
RUN uv sync --frozen

WORKDIR /app/

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
