# Domain and Data Model — Agent Platform

**Status:** Proposed V0 domain baseline

## 1. Domain map

V0 contains four principal business contexts:
- Registry
- Policy
- Execution
- Audit

Identity and tenant context are cross-cutting platform concerns. GitHub, PostgreSQL, Docker and local storage are infrastructure integrations, not domain authorities.

## 2. Core concepts

### Agent
A governed logical capability with an owner, lifecycle state and one or more immutable revisions.

### AgentRevision
An immutable validated AgentSpec snapshot. It includes revision identity, content and server-computed `spec_digest`.

### Execution
An aggregate representing one requested operation. It tracks requester, tenant, agent revision, repository target, patch evidence, policy result, sandbox result, approval and publication status.

### Approval
A time-limited authorization for one exact action. It binds the execution and tenant to requester/approver identities, tool, canonical arguments, repository, base commit, patch hash, tree SHA, policy version and AgentSpec digest.

### PolicyDecision
A deterministic result such as `ALLOW`, `DENY` or `REQUIRE_APPROVAL`, including policy version and machine-readable reasons.

### AuditEvent
An immutable event describing a significant state transition, security decision or refusal. It has tenant scope, event identity, timestamp and canonical payload.

### SignedCheckpoint
A signed commitment to a tenant audit sequence and chain hash, produced by the separate Signer.

## 3. Aggregate boundaries

- `Agent` is the consistency boundary for lifecycle and revision registration.
- `Execution` is the consistency boundary for execution state transitions and associated workflow decisions.
- `Approval` is consumed atomically and cannot be reused.
- Audit chain append ordering is controlled by a single writer per tenant.

Do not create cross-aggregate database transactions without a documented consistency requirement. Use explicit application workflows and outbox events where appropriate.

## 4. Identity and tenant

Identity key: `(issuer, subject)`. Tenant membership and roles are resolved server-side from verified claims or a server-side mapping.

Tenant ID is never accepted as an authorization fact from client input.

## 5. Suggested persistence entities

- `tenants`
- `users` or identity mapping records
- `tenant_memberships`
- `agents`
- `agent_revisions`
- `executions`
- `policy_decisions`
- `approvals`
- `outbox_events`
- `audit_events`
- `audit_checkpoints`

Exact columns, indexes, retention and migration strategy are specified in `03-technical-design/database-design.md`.

## 6. Domain events

Candidate events:
- `AgentRegistered`
- `AgentRevisionCreated`
- `AgentDisabled`
- `ExecutionSubmitted`
- `PolicyEvaluated`
- `SandboxStarted`
- `SandboxCompleted`
- `ApprovalRequested`
- `ApprovalGranted`
- `ApprovalRejected`
- `ApprovalConsumed`
- `PublicationStarted`
- `PullRequestCreated`
- `ExecutionFailed`
- `AuditCheckpointSigned`

Event names and payload schemas must be versioned before they become external contracts.

## 7. Open design points

Before implementation, confirm exact execution states, AgentSpec schema, role names, retention policy and whether policy decisions are persisted as first-class records or embedded evidence.
