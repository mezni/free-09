# Build Plan — Agent Platform

**Project:** `agent-platform`  
**Document:** `docs/00-overview/build-plan.md`  
**Version:** 1.0  
**Status:** Baseline — V0  
**Architecture:** Modular Monolith + Clean Architecture  
**Implementation approach:** Incremental, security-first, vertical-slice delivery

---

## 1. Purpose

This document defines the implementation roadmap for Agent Platform V0.

The objective is to build a working, secure and demonstrable agent governance platform through small, verifiable increments.

The plan prioritizes one complete business workflow over a large collection of partially implemented platform capabilities.

The V0 target is:

**Submit Patch → Policy Check → Sandbox Test → Second-User Approval → GitHub PR → Audit Verification**

At the end of V0, a developer must be able to:

1. Define a declarative agent.
2. Discover and use the agent through VS Code and GitHub Copilot.
3. Submit a patch through the platform's MCP interface.
4. Have the platform validate the request and evaluate policies.
5. Execute tests in an isolated sandbox.
6. Obtain approval from a different authorized user.
7. Publish the approved changes through a GitHub App.
8. Inspect the execution trace and audit evidence.
9. Verify the integrity of the audit chain independently.

## 2. Delivery Principles

### 2.1 Incremental implementation

Each increment must produce a working and testable result.

Do not implement future capabilities before the current increment is validated.

### 2.2 Security before functionality

Security controls are part of the initial design, not a final hardening activity.

Tenant isolation, authorization, approval integrity, sandbox isolation and auditability must be tested as their respective capabilities are introduced.

### 2.3 Explicit architecture boundaries

The implementation follows:

- Modular Monolith for the Control Plane.
- Clean Architecture inside business contexts.
- Explicit application ports and adapters.
- Separate Runner process.
- Separate Signer process.
- PostgreSQL as the V0 persistence layer.

### 2.4 No premature infrastructure

V0 excludes:

- Redis.
- Message broker.
- Web portal.
- Generalized multi-agent orchestration.
- Server-side LLM calls.
- Kubernetes.
- Cloud deployment infrastructure.
- External KMS/HSM.

### 2.5 Definition of done

An increment is complete only when:

- Its implementation is functional.
- Its tests pass.
- Its security requirements are validated.
- Its documentation is updated.
- Its Git commit is created.
- Its acceptance criteria are demonstrably satisfied.

---

## 3. V0 Scope

### Included capabilities

| Capability | V0 |
|---|---|
| Declarative AgentSpec | Yes |
| Agent Registry | Yes |
| VS Code / Copilot MCP integration | Yes |
| HTTP Control Plane API | Yes |
| Mock OIDC authentication | Yes |
| Tenant isolation using PostgreSQL RLS | Yes |
| Deterministic Policy Engine | Yes |
| Patch validation | Yes |
| GitHub App integration | Yes |
| Isolated Docker sandbox | Yes |
| Human approval | Yes |
| Single-use approval enforcement | Yes |
| Execution lifecycle | Yes |
| Audit hash chain | Yes |
| Separate checkpoint signer | Yes |
| Offline audit verification | Yes |
| Web portal | No |
| BI agent | No |
| Server-side LLM execution | No |

### V0 deployment model

A single client deployment contains:

- One Control Plane application.
- One Runner process.
- One Signer process.
- One PostgreSQL database.
- Local artifact and audit storage.
- On-demand sandbox containers.

A client receives a dedicated deployment. Teams inside the deployment are isolated through tenant boundaries.

---

## 4. Implementation Roadmap

<text-placeholder />

### Phase 00 — Repository Foundation

**Objective:** Establish a reproducible development environment and enforce the repository conventions.

| Step | Scope | Deliverable |
|---|---|---|
| MVP1-01 | Repository Foundation | Monorepo, uv workspace, initial CI and project documentation |

### Phase 01 — Core Domain and Architecture

**Objective:** Establish the domain model and enforce Clean Architecture boundaries.

| Step | Scope | Deliverable |
|---|---|---|
| MVP1-02 | Domain Foundation | Core entities, value objects, enums and domain exceptions |
| MVP1-03 | Application Foundation | Use-case structure, ports and dependency injection contracts |

### Phase 02 — Persistence and Identity

**Objective:** Establish tenant isolation and authenticated identity.

