# Approval Workflow — Agent Platform V0

## 1. Purpose

Require a distinct authorized human to approve sensitive publication actions.

## 2. Separation of duties

Requester and approver are identified by `(issuer, subject)`. They must be different identities and members of the same tenant. Display names and email comparisons are insufficient.

## 3. Approval binding

Bind approval to:
- approval ID and execution ID;
- tenant ID;
- requester issuer/subject;
- approver issuer/subject;
- tool name;
- canonical arguments hash;
- repository ID;
- base branch and base SHA;
- server-computed patch SHA-256;
- resulting tree SHA;
- policy version;
- AgentSpec digest;
- expiry;
- consumed timestamp.

## 4. Approval process

1. Policy returns `REQUIRE_APPROVAL`.
2. Platform creates an approval request with immutable action evidence.
3. Authorized second user reviews the request.
4. Approval decision is recorded.
5. Before publication, platform revalidates identity, tenant, expiry, tree SHA, policy version and AgentSpec digest.
6. Approval is atomically consumed.
7. Publication proceeds only after successful consumption.

## 5. Atomic single-use

Use a conditional database update requiring `consumed_at IS NULL` and an unexpired approval, with tenant and action binding checks. Exactly one concurrent consumer may succeed.

A consumed approval is never reusable, even if Git push or PR creation fails. Recovery is a publication workflow concern, not approval reuse.

## 6. Rejection and expiry

Rejected and expired approvals cannot be consumed. Any change to bound action evidence requires a new approval.

## 7. Required tests

Self-approval, cross-tenant approver, expired approval, replay, concurrent consumption, changed tree SHA, changed policy version and changed AgentSpec digest.
