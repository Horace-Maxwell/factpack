# FactPack container image.
#   docker build -t factpack .
#   docker run --rm --env-file .env -v "$PWD/instance:/instance" -v "$PWD/data:/data" factpack daily
# The instance directory is mounted at /instance; its settings.yaml should set `paths.data_dir: /data`.
# See docker-compose.yml for a setup with RSSHub.
FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.10 /uv /uvx /usr/local/bin/

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    UV_FROZEN=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Dependencies first, so source edits don't invalidate this layer.
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

# Only what the pipeline needs at runtime (defaults and prompts ship inside src/factpack/defaults/).
# Copying paths one by one keeps .env, .venv, data/ and instance/ out of the image.
COPY README.md LICENSE NOTICE ./
COPY src ./src
COPY eval/golden ./eval/golden
RUN uv sync --frozen --no-dev

RUN useradd --create-home --uid 1000 factpack \
    && mkdir -p /data /instance \
    && chown factpack:factpack /data /instance

ENV FACTPACK_INSTANCE=/instance \
    UV_NO_SYNC=1 \
    UV_CACHE_DIR=/tmp/uv-cache

USER factpack
VOLUME ["/data"]

ENTRYPOINT ["uv", "run", "factpack"]
CMD ["--help"]
