# MVP1-03 — PostgreSQL Persistence & Tenant Isolation

**Version:** 0.3.0  
**Branch:** `feature/02-postgres-rls`

Apply this archive to the existing `agent-platform` repository root. It is an incremental
overlay for MVP1-01 and MVP1-02; it is not a replacement repository.

## Delivered

- SQLAlchemy persistence model for the `agents` table.
- Alembic migration with tenant-scoped PostgreSQL Row-Level Security.
- `ENABLE ROW LEVEL SECURITY` and `FORCE ROW LEVEL SECURITY`.
- Runtime DB role separated from migration/database owner.
- Transaction-scoped tenant context via PostgreSQL `set_config(..., true)`.
- Tenant-scoped SQLAlchemy repository adapter.
- Database session and transaction helpers.
- Unit tests for tenant context handling and repository mapping.
- Optional PostgreSQL integration test.

## Important security model

- Migrations run with `DATABASE_MIGRATION_URL`, using the database owner.
- Application runtime uses `DATABASE_URL`, using the restricted `agent_platform_app` role.
- The application role is `NOSUPERUSER NOBYPASSRLS` and is not the table owner.
- RLS is forced on `agents`.
- RLS policy reads `current_setting('app.tenant_id', true)`.
- Tenant context is transaction-local and must be set inside every tenant-scoped transaction.
- Never expose a generic database session to an HTTP/MCP handler without tenant context.
- The tenant UUID passed to `tenant_transaction` must come from verified server-side identity
  context. MVP1-03 does not implement OIDC or tenant resolution.

The local bootstrap SQL is for disposable development databases only. In a managed or
production environment, provision roles and secrets through the platform's approved
database/secret-management process.

## Apply

From the repository root:

```bash
git checkout -b feature/02-postgres-rls
unzip -o ~/Downloads/agent-platform-mvp1-03.zip -d .
uv sync --all-packages
cp .env.example .env  # only if you do not already have .env
```

If `.env` already exists, add/update the variables shown in `.env.example` manually.
Do not overwrite local secrets blindly.

Start PostgreSQL:

```bash
docker compose -f infra/docker-compose.yml up -d postgres
```

Apply migrations:

```bash
uv run --package agent-platform-control-plane alembic -c apps/control-plane/alembic.ini upgrade head
```

Run checks:

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy apps/control-plane/src apps/runner/src apps/signer/src apps/cli/src
```

The PostgreSQL integration test is enabled only when `TEST_DATABASE_URL` points to a
disposable test database. Never point it at production.

## Local database reset

This destroys the local PostgreSQL volume and all data in it:

```bash
docker compose -f infra/docker-compose.yml down -v
docker compose -f infra/docker-compose.yml up -d postgres
uv run --package agent-platform-control-plane alembic -c apps/control-plane/alembic.ini upgrade head
```

## Not included

No OIDC, tenant-claim mapping, tenant administration, API endpoints for agent CRUD,
authorization policy engine, MCP, approval workflow, sandbox execution, GitHub integration,
or audit signing.
