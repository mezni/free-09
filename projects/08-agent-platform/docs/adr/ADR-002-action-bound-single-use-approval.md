# ADR-002 — Action-Bound Single-Use Approval

**Status:** Accepted for V0

## Context

A generic approval can be replayed or reused after the underlying patch, repository, policy or execution context changes.

## Decision

Approval is bound to the exact execution action and server-generated evidence, including requester/approver, tenant, tool, canonical arguments hash, repository, base SHA, patch hash, tree SHA, policy version, AgentSpec digest and expiry.

Consumption is atomic and single-use. Requester and approver must be distinct identities in the same tenant.

## Consequences

- Any material action/evidence change requires a new approval.
- A consumed approval is not reusable after publication failure.
- Publication recovery is idempotent and separate from approval consumption.
