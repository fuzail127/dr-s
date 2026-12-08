# The web demo as one container, for a temporary hosted copy (Render, or any host that runs Docker).
# Synthetic data only: the five scenario patients ship in scenarios/. Synthea data/ is not included.
# Set DRS_DEMO_PASSWORD in the host's settings; the app reads PORT from the host.
FROM python:3.14-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /app

# Dependencies first, so a code change doesn't reinstall them
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-dev --no-install-project

COPY src ./src
COPY rules ./rules
COPY scenarios ./scenarios
COPY sources ./sources
RUN uv sync --frozen --no-dev

ENV DRS_HOST=0.0.0.0 PORT=8000
EXPOSE 8000
CMD ["uv", "run", "--no-sync", "drs-web"]
