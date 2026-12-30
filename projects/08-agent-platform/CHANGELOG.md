# Changelog

## 0.1.0 — MVP1-01

- Established the uv monorepo workspace and package boundaries.
- Added FastAPI health endpoint and typed settings.
- Added PostgreSQL local development service.
- Added baseline tests, Ruff, Mypy, and CI.

## 0.2.0

- Added initial Agent aggregate and lifecycle.
- Added AgentId and TenantId value types.
- Added AgentName and AgentDescription validation.
- Added application repository port and CreateAgent use case.
- Added test-only in-memory repository.
- Added domain unit tests and architecture boundary test.

## 0.3.0

- Added SQLAlchemy persistence mapping for Agent.
- Added Alembic migration and PostgreSQL tenant RLS policy.
- Added restricted runtime-role bootstrap for local Compose.
- Added transaction-local tenant context helper.
- Added SQLAlchemy Agent repository adapter.
- Added unit tests and optional PostgreSQL RLS integration test.

