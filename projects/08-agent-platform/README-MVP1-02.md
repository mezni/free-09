# MVP1-02 — Domain Model & Clean Architecture

Apply this archive to the existing `agent-platform` repository. Extract its contents
into the repository root; do not create a nested repository directory.

Branch: `feature/01-domain-model`  
Version: `0.2.0`

## Included
- Initial `Agent` aggregate and lifecycle rules.
- `AgentId`, `TenantId`, `AgentName`, and `AgentDescription`.
- Domain exceptions.
- Application repository port and `CreateAgent` use case.
- Test-only in-memory repository.
- Domain unit tests and an architecture boundary test.

## Not included
No SQL persistence, migrations, RLS, HTTP routes, OIDC, MCP, policy engine, approval,
sandbox execution, GitHub integration, audit signing, or portal. The in-memory repository
is for tests only and must not be wired into production.

## Validate
```bash
uv sync --all-packages
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy apps/control-plane/src apps/runner/src apps/signer/src apps/cli/src
```
