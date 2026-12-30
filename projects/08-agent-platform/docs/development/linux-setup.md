# Linux Development Setup

## Install uv

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source "$HOME/.local/bin/env"
uv --version
```

Install Docker Engine and the Compose plugin using the instructions for your Linux
distribution. Docker is optional for running the API and unit tests in MVP1-01.

## Bootstrap

```bash
uv python install 3.12
uv sync --all-packages
cp .env.example .env
```

## Run API

```bash
uv run --package agent-platform-control-plane uvicorn agent_platform.main:app --reload
```

## Validate

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy apps/control-plane/src apps/runner/src apps/signer/src apps/cli/src
```

## PostgreSQL

```bash
docker compose -f infra/docker-compose.yml up -d postgres
docker compose -f infra/docker-compose.yml ps
docker compose -f infra/docker-compose.yml down
```

Compose credentials are local placeholders only. Replace them before any shared environment;
keep the database port bound to loopback.