| Step | Scope | Deliverable |
|---|---|---|
| MVP1-04 | PostgreSQL Persistence | Database schema, migrations and transaction management |
| MVP1-05 | Tenant Isolation | RLS policies, tenant transaction context and isolation tests |
| MVP1-06 | Mock OIDC | Token validation, identity context and role mapping |

### Phase 03 — Agent Management

**Objective:** Introduce declarative agent definitions and controlled lifecycle management.

| Step | Scope | Deliverable |
|---|---|---|
| MVP1-07 | AgentSpec Contract | YAML schema and validation |
| MVP1-08 | Agent Registry | Agent registration, revisions and immutable `spec_digest` |
| MVP1-09 | Registry Authorization | Ownership, visibility, access rules and kill switch |

### Phase 04 — Governance and Policy

**Objective:** Make the platform authoritative for security decisions.

| Step | Scope | Deliverable |
|---|---|---|
| MVP1-10 | Policy Engine Foundation | Deterministic policy evaluation |
| MVP1-11 | Authorization Rules | Tenant, role, tool and repository authorization |
| MVP1-12 | Security Guardrails | Separation of duties, request limits and policy versioning |

### Phase 05 — MCP and API Gateway

**Objective:** Allow external IDE clients to interact with platform capabilities.

| Step | Scope | Deliverable |
|---|---|---|
| MVP1-13 | HTTP API | Authenticated Control Plane endpoints |
| MVP1-14 | MCP Gateway | MCP server integrated into Control Plane |
| MVP1-15 | IDE Integration | VS Code / GitHub Copilot configuration and end-to-end discovery |

### Phase 06 — Execution and Patch Processing

**Objective:** Implement a controlled execution lifecycle and safe patch processing.

| Step | Scope | Deliverable |
|---|---|---|
| MVP1-16 | Execution Domain | Execution aggregate and validated state transitions |
| MVP1-17 | Patch Submission | Patch contract, validation and request limits |
| MVP1-18 | Git Worktree | Controlled patch application and base SHA verification |
| MVP1-19 | Tree Integrity | Server-computed patch hash and resulting tree SHA |

### Phase 07 — Isolated Sandbox

**Objective:** Execute tests without exposing platform infrastructure or credentials.

| Step | Scope | Deliverable |
|---|---|---|
| MVP1-20 | Runner Foundation | Separate Runner process and validated job contract |
| MVP1-21 | Sandbox Image | Pinned, non-root sandbox image |
| MVP1-22 | Sandbox Execution | Restricted Docker execution |
| MVP1-23 | Result Collection | Bounded logs, reports and execution outcomes |

### Phase 08 — Approval Workflow

**Objective:** Introduce human authorization for sensitive operations.

| Step | Scope | Deliverable |
|---|---|---|
| MVP1-24 | Approval Domain | Approval model and action-bound approval contract |
| MVP1-25 | Approval API | Approval request and decision endpoints |
| MVP1-26 | Separation of Duties | Requester and approver identity separation |
| MVP1-27 | Single-use Enforcement | Atomic approval consumption and replay protection |

### Phase 09 — GitHub Publication

**Objective:** Publish only validated and approved changes.

| Step | Scope | Deliverable |
|---|---|---|
| MVP1-28 | GitHub App | App authentication and short-lived installation tokens |
| MVP1-29 | Branch Publication | Push to `agent/<run_id>` without force push |
| MVP1-30 | Pull Request | Create PR and support idempotent recovery |
| MVP1-31 | Publication Security | Revalidate approval, policy and tree integrity before publication |

### Phase 10 — Audit and Evidence

**Objective:** Provide independently verifiable execution evidence.

| Step | Scope | Deliverable |
|---|---|---|
| MVP1-32 | Audit Events | Structured events and transactional outbox |
| MVP1-33 | Hash Chain | Ordered events and hash-chain integrity |
| MVP1-34 | Signer Process | Separate signing process and checkpoint generation |
| MVP1-35 | Offline Verifier | Independent verification of sequence, hashes and signatures |

### Phase 11 — Security Validation

**Objective:** Validate the complete V0 security model through adversarial scenarios.

| Step | Scope | Deliverable |
|---|---|---|
| MVP1-36 | Tenant Isolation Tests | Cross-tenant access and transaction-context tests |
| MVP1-37 | Authorization Tests | Unauthorized tools, roles and repository access |
| MVP1-38 | Approval Security Tests | Replay, expiry, self-approval and concurrent consumption |
| MVP1-39 | Patch and Sandbox Tests | Path traversal, symlink, submodule and sandbox escape-oriented tests |
| MVP1-40 | GitHub Security Tests | Protected branch, token permissions and publication checks |
| MVP1-41 | Audit Security Tests | Tampering, missing events and checkpoint verification |

