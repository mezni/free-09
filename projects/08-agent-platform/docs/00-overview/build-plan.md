# Build Plan — Agent Platform

**Version:** 1.0  
**Status:** V0 baseline  
**Initial progress:** All MVP1 steps are `NOT_STARTED`.

## 1. Goal

Deliver one complete workflow:

`Submit Patch → Policy Check → Sandbox Test → Second-User Approval → GitHub PR → Audit Verification`

The platform complements VS Code and GitHub Copilot. It governs only actions mediated through its interfaces; it does not claim to intercept every local IDE or terminal action.

## 2. Delivery rules

Every increment must include:
- objective and dependencies;
- files created/modified;
- implementation and tests;
- security implications and verification;
- documentation update;
- Linux commands using `uv`;
- Git commit message;
- explicit acceptance criteria.

Statuses: `NOT_STARTED`, `IN_PROGRESS`, `BLOCKED`, `IMPLEMENTED`, `VALIDATED`, `DEFERRED`. File existence is not validation.

## 3. Roadmap

| Step | Scope | Acceptance outcome |
|---|---|---|
| MVP1-01 | Repository Foundation | uv workspace, app skeletons, config, CI and docs |
| MVP1-02 | Domain Foundation | entities, value objects, enums and exceptions |
| MVP1-03 | Application Foundation | use cases, ports and composition boundaries |
| MVP1-04 | PostgreSQL Persistence | schema, migrations and transactions |
| MVP1-05 | Tenant Isolation | forced RLS and tenant transaction context |
| MVP1-06 | Mock OIDC | token verification and identity context |
| MVP1-07 | AgentSpec Contract | YAML schema and validation |
| MVP1-08 | Agent Registry | revisions and immutable spec digest |
| MVP1-09 | Registry Authorization | ownership, visibility and kill switch |
| MVP1-10 | Policy Engine | deterministic decision model |
| MVP1-11 | Authorization Rules | tenant, role, tool and repository checks |
| MVP1-12 | Security Guardrails | SoD, limits and policy versioning |
| MVP1-13 | HTTP API | authenticated endpoints |
| MVP1-14 | MCP Gateway | MCP tools inside Control Plane |
| MVP1-15 | IDE Integration | VS Code/Copilot discovery and invocation |
| MVP1-16 | Execution Domain | aggregate and state transitions |
| MVP1-17 | Patch Submission | request contract and validation |
| MVP1-18 | Git Worktree | controlled patch application and base SHA |
| MVP1-19 | Tree Integrity | server-computed patch hash and tree SHA |
| MVP1-20 | Runner Foundation | separate process and job contract |
| MVP1-21 | Sandbox Image | pinned non-root image |
| MVP1-22 | Sandbox Execution | constrained Docker execution |
| MVP1-23 | Result Collection | bounded logs and results |
| MVP1-24 | Approval Domain | action-bound approval model |
| MVP1-25 | Approval API | request and decision endpoints |
| MVP1-26 | Separation of Duties | distinct requester and approver |
| MVP1-27 | Single-use Approval | atomic consumption and replay protection |
| MVP1-28 | GitHub App | short-lived installation tokens |
| MVP1-29 | Branch Publication | push to `agent/<run_id>` without force |
| MVP1-30 | Pull Request | PR creation and idempotent recovery |
| MVP1-31 | Publication Revalidation | recheck policy, approval and tree SHA |
| MVP1-32 | Audit Events | transactional outbox |
| MVP1-33 | Hash Chain | ordered event chain |
| MVP1-34 | Signer Process | separate signer and checkpoints |
| MVP1-35 | Offline Verifier | verify sequence, hashes and signatures |
| MVP1-36 | Tenant Security Tests | cross-tenant and transaction tests |
| MVP1-37 | Authorization Tests | roles, tools and repository denial |
| MVP1-38 | Approval Tests | replay, expiry, self-approval and concurrency |
| MVP1-39 | Patch/Sandbox Tests | path, symlink, submodule and isolation tests |
| MVP1-40 | GitHub Security Tests | branch, token and publication controls |
| MVP1-41 | Audit Security Tests | tampering and checkpoint verification |
| MVP1-42 | Demo Environment | reproducible local environment |
| MVP1-43 | End-to-End Workflow | complete patch-to-PR demonstration |
| MVP1-44 | Operational Docs | setup and troubleshooting |
| MVP1-45 | V0 Acceptance | full acceptance suite and release |

## 4. Security gates

- SG-01: RLS enabled and forced; application role cannot bypass it.
- SG-02: registry ownership, tenant and immutable revision checks.
- SG-03: verified identity, tenant context and tool authorization at gateway.
- SG-04: safe paths, forbidden-file checks and controlled worktree.
- SG-05: sandbox has no network, secrets, DB or GitHub access.
- SG-06: distinct requester/approver in same tenant.
- SG-07: atomic single-use approval.
- SG-08: revalidate policy, approval and tree before publication.
- SG-09: audit chain and signed checkpoint verification.
- SG-10: adversarial and end-to-end acceptance tests.

A gate requires executable tests or a documented verification procedure, not code inspection alone.

## 5. V0 acceptance

V0 requires a reproducible Linux demo showing agent discovery, patch submission, policy evaluation, sandbox tests, second-user approval, GitHub PR creation, trace inspection and independent audit verification.

## 6. Future releases

Potential V1: Entra ID, KMS/HSM, external immutable audit storage and production deployment profiles.

Potential V2: expanded catalog, team administration and additional client integrations.

Potential V3: server-side orchestration and framework adapters.

Potential V4: governed BI agents and data integrations.

These are not V0 implementation commitments.
