# Execution Persistence

**Version:** 0.1.0  
**Status:** MVP1 implementation

## Storage

Execution records are stored in PostgreSQL in the `executions` table.

The table contains:

- Execution identifier
- Tenant and team identifiers
- Agent and agent-version identifiers
- Requesting user identifier
- Execution status
- Creation, start and completion timestamps
- Failure reason

## Isolation

Repository queries are scoped by tenant ID.

List operations additionally require an explicit set of team IDs. The
application service derives this scope from the authenticated actor's
team memberships and permissions.

The repository does not trust tenant or team identifiers supplied by API
request bodies.

## Migrations

Alembic manages the database schema.

Apply migrations:

    uv run alembic -c backend/alembic.ini upgrade head

Inspect the current revision:

    uv run alembic -c backend/alembic.ini current

## Current limitations

- Agent and agent-version records remain in memory.
- Execution creation is persisted, but execution dispatch is not implemented.
- Runtime status updates will be introduced with the execution runtime.
- PostgreSQL row-level security is not yet enabled. Tenant/team isolation
  is currently enforced by application authorization and repository queries.