### Phase 12 — V0 Demonstration

**Objective:** Demonstrate the complete vertical slice.

| Step | Scope | Deliverable |
|---|---|---|
| MVP1-42 | Demo Environment | Reproducible local environment |
| MVP1-43 | End-to-End Workflow | Complete patch-to-PR workflow |
| MVP1-44 | Operational Documentation | Installation, execution, troubleshooting and verification guide |
| MVP1-45 | V0 Acceptance | Final acceptance test and V0 release |

---

## 5. Dependency Graph

The roadmap follows this dependency order:

```mermaid
flowchart TD
    A["MVP1-01 Repository Foundation"]
    B["MVP1-02/03 Domain & Application"]
    C["MVP1-04/05 Persistence & RLS"]
    D["MVP1-06 Mock OIDC"]
    E["MVP1-07/08/09 Agent Registry"]
    F["MVP1-10/11/12 Policy Engine"]
    G["MVP1-13/14/15 HTTP & MCP Gateway"]
    H["MVP1-16/17/18/19 Execution & Patch"]
    I["MVP1-20/21/22/23 Sandbox"]
    J["MVP1-24/25/26/27 Approval"]
    K["MVP1-28/29/30/31 GitHub"]
    L["MVP1-32/33/34/35 Audit"]
    M["MVP1-36 to 41 Security Validation"]
    N["MVP1-42 to 45 V0 Demonstration"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    H --> L
    K --> L
    L --> M
    M --> N
```

Some work can be developed in parallel after its contracts and dependencies are stable. However, the final integration sequence must preserve the dependency order.

---

## 6. Security Gates

Security validation is performed continuously, not only in Phase 11.

| Gate | Required before | Validation |
|---|---|---|
| SG-01 | Persistence completion | RLS enabled and forced; application role cannot bypass RLS |
| SG-02 | Registry publication | Ownership, tenant and immutable revision checks |
| SG-03 | MCP exposure | Verified identity, tenant context and tool authorization |
| SG-04 | Patch processing | Safe paths, no forbidden files, controlled worktree |
| SG-05 | Sandbox execution | No network, secrets, DB or GitHub access |
| SG-06 | Approval | Different requester/approver identities; same tenant |
| SG-07 | Approval consumption | Atomic single-use semantics |
| SG-08 | GitHub publication | Revalidation of policy, approval and tree SHA |
| SG-09 | Audit completion | Hash-chain and signed checkpoint verification |
| SG-10 | V0 release | Full adversarial and acceptance test suite |

A security gate cannot be marked complete based only on code inspection. It requires executable tests or a documented verification procedure.

---

## 7. Increment Delivery Convention

Every implementation step follows the same structure.

### 7.1 Before implementation

- Confirm the step's objective.
- Review relevant architecture decisions.
- Identify dependencies.
- Define files to create or modify.
- Define acceptance criteria.
- Identify security implications.

### 7.2 During implementation

- Provide Linux commands.
- Use `uv` for Python environment and dependency operations.
- Implement complete files rather than disconnected snippets.
- Respect Clean Architecture boundaries.
- Add tests alongside the implementation.
- Update documentation where needed.

### 7.3 After implementation

- Run formatting and linting.
- Run unit and integration tests.
- Run relevant security tests.
- Verify the application still starts.
- Review the Git diff.
- Update the build plan status.
- Provide a suitable Git commit message.

### 7.4 Git convention

Branch naming:

```text
feature/00-project-foundation
feature/01-domain-foundation
feature/02-application-foundation
```

Commit messages:

```text
feat(platform): establish repository foundation
feat(domain): introduce core domain model
test(security): validate tenant isolation
docs(architecture): document execution boundaries
```

Use the repository's chosen versioning convention consistently. Each accepted increment must have a documented version or milestone identifier.

---

## 8. Progress Tracking

Use the following status values:

| Status | Meaning |
|---|---|
| NOT_STARTED | No implementation has begun |
| IN_PROGRESS | Implementation is underway |
| BLOCKED | Waiting for a dependency or decision |
| IMPLEMENTED | Code is complete, but validation is pending |
| VALIDATED | Acceptance criteria and tests have passed |
| DEFERRED | Explicitly excluded from the current release |

