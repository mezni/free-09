# Development Guide — Agent Platform

## 1. Supported workflow

Development is performed on Linux. Python dependency and environment management uses `uv`, not direct `pip` workflows.

## 2. Prerequisites

Install and verify:
- Git;
- Python version declared by the root project;
- `uv`;
- Docker Engine and Docker Compose plugin;
- a code editor;
- optional GitHub CLI for repository operations.

Exact minimum versions must be pinned in the repository as MVP1-01 is implemented.

## 3. Workspace commands

The exact workspace commands depend on the root `pyproject.toml` finalized in MVP1-01. Expected workflow:

```bash
uv sync --all-packages
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

Do not run `pip install` as the project dependency workflow.

## 4. Docker

```bash
docker compose -f infra/docker-compose.yml config
docker compose -f infra/docker-compose.yml up --build
docker compose -f infra/docker-compose.yml down
```

The exact service profile is finalized when Compose is implemented.

## 5. Branch and commit conventions

Branch examples:
- `feature/00-project-foundation`
- `feature/01-domain-foundation`

Commit examples:
- `feat(platform): establish repository foundation`
- `feat(domain): introduce core domain model`
- `test(security): validate tenant isolation`
- `docs(architecture): document execution boundaries`

## 6. Implementation increment checklist

Before coding: review scope, architecture, dependencies and acceptance criteria.

During coding: provide complete files, tests, Linux commands and documentation updates.

After coding: format, lint, test, inspect diff, verify security gate, update progress and commit.

## 7. Secrets

Never commit real secrets, private keys, GitHub tokens or local environment files. Provide safe example configuration and document secret injection separately.
