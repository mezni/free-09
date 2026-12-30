# Multi-Tenancy and Workspace Isolation

| Field | Value |
|---|---|
| Document ID | AP-ARCH-003 |
| Version | 1.0.0 |
| Status | Draft |
| Owner | Architecture / Security |
| Last updated | 2026-12-28 |

## 1. Models

The platform supports:
- **Dedicated deployment:** a customer's platform instance and infrastructure are dedicated to that customer.
- **Logical multi-tenant deployment:** tenants share platform infrastructure while data and operations are isolated by tenant context and authorization.

A deployment may be configured for one tenant while retaining the same tenant-scoped contracts and controls.

## 2. Tenant and team model

- Tenant represents the enterprise/customer boundary.
- Team represents a workspace or organizational boundary within a tenant, such as App or BI.
- Users may belong to multiple teams where explicitly granted.
- Resources may be tenant-owned or team-scoped.
- Agent visibility and invocation are determined by publication audience, tenant/team membership, and policy.

## 3. Context resolution

The authenticated principal is mapped to a platform identity. The server resolves tenant and team memberships from trusted platform data. A request's supplied `tenant_id` or `team_id` is a selector at most; it is never authorization evidence.

Every domain operation must receive an explicit, validated authorization context. Avoid implicit global context and avoid passing raw client IDs through layers without validation.

## 4. Database controls

Tenant-owned tables include `tenant_id`; team-scoped tables include `team_id` where applicable. Use PostgreSQL Row-Level Security for defense in depth.

Required role separation:
- `platform_migrator`: schema owner/migration role, not used by runtime.
- `platform_runtime`: least-privilege application role, no `BYPASSRLS`.
- `platform_audit_writer`: insert-only permissions for designated audit append operations.
- `platform_audit_reader`: read-only audit access.
- `platform_admin`: tightly controlled operational administration, not used for ordinary requests.

Apply `FORCE ROW LEVEL SECURITY` where appropriate so table owners are subject to policies. Runtime connections must set tenant context transaction-locally and clear it reliably. Connection-pool reuse must not leak one request's tenant context into another.

## 5. Authorization layers

1. API authentication and authorization.
2. Domain-level policy checks for resource and action.
3. Repository queries scoped by validated tenant/team context.
4. Database RLS as defense in depth.
5. Connector-level resource allowlists and external provider permissions.
6. Sandbox isolation and credential scoping.

A database policy is not a substitute for domain authorization, and domain authorization is not a substitute for RLS.

## 6. Isolation requirements

- Cross-tenant reads and writes are denied.
- Cross-team access is denied unless an explicit policy grants it.
- Agent invocation, execution lookup, artifact download, trace streaming, approvals, and integration access all enforce the same scope.
- Background jobs carry immutable tenant/team execution context and revalidate it before side effects.
- Cache keys include tenant and relevant authorization scope.
- Search indexes and knowledge retrieval enforce source permissions before returning content.

## 7. Validation

Test positive and negative cases for every tenant-owned resource type. Include connection-pool reuse tests that alternate tenant A and tenant B on the same pool. Verify runtime role cannot bypass RLS, audit reader cannot write, and audit writer cannot update/delete existing events.