Initial status:

**All MVP1 steps are NOT_STARTED.**

A step must not be marked VALIDATED merely because its files exist or its code has been generated.

The implementation must be tested against its acceptance criteria.

---

## 9. V0 Acceptance Criteria

V0 is accepted only when all the following conditions are met.

### Agent Management

- An authorized owner can register an AgentSpec.
- Agent revisions are immutable.
- `spec_digest` is calculated and stored.
- The platform can disable an agent through its kill switch.
- Agent declarations cannot grant permissions independently.

### Identity and Governance

- The platform validates authenticated identities.
- Tenant context is resolved server-side.
- PostgreSQL RLS enforces tenant isolation.
- Unauthorized tool invocation is rejected.
- Requester and approver must be different identities.
- Both identities must belong to the same tenant.

### Execution

- A developer can submit a patch through MCP.
- The platform validates the repository and base revision.
- The platform computes patch and tree integrity hashes.
- Policy evaluation is deterministic.
- Sandbox execution is isolated and bounded.
- Failed or timed-out tests cannot proceed to approval.

### Approval and Publication

- Approval binds to the exact action and its security context.
- Approval is single-use.
- Concurrent consumption allows at most one successful consumer.
- Policy and integrity are revalidated before publication.
- The GitHub App publishes only to `agent/<run_id>`.
- The platform creates a pull request.
- Publication recovery is idempotent.

### Audit

- Significant actions and refusals generate audit events.
- Audit events are durably recorded through the transactional outbox.
- The audit chain has deterministic sequence and hash links.
- The Signer runs separately from the Control Plane.
- Each completed run receives a signed checkpoint.
- The offline verifier detects invalid or missing chain data.

### Demonstration

A clean Linux environment can reproduce the complete workflow using documented commands.

The demonstration must show:

1. Agent discovery from VS Code.
2. Patch submission.
3. Policy evaluation.
4. Sandbox execution.
5. Approval by a second user.
6. GitHub PR creation.
7. Execution trace and audit evidence.
8. Independent audit verification.

---

## 10. Future Roadmap — After V0

The following capabilities are candidates for future releases, not implicit V0 requirements.

### V1 — Enterprise Identity and Deployment

- Entra ID / production OIDC.
- External KMS/HSM.
- Independently controlled immutable audit storage.
- Production deployment profiles.
- Managed secret integration.
- Operational monitoring and alerting.

### V2 — Agent Platform Expansion

- Agent catalog and discovery improvements.
- Agent lifecycle management at enterprise scale.
- Team-level administration.
- More execution adapters.
- Additional IDE and client integrations.

### V3 — Advanced Agent Execution

- Server-side agent orchestration.
- LangGraph integration.
- Microsoft Agent Framework integration.
- Additional isolated runtime backends.
- Workflow execution and evaluation.

### V4 — Business Intelligence Agents

- BI agent definitions.
- Governed data access.
- SQL and semantic-model integrations.
- BI-specific policies and approvals.
- Usage and quality evaluation.

Each future release requires its own scope definition, architecture review and acceptance criteria.

---

## 11. Non-Negotiable Invariants

The following principles apply to every implementation increment:

1. The platform, not the agent, is the authorization authority.
2. Tenant identity is never trusted from client-supplied tenant identifiers.
3. Agent configuration cannot override platform security policies.
4. The model and agent framework are non-authoritative.
5. Sensitive operations require explicit policy evaluation.
6. Requesters cannot approve their own execution.
7. Approvals are bound to exact actions and are single-use.
8. The sandbox receives no platform secrets or infrastructure credentials.
9. GitHub publication is revalidated immediately before execution.
10. The Signer owns its private signing key.
11. Security refusals and significant decisions are auditable.
12. V0 audit guarantees must not be described as WORM or protection against a malicious host administrator.

---

## 12. Starting Point

The implementation starts with:

**MVP1-01 — Repository Foundation**

Expected outcome:

- Initialize the `agent-platform` repository.
- Establish the root `uv` workspace.
- Create the initial application directories.
- Define project metadata and dependencies.
- Add initial configuration files.
- Establish formatting, linting and testing conventions.
- Create the initial CI workflow.
- Document Linux installation and local development commands.

No business functionality is considered implemented before its corresponding increment.

**The next increment is MVP1-01.**
