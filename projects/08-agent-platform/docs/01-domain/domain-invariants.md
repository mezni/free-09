# Domain Invariants — Agent Platform

These invariants must be enforced by domain/application logic and, where appropriate, database constraints.

## Agent and revision
1. An AgentSpec must pass schema and semantic validation before registration.
2. A published revision is immutable.
3. `spec_digest` is computed by the platform over canonical content.
4. Agent declarations cannot grant permissions or disable mandatory controls.
5. A disabled agent cannot initiate new executions.

## Identity and tenant
6. Identity is derived only from a verified token.
7. Tenant context is resolved server-side.
8. Tenant-scoped data access is constrained by PostgreSQL RLS.
9. Requester and approver belong to the same tenant.
10. Requester and approver identities are distinct.

## Execution
11. State transitions are explicit and validated.
12. A patch is tied to a repository, base branch and base SHA.
13. Patch hash and resulting tree SHA are computed by the server.
14. Failed or timed-out sandbox tests cannot proceed to approval.
15. A caller cannot choose arbitrary sandbox image, mounts, command or flags.

## Approval
16. Approval binds to the exact action and evidence.
17. Approval expires.
18. Approval can be consumed at most once.
19. Concurrent consumers cannot both succeed.
20. Consumed approval is never reusable, including after a failed push.
21. Publication revalidates identity, tenant, expiry, policy version, AgentSpec digest and tree SHA.

## GitHub
22. Publication targets only `agent/<run_id>`.
23. Publication never force-pushes.
24. Base branches remain protected and require human review.
25. Forbidden paths and repository metadata changes are rejected or escalated according to policy.

## Audit
26. Significant decisions, state changes and refusals are auditable.
27. Outbox event and corresponding business state change commit atomically.
28. Audit chain sequence and hash links are verifiable.
29. Signer private key is unavailable to Control Plane.
30. V0 guarantees are described as tamper-evident, not WORM.
