# Execution Lifecycle — Agent Platform V0

## 1. Purpose

Execution is the aggregate coordinating a patch request from submission through policy evaluation, sandbox testing, approval and publication.

## 2. Candidate states

```text
SUBMITTED
   |
VALIDATING
   |----> REJECTED
   |
POLICY_CHECKED
   |----> DENIED
   |
TESTING
   |----> TEST_FAILED
   |
AWAITING_APPROVAL
   |----> APPROVAL_REJECTED
   |----> APPROVAL_EXPIRED
   |
APPROVED
   |
PUBLISHING
   |----> PR_PENDING
   |----> PUBLISHED
   |
COMPLETED
```

This is a proposed state vocabulary. Final states and transitions must be implemented as explicit domain rules in MVP1-16.

## 3. Transition rules

- Every transition has a permitted source state.
- Invalid transitions raise a domain error.
- A failed or timed-out test cannot enter approval.
- Approval must be consumed before publication.
- Publication requires fresh policy and integrity checks.
- A push success with PR creation failure enters recoverable `PR_PENDING`.
- Recovery checks whether the remote branch and PR already exist before retrying.

## 4. Execution evidence

Track:
- requester and tenant;
- agent revision and digest;
- repository and base branch/SHA;
- patch hash;
- resulting tree SHA;
- policy decision and version;
- sandbox job/result;
- approval reference;
- publication branch/commit/PR;
- audit correlation IDs.

## 5. Idempotency

Define idempotency keys for externally retried submission and publication operations. Duplicate requests must not create multiple approvals or unintended branches/PRs.

## 6. Audit

Every meaningful state transition and refusal emits an auditable event. State changes and outbox records commit atomically.
