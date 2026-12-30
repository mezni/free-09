# Agent Platform

Governed Agent Lifecycle & Execution — MVP1 foundation.

## MVP1-01 scope

This increment establishes the repository and development foundation only:
- `uv` workspace and Python package boundaries
- FastAPI control-plane health endpoint
- separate runner, signer, and CLI package skeletons
- typed settings and environment example
- PostgreSQL development service
- baseline tests, lint/type-check configuration, and CI

It does **not** implement agent registration, policy evaluation, MCP tools, approvals,
sandbox execution, GitHub publication, audit signing, or a web portal.

## Requirements

- Linux
- Python 3.12+
- `uv`
- Docker Engine + Docker Compose plugin (optional)

## Quick start

```bash
git checkout -b feature/00-project-foundation
uv python install 3.12
uv sync --all-packages
cp .env.example .env
uv run --package agent-platform-control-plane uvicorn agent_platform.main:app --reload
```

Open `http://127.0.0.1:8000/health`.

## Quality checks

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy apps/control-plane/src apps/runner/src apps/signer/src apps/cli/src
```

## PostgreSQL

```bash
docker compose -f infra/docker-compose.yml up -d postgres
docker compose -f infra/docker-compose.yml down
```

## Package boundaries

- `apps/control-plane`: HTTP entry point and future modular-monolith contexts.
- `apps/runner`: isolated job runner process boundary.
- `apps/signer`: audit checkpoint signer boundary.
- `apps/cli`: operator/developer command-line entry point.

Runner and signer are separate deployable packages, not modules imported by the Control Plane.
This increment only creates their package boundaries.

The current API does not connect to PostgreSQL yet. Compose provisions the local database
for a later increment. `.env.example` contains local placeholders, never production secrets.
