FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

COPY src ./src
COPY sample_data ./sample_data
COPY web ./web
COPY eval ./eval

ENV PYTHONPATH=/app/src
EXPOSE 8000

CMD ["uv", "run", "--no-dev", "uvicorn", "benchlens_mcp.api:app", "--host", "0.0.0.0", "--port", "8000"]
