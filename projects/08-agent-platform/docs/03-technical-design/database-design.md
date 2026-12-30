# Database Design — Agent Platform V0

**Status:** Logical design baseline; exact DDL is implemented incrementally.

## 1. Principles

- PostgreSQL is the V0 system of record.
- Tenant-owned tables use RLS with both `ENABLE ROW LEVEL SECURITY` and `FORCE ROW LEVEL SECURITY`.
- Application role is not owner, superuser or `BYPASSRLS`.
- Tenant context is set transaction-locally.
- Migrations are versioned and reproducible.
- Secrets are never stored as plain configuration values.

## 2. Candidate tables

| Table | Purpose | Tenant-scoped |
|---|---|---|
| `tenants` | Tenant identity and status | Deployment boundary |
| `user_identities` | Issuer/subject mapping | Depends on identity model |
| `tenant_memberships` | User membership and roles | Yes |
| `agents` | Logical agent identity and owner | Yes |
| `agent_revisions` | Immutable AgentSpec revisions and digest | Yes |
| `executions` | Execution aggregate state and correlation | Yes |
| `policy_decisions` | Decision evidence and policy version | Yes |
| `approvals` | Action-bound approval and consumption state | Yes |
| `outbox_events` | Durable events awaiting audit processing | Yes |
| `audit_events` | Ordered audit chain events | Yes |
| `audit_checkpoints` | Signed checkpoint metadata | Yes |

## 3. Key constraints

- Unique agent revision per agent.
- Unique `spec_digest` per immutable revision where appropriate.
- Unique execution identifier.
- Approval identifier unique.
- One-time approval consumption enforced with conditional update.
- Audit sequence unique within tenant.
- Outbox event identity unique to prevent duplicate processing.

## 4. Tenant context

Within each transaction, set a transaction-local tenant value only after identity and membership resolution. Never rely on a persistent session-level setting because pooled connections may be reused.

RLS policies must fail closed when tenant context is absent or invalid.

## 5. Approval atomicity

Consumption should be implemented as a conditional update that checks:
- approval ID;
- tenant;
- not previously consumed;
- not expired;
- expected action binding where applicable.

Exactly one concurrent transaction may update the row. A zero-row update is a rejection.

## 6. Outbox consistency

Write the business state change and its outbox event in the same transaction. A separate processing path appends the event to the audit chain. Processing must be idempotent.

## 7. Audit chain

Maintain per-tenant sequence and previous hash. Canonical event serialization must be deterministic and versioned. Store algorithm/version metadata needed for future verification.

## 8. Migrations and tests

Use a migration tool selected during MVP1-04. Tests must run against PostgreSQL, not an in-memory substitute, for RLS, transaction and concurrency guarantees.

## 9. Open decisions

Finalize exact columns, foreign keys, deletion/retention rules, partitioning needs and identity mapping during MVP1-04. Do not invent these details in application code before the schema is approved.
