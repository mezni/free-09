# MVP1-01 — Repository Foundation

**Version:** 0.1.0  
**Branch:** `feature/00-project-foundation`

## Objective

Create a reproducible, testable monorepo foundation with explicit process boundaries.
No agent execution or authorization capability is delivered in this increment.

## Deliverables

1. Root `uv` workspace.
2. Four independent Python packages: Control Plane, Runner, Signer, CLI.
3. FastAPI `/health` endpoint.
4. Typed environment configuration.
5. PostgreSQL local development service.
6. Baseline tests, Ruff, Mypy, and GitHub Actions CI.
7. Developer setup instructions.

## Acceptance criteria

- `uv sync --all-packages` completes successfully.
- Control Plane starts locally with Uvicorn.
- `GET /health` returns HTTP 200 and `status=ok`.
- `uv run pytest` passes.
- Ruff lint and format checks pass.
- Mypy passes for all four package source trees.
- PostgreSQL starts and reports healthy when Docker is available.

## Explicit non-goals

Registry, AgentSpec, policy engine, MCP, OIDC, RLS, patch ingestion,
sandboxing, approval, GitHub App integration, audit chain/signing, portal,
and LLM integration.
