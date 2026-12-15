# syntax=docker/dockerfile:1

FROM python:3.13-slim
COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /usr/local/bin/uv
WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy
# dependencies first, so editing the code doesn't reinstall them
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-dev --no-install-project
COPY src ./src
RUN uv sync --frozen --no-dev

# the catalog and the archive it is built from, which belong in a volume
RUN useradd --create-home app && mkdir data && chown app data
USER app
ENV PATH="/app/.venv/bin:$PATH"
EXPOSE 8000

# the first start downloads and imports the catalog: see /health for how far it is
CMD ["uvicorn", "unbound_books.main:app", "--host", "0.0.0.0", "--port", "8000"]
