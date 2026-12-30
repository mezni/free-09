# Database Design

| Field | Value |
|---|---|
| Document ID | AP-DATA-001 |
| Version | 1.0.0 |
| Status | Draft |
| Owner | Data / Architecture |
| Last updated | 2026-12-28 |

## 1. Database objectives

PostgreSQL is the initial system of record for platform metadata, execution state, authorization relationships, approvals, artifacts metadata, and audit evidence. Large binary artifacts may be stored in object storage with database metadata and immutable references.

MVP 0's simulated insurance business database is separate from the platform metadata database.

## 2. Design principles

- UUID primary keys for externally referenced entities.
- UTC timestamps (`timestamptz`).
- Explicit tenant scope on tenant-owned records.
- Team scope on team-owned records.
- Foreign keys and uniqueness constraints for integrity.
- Optimistic concurrency or explicit state-transition validation where needed.
- No secrets stored in plaintext.
- Audit events are append-only.
- Migrations run with a dedicated migration identity, not the runtime role.

## 3. Initial logical entities

| Entity | Purpose | Scope |
|---|---|---|
| tenants | Enterprise boundary | Global identity |
| users | Platform user mapping | Global identity / tenant memberships |
| teams | Workspace within tenant | Tenant |
| team_memberships | User-team membership and role | Tenant + team |
| agents | Logical agent identity | Tenant or platform catalog |
| agent_versions | Immutable published package/version | Tenant/team |
| agent_permissions | Audience and invocation permissions | Tenant/team |
| integrations | Provider configuration references | Tenant/team |
| executions | Durable execution record | Tenant/team |
| execution_events | Ordered execution timeline | Tenant/team |
| tool_invocations | Tool request/decision/result metadata | Tenant/team |
| approvals | Approval request and decision | Tenant/team |
| artifacts | Generated artifact metadata and storage reference | Tenant/team |
| audit_events | Append-only audit evidence | Tenant |
| cost_records | Provider-reported/measured/estimated usage | Tenant/team |

## 4. Important relationships

- A tenant has many teams and users through memberships.
- An agent has one or more immutable versions.
- An execution references exactly one resolved agent version and one initiating principal.
- An execution has ordered events, tool invocations, artifacts, and cost records.
- An approval references an execution and exact action digest.
- An artifact references its originating execution and publication state.
- Audit events reference actor, scope, action, target, and correlation identifiers.

## 5. Execution record minimum fields

`id`, `tenant_id`, `team_id`, `initiated_by`, `agent_id`, `agent_version_id`, `status`, `idempotency_key`, `request_digest`, `created_at`, `started_at`, `finished_at`, `trace_id`, `error_code`.

Uniqueness should prevent duplicate submission for the same relevant idempotency scope.

## 6. Approval record minimum fields

`id`, `tenant_id`, `team_id`, `execution_id`, `action_type`, `action_digest`, `agent_version_id`, `policy_version`, `requested_by`, `approved_by`, `status`, `expires_at`, `decided_at`, `reason`.

For high-risk operations, enforce Separation of Duties: the approver cannot be the initiator. Before performing the action, recompute the action digest and compare it to the approved digest.

## 7. PostgreSQL roles

- `platform_migrator`: schema migration/ownership operations; never used by application runtime.
- `platform_runtime`: ordinary API/worker access; least privilege; no `BYPASSRLS`.
- `platform_audit_writer`: insert-only audit event permissions.
- `platform_audit_reader`: read-only audit evidence access.
- `platform_admin`: tightly controlled operational administration.

Use `FORCE ROW LEVEL SECURITY` on tenant-scoped tables where appropriate. Table ownership and role grants must be reviewed so runtime cannot bypass policies.

## 8. RLS and connection pooling

Set tenant context transaction-locally, not as a persistent connection setting. Ensure rollback/commit and pool reuse cannot leak context. Test alternating tenants through the same connection pool. Apply tenant predicates in repositories in addition to RLS.

## 9. Migration and operational rules

- Alembic manages schema changes.
- Migrations are forward-only in normal deployment; rollback strategy is documented per migration.
- Migration credentials are supplied out of band.
- Runtime startup must not silently run schema migrations using runtime credentials.
- Backups, restore testing, retention, and data deletion policies must be defined before production.

## 10. MVP sequencing

MVP 0 database is synthetic insurance data and local identity fixtures. MVP 1 creates the platform metadata schema, roles, tenant context, RLS baseline, executions, events, and artifacts metadata. MVP 2 extends governance and cost entities. MVP 3 adds BI metadata and data access controls.
