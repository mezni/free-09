# PostgreSQL Tenant Isolation — MVP1-03

## Database roles

| Role | Purpose | RLS bypass |
|---|---|---|
| `agent_platform_owner` | Local schema migration/database owner | Owner role; never used by app |
| `agent_platform_app` | Runtime application connection | `NOSUPERUSER NOBYPASSRLS` |

The runtime role must not own protected tables, be a superuser, or have `BYPASSRLS`.
`FORCE ROW LEVEL SECURITY` makes table owners subject to policies in ordinary access,
but superusers and roles with `BYPASSRLS` still bypass RLS.

## Tenant context

Every tenant-scoped unit of work must:
1. Receive tenant identity from verified server-side identity context.
2. Start a database transaction.
3. execute `set_config('app.tenant_id', tenant_uuid, true)`.
4. Perform repository operations in that same transaction.
5. Commit/rollback, which clears the transaction-local setting.

The `true` parameter is essential: it makes the setting transaction-local and prevents
a tenant value from leaking through a pooled connection into a later request.

A connection without a tenant setting sees no tenant rows and cannot insert rows under
a tenant. The policy uses both `USING` and `WITH CHECK`.

## Operational caveats

- Migrations must use the owner connection; application runtime must use the app role.
- The bootstrap SQL and credentials are local-only examples.
- In production, provision roles/passwords outside source control and rotate secrets.
- Apply equivalent RLS policies to every tenant-owned table added in future migrations.
- RLS is defense in depth, not a replacement for application authorization.
- A database superuser can bypass RLS; protect DBA credentials and database network access.
- Never let clients choose `tenant_id` in request data.
