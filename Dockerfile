FROM ghcr.io/astral-sh/uv:python3.13-trixie-slim

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

COPY mcp_server.py run_job.py ./

CMD ["/app/.venv/bin/python", "run_job.py"]
