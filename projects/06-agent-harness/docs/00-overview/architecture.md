# Architecture — Agent Platform

> **Status:** Baseline — V0  
> **Version:** 1.0  
> **Path:** `docs/00-overview/architecture.md`  
> **Companion:** `docs/00-overview/product.md`  
> **Architecture style:** Modular Monolith + Clean Architecture  
> **Primary use case:** `agent-dev` through `external_client_mcp`  
> **V0 objective:** Securely submit a code patch, test it in an isolated sandbox, obtain a second-person approval, publish a GitHub Pull Request, and verify the audit chain.

---

## 1. Architecture principles

### 1.1 Core principle

AI models and agent frameworks are **non-authorities**.

They may reason, generate code, propose changes, and request actions. They do not determine whether an action is authorized.

The platform remains responsible for:

- Authentication and identity verification.
- Tenant isolation and authorization.
- Agent specification and version integrity.
- Policy evaluation and budget enforcement.
- Sandbox execution boundaries.
- Human approval and separation of duties.
- Controlled GitHub operations.
- Audit evidence and verification.

Security decisions must be deterministic and enforced outside the model.

### 1.2 Architectural principles

| Principle | Application |
|---|---|
| Security outside the model | The model cannot grant itself permissions or approve actions. |
| Least privilege | Each component receives only the permissions it requires. |
| Default deny | Unrecognized tools, repositories, paths and operations are rejected. |
| Explicit trust boundaries | IDE, control plane, runner, sandbox, GitHub and audit signer are separate trust domains. |
| Action-bound approval | Approval applies to an exact, immutable action and resulting tree. |
| Defense in depth | Application policy, database isolation, GitHub controls and sandbox restrictions work together. |
| Auditable execution | Every meaningful transition, including refusals, generates an audit event. |
| Adapter-based infrastructure | Infrastructure-specific implementations remain behind explicit ports. |
| No implicit trust in agent output | Files, logs, patches, reports and repository content are untrusted input. |

### 1.3 V0 scope

V0 implements one end-to-end scenario:

`Submit Patch → Policy Check → Sandbox Test → Second-User Approval → GitHub PR → Audit Verification`

V0 does not attempt to provide a general-purpose agent orchestration platform.

The initial implementation uses:

- VS Code and GitHub Copilot as the external development client.
- An MCP gateway and approval API.
- A minimal Agent Registry.
- A deterministic policy layer.
- A Docker-based sandbox runner.
- A separate audit signer process.
- PostgreSQL with Row-Level Security.
- A GitHub App integration.
- An approval CLI.

V0 makes no server-side LLM calls.

---

## 2. System topology

### 2.1 V0 logical architecture

```mermaid
flowchart TB
    subgraph CLIENT["Client side — outside platform authority"]
        IDE["VS Code + GitHub Copilot"]
        CLI["Approval CLI"]
    end

    subgraph CP["Control Plane — FastAPI"]
        GW["MCP Gateway + Approval API"]
        REG["Agent Registry"]
        POL["Policy Engine"]
        EXE["Execution Context"]
        AUD["Audit Context"]
    end

    subgraph EXECUTION["Execution boundary"]
        RUN["Sandbox Runner — separate process"]
        SBX["Docker Sandbox"]
    end

    subgraph IDENTITY["Identity"]
        IDP["Mock OIDC — V0"]
    end

    subgraph DATA["Data layer"]
        DB[("PostgreSQL + RLS")]
        OBJ[("Local Artifact and Audit Store")]
    end

    SIG["Audit Signer — separate process"]
    GH["GitHub"]

    IDE -->|"Submit patch through MCP"| GW
    CLI -->|"Review and decide"| GW

    GW --> IDP
    GW --> REG
    GW --> POL
    GW --> EXE

    REG --> DB
    POL --> DB
    EXE --> DB

    EXE -->|"Fixed job schema"| RUN
    RUN --> SBX
    RUN -->|"Result and logs"| EXE

    EXE -->|"Fetch, push, create PR"| GH
    EXE --> OBJ

    GW --> AUD
    POL --> AUD
    EXE --> AUD

    AUD --> DB
    AUD --> OBJ
    AUD -->|"Checkpoint request"| SIG
    SIG --> OBJ
```

The sandbox cannot access PostgreSQL, the artifact store, the audit signer or GitHub. The runner collects its output and returns it to the control plane.

### 2.2 V0 components

| Component | Responsibility | V0 |
|---|---|---|
| MCP Gateway | External MCP entry point and request validation | Included |
| Approval API | Approval retrieval and decision submission | Included |
| Agent Registry | AgentSpec revisions, digest and kill switch | Minimal |
| Policy Engine | Authorization, repository rules, budgets and approval checks | Included |
| Execution Context | Run lifecycle, patch processing and Git operations | Included |
| Audit Context | Outbox, hash chain and verification | Included |
| Sandbox Runner | Launch isolated test jobs | Included |
| Sandbox | Execute tests without network or secrets | Included |
| Audit Signer | Sign audit checkpoints | Included |
| Approval CLI | Allow a second user to review and approve | Included |
| PostgreSQL | State, approvals, registry and audit outbox | Included |
| Local Object Store | Temporary artifacts and audit data | Included |
| GitHub Adapter | Fetch, publish and open Pull Requests | Included |
| Mock OIDC | V0 identity provider simulation | Included |

### 2.3 Explicitly excluded from V0

The following are not part of the initial implementation:

- Web portal.
- Redis.
- `agent-bi`.
- General-purpose multi-agent discovery and catalog.
- Server-side agent orchestration.
- LangGraph and Microsoft Agent Framework execution adapters.
- Kubernetes and Azure Container Apps runners.
- Cloud-native object storage.
- External KMS/HSM integration.
- Multi-client fleet management.

The kill switch is read from PostgreSQL on every request.

---

## 3. Client, tenant and identity model

### 3.1 Isolation hierarchy

The V0 deployment model is:

```text
Client Organization
    |
    +-- Dedicated Agent Platform Deployment
            |
            +-- Control Plane
            +-- PostgreSQL Database
            +-- Secrets
            +-- Audit Store
            |
            +-- Tenant: app-team
            |
            +-- Tenant: bi-team (future use)
```

Definitions:

- **Client:** A customer organization. Each client receives a dedicated deployment.
- **Tenant:** A team inside a client deployment. A tenant is the V0 logical isolation boundary.
- **User:** An identity authenticated by the configured identity provider.
- **Agent:** A tenant-owned resource.
- **Run:** An execution instance associated with a tenant, user, agent and repository.

No infrastructure or data is shared across client deployments.

The V0 tenant model uses a team as the tenant boundary. A more granular organizational hierarchy can be introduced later without weakening the existing isolation guarantees.

### 3.2 Tenant resolution

`tenant_id` must be derived server-side from a verified identity token.

It must never be accepted from:

- Request body.
- User-controlled HTTP header.
- MCP tool arguments.
- Agent-generated content.

The request processing sequence is:

1. Verify token signature.
2. Verify issuer.
3. Verify audience.
4. Verify expiry.
5. Resolve the authenticated identity.
6. Resolve the tenant from trusted identity claims or server-side identity mapping.
7. Establish tenant context for the database transaction.
8. Apply authorization rules.

Invalid or expired tokens return `401`.

### 3.3 PostgreSQL Row-Level Security

All tenant-scoped tables must enforce PostgreSQL RLS.

Required controls:

- Enable RLS on tenant-scoped tables.
- Use `FORCE ROW LEVEL SECURITY`.
- Application database role must not own protected tables.
- Application role must not have `SUPERUSER`.
- Application role must not have `BYPASSRLS`.
- Set tenant context within each transaction.
- Never rely exclusively on application-level filtering.

Tenant context must not leak through pooled database connections.

Object storage paths follow:

```text
<tenant_id>/<run_id>/
```

Each tenant has its own logical audit chain.

### 3.4 Identity and roles

V0 defines two primary roles:

| Role | Permissions | Restrictions |
|---|---|---|
| `requester` | Submit a patch and read own runs | Cannot approve own run |
| `approver` | Read and decide pending approvals in the same tenant | Cannot approve a run they requested |

An identity is represented by:

```text
(issuer, subject)
```

A person may have both roles, but the requester and approver identities must differ for a given run.

The approval check compares the verified identity pair, not a display name or email address.

### 3.5 Authentication evolution

| Version | Implementation |
|---|---|
| V0 | Mock OIDC with verified token contract |
| V1 | Entra ID / standard OIDC integration |
| V1+ | Step-up authentication for sensitive approvals |

The core authentication contract is based on delegated OIDC identity. Local password authentication and local server sessions are not part of the V0 design.

---

## 4. Code architecture

### 4.1 Architecture style

The control plane uses a **Modular Monolith with Clean Architecture**.

The objective is to keep domain logic independent from:

- FastAPI.
- PostgreSQL.
- GitHub APIs.
- Docker.
- OIDC implementation.
- Object storage.
- External agent frameworks.

Each bounded context owns its business rules and exposes explicit interfaces.

### 4.2 Logical project structure

```text
agent-platform/
│
├── apps/
│   ├── control-plane/
│   │   └── src/
│   │       └── agent_platform/
│   │           ├── gateway/
│   │           │   ├── http/
│   │           │   ├── mcp/
│   │           │   └── authentication/
│   │           │
│   │           ├── registry/
│   │           │   ├── domain/
│   │           │   ├── application/
│   │           │   └── infrastructure/
│   │           │
│   │           ├── policy/
│   │           │   ├── domain/
│   │           │   ├── application/
│   │           │   └── infrastructure/
│   │           │
│   │           ├── execution/
│   │           │   ├── domain/
│   │           │   ├── application/
│   │           │   └── infrastructure/
│   │           │
│   │           ├── audit/
│   │           │   ├── domain/
│   │           │   ├── application/
│   │           │   └── infrastructure/
│   │           │
│   │           ├── shared/
│   │           ├── adapters.py
│   │           ├── factory.py
│   │           └── main.py
│   │
│   ├── runner/
│   │   └── src/
│   │       └── agent_platform_runner/
│   │
│   ├── signer/
│   │   └── src/
│   │       └── agent_platform_signer/
│   │
│   └── cli/
│       └── src/
│           └── agent_platform_cli/
│
├── config/
│   ├── platform.yaml
│   └── clients/
│
├── infra/
│   ├── docker/
│   ├── postgres/
│   └── scripts/
│       ├── demo_flow.sh
│       └── verify_audit_chain.py
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── security/
│   ├── architecture/
│   └── test_poc_acceptance.py
│
├── docs/
│   └── 00-overview/
│       ├── product.md
│       └── architecture.md
│
└── pyproject.toml
```

### 4.3 Bounded context responsibilities

| Context | Responsibility | Must not own |
|---|---|---|
| Gateway | HTTP/MCP entry points, authentication and request validation | Domain policy decisions |
| Registry | AgentSpec revisions, specification digest and kill switch | Execution mechanics |
| Policy | Authorization, budgets, path rules and approval requirements | GitHub API calls |
| Execution | Run state machine, patch lifecycle and publication workflow | Identity verification |
| Audit | Outbox, event chain, checkpoint verification | Business workflow decisions |
| Runner | Execute predefined sandbox jobs | Policy decisions or approval |
| Signer | Sign audit checkpoints | Application business logic |
| CLI | Display approval evidence and submit decisions | Approval authorization |

### 4.4 Dependency rules

The architecture must enforce:

1. Domain code does not import FastAPI, SQLAlchemy, Docker SDK or GitHub SDK.
2. Domain contexts do not import one another's infrastructure implementations.
3. Application services depend on ports, not concrete adapters.
4. Infrastructure adapters implement ports.
5. The composition root wires dependencies.
6. The runner and signer are independent processes.
7. Cross-context interactions use explicit application interfaces or events.

A static architecture test, `test_clean_architecture_ast.py`, blocks forbidden imports and dependency directions.

---

## 5. V0 execution flow

### 5.1 End-to-end sequence

```mermaid
sequenceDiagram
    actor R as Requester
    participant IDE as VS Code + Copilot
    participant GW as MCP Gateway
    participant POL as Policy Engine
    participant GH as GitHub
    participant RUN as Sandbox Runner
    actor A as Approver
    participant AUD as Audit
    participant SIG as Signer

    R->>IDE: Request code change
    IDE->>GW: Submit patch
    GW->>GW: Authenticate and validate
    GW->>POL: Authorize request
    POL-->>GW: ALLOW / DENY

    GW->>GH: Fetch approved base SHA
    GH-->>GW: Base tree
    GW->>GW: Apply patch and compute tree SHA
    GW->>POL: Evaluate resulting tree diff
    POL-->>GW: ALLOW / DENY

    GW->>RUN: Submit fixed sandbox job
    RUN-->>GW: Test result and logs

    GW->>AUD: Record pending approval
    A->>GW: Retrieve approval evidence
    GW-->>A: Diff, tree SHA, test report and flags

    A->>GW: Approve exact tree SHA
    GW->>POL: Recheck policy
    POL-->>GW: ALLOW

    GW->>GW: Atomically consume approval
    GW->>GH: Push agent/run_id branch
    GW->>GH: Create Pull Request

    GW->>AUD: Record execution events
    AUD->>SIG: Request signed checkpoint
    SIG-->>AUD: Signed checkpoint
```

### 5.2 Processing steps

| Step | Processing | Failure |
|---|---|---|
| 1. Authenticate | Verify signature, issuer, audience and expiry before reading the patch | `401` |
| 2. Authorize | Check tenant, role, tool, repository allowlist, kill switch, budget and request size | `403`, `413` or `429` |
| 3. Fetch base | Fetch `base_sha` using a read-only GitHub token; verify it is reachable from `base_branch` | `400` or publication rejection |
| 4. Build tree | Apply patch with Git hooks and submodules disabled; compute hashes server-side | `400` |
| 5. Check paths | Evaluate the resulting tree diff, not patch text | `403` |
| 6. Test | Run the resulting tree in the isolated sandbox | `TEST_FAILED` |
| 7. Request approval | Persist action binding, diff, test report and risk flags | Run remains pending only if evidence is complete |
| 8. Decide | Verify approver, tenant, expiry, tree SHA and policy version | `403` or `409` |
| 9. Publish | Create commit and push to `agent/<run_id>` without force | `PUBLISH_FAILED` |
| 10. Open PR | Create Pull Request against the approved base branch | `PR_PENDING` if push succeeded |
| 11. Verify audit | Verify event sequence, hashes and signed checkpoints | Non-zero verifier exit |

Every step, including every refusal, writes an audit event.

### 5.3 Patch and tree integrity

The gateway must calculate the patch hash and resulting tree hash.

The client cannot provide authoritative values for:

- `patch_sha256`
- `tree_sha`

The platform must:

1. Fetch the approved base SHA.
2. Validate the base SHA against the requested base branch.
3. Apply the patch in a controlled temporary worktree.
4. Disable Git hooks and submodule processing.
5. Inspect the resulting tree.
6. Calculate the canonical patch hash.
7. Calculate the resulting tree SHA.
8. Pass that exact tree to the sandbox.

The approval and publication stages must refer to the same resulting tree.

### 5.4 Path rules

**Blocked paths and changes**

- Anything under `.github/`.
- `CODEOWNERS`.
- Submodule changes.
- New or modified symlinks.
- Paths escaping the repository.

**Changes flagged for the approver**

- Tests.
- `conftest.py`.
- `Makefile`.
- Build scripts.
- Dependency manifests.
- Lockfiles.

A green test result is evidence, not proof. A patch may weaken tests or build scripts to make itself pass.

### 5.5 Run state machine

```mermaid
stateDiagram-v2
    [*] --> RECEIVED

    RECEIVED --> REJECTED
    RECEIVED --> TESTING

    TESTING --> TEST_FAILED
    TESTING --> PENDING_APPROVAL

    PENDING_APPROVAL --> DENIED
    PENDING_APPROVAL --> EXPIRED
    PENDING_APPROVAL --> INVALIDATED
    PENDING_APPROVAL --> PUBLISHING

    PUBLISHING --> PUBLISH_FAILED
    PUBLISHING --> PR_PENDING

    PR_PENDING --> PR_OPENED
```

The state machine must reject invalid transitions.

If the process stops during `PUBLISHING`, recovery checks the remote branch:

- If it contains the approved commit, move to `PR_PENDING`.
- Otherwise, move to `PUBLISH_FAILED`.

If the push succeeds but PR creation fails, retrying PR creation must be idempotent.

A consumed approval is never reused, even if publication fails. A new run and approval are required for a new publication attempt.

### 5.6 V0 API surface

| Endpoint | Role | Success |
|---|---|---|
| `POST /runs` | `requester` | `202` with `run_id` |
| `GET /runs/{id}` | Owner or `approver` | `200` |
| `GET /approvals/{id}` | `approver` | `200` with diff, tree SHA, report and flags |
| `POST /approvals/{id}/decision` | `approver` | `200` |

The approval decision body includes:

- `decision`
- `tree_sha`

Resources belonging to another tenant return `404`.

---

## 6. Trust boundaries and security controls

### 6.1 VS Code and GitHub Copilot

Copilot operates outside the platform's execution authority.

It can:

- Reason about the code.
- Edit local files.
- Run local terminal commands.
- Generate a patch.
- Submit a patch through the MCP gateway.

The platform does not claim to intercept every local IDE or terminal action.

Audit guarantees cover only operations routed through the gateway.

Repository integrity relies on server-side GitHub controls.

### 6.2 GitHub integration

The platform uses a GitHub App with short-lived installation tokens.

Required permissions:

| Operation | Permission |
|---|---|
| Fetch repository content | `contents:read` |
| Publish commit | `contents:write` |
| Create Pull Request | `pull_requests:write` |
| Modify GitHub workflows | Not permitted |

The App must not receive `workflows` permission.

**Important:** A `contents:write` token is not inherently restricted to one branch.

Therefore:

- Repository rulesets must restrict the App to `agent/**`.
- Base branches must be protected.
- Agents must never force-push.
- Base branches require human Pull Request review.
- Required status checks must run on the up-to-date merge result, using strict checks or a merge queue.

### 6.3 CI security on agent branches

A push to an agent branch can trigger CI before a human reviews the Pull Request. Patched tests and build scripts may execute in these workflows.

Repositories must satisfy these onboarding requirements before being added to the allowlist:

- No sensitive repository or organization secrets available to `agent/**` workflows.
- Secrets must be stored in GitHub environments restricted to protected branches.
- CI `GITHUB_TOKEN` must be read-only.
- Cloud OIDC federation trust policies must exclude `agent/**`.
- No persistent self-hosted runners for these jobs.

These controls are prerequisites, not optional recommendations.

### 6.4 Sandbox isolation

The sandbox runner is a separate process from the gateway.

Access to the Docker socket is equivalent to root access on the host. Only the runner receives Docker socket access.

The runner accepts a fixed job schema. Callers cannot select:

- Container image.
- Mounts.
- Command.
- Container flags.
- Network configuration.

Required container restrictions:

```text
--network=none
--read-only
--cap-drop=ALL
--security-opt=no-new-privileges
```

Additional restrictions:

- Non-root user.
- CPU limit.
- Memory limit.
- PID limit.
- Size-limited `tmpfs`.
- Wall-clock timeout.
- Pinned prebuilt dependency image.
- No secrets.
- No database access.
- No artifact-store access.
- No GitHub access.

Logs and reports are untrusted data. They must be size-capped and rendered as plain text.

### 6.5 Prompt injection

Repository files, tickets, logs, test output and query results are untrusted inputs.

Their content must never:

- Change user permissions.
- Change tenant identity.
- Approve an execution.
- Change policy rules.
- Disable the kill switch.
- Grant network access.
- Change sandbox configuration.
- Modify the approval binding.

Instructions found in repository content are data, not platform authority.

### 6.6 Budgets and models

V0 enforces:

- Gateway request limits.
- Patch size limits.
- Sandbox execution time limits.
- Sandbox resource limits.

V0 makes no server-side LLM calls.

Copilot model selection and usage are governed by the client's GitHub organization policies.

Future server-side model calls must be budgeted and restricted by client profile.

---

## 7. Action-bound approval

### 7.1 Approval binding

An approval must authorize one exact action, not a general permission to publish code.

The approval record contains:

| Field | Purpose |
|---|---|
| `approval_id` | Approval identifier |
| `run_id` | Associated run |
| `tenant_id` | Tenant isolation |
| `requester_iss` | Requester token issuer |
| `requester_sub` | Requester identity |
| `approver_iss` | Approver issuer |
| `approver_sub` | Approver identity |
| `tool_name` | Requested operation |
| `args_sha256` | Hash of canonical JSON arguments |
| `repo_id` | Target repository |
| `base_branch` | Target base branch |
| `base_sha` | Approved base commit |
| `patch_sha256` | Server-computed patch hash |
| `tree_sha` | Server-computed resulting tree |
| `policy_version` | Policy version used |
| `spec_digest` | Agent specification digest |
| `expires_at` | Approval expiry |
| `consumed_at` | Single-use consumption timestamp |

### 7.2 Approval validation

Before publication, the platform verifies:

1. The approver has the `approver` role.
2. The approver belongs to the same tenant.
3. The approver identity differs from the requester.
4. The approval has not expired.
5. The reviewed `tree_sha` matches the current run.
6. The policy version has not changed.
7. The AgentSpec digest has not changed.
8. The approval has not already been consumed.

A self-approval or missing role returns `403`.

A reused, expired or invalidated approval returns `409`.

### 7.3 Atomic consumption

Approval consumption must be implemented as one atomic database operation.

Conceptually:

```sql
UPDATE approvals
SET consumed_at = NOW()
WHERE approval_id = :approval_id
  AND consumed_at IS NULL
  AND expires_at > NOW()
RETURNING approval_id;
```

If no row is returned, the operation fails with `409`.

Database constraints must also ensure:

- Requester and approver identities differ.
- `consumed_at` cannot be set without an approver identity.

Concurrent approval attempts must result in exactly one successful consumption and at most one publication.

---

## 8. Audit architecture

### 8.1 Audit event lifecycle

Each bounded context writes its event to a PostgreSQL outbox in the same transaction as the corresponding state change.

This avoids recording a state transition without its corresponding audit event.

A single writer per tenant appends events in sequence.

Each event hash is calculated as:

```text
SHA-256(previous_hash || canonical_event)
```

The audit signer:

1. Reads the current audit head.
2. Checks that the new head extends the last signed checkpoint.
3. Signs the checkpoint.
4. Stores the signed checkpoint separately from the control plane's writable state.

### 8.2 V0 audit components

| Component | Responsibility |
|---|---|
| Audit Outbox | Persist events transactionally |
| Audit Writer | Append events in sequence |
| Hash Chain | Detect modification or removal within the verified chain |
| Audit Signer | Sign checkpoints in a separate process |
| Checkpoint Store | Store signed checkpoint data |
| Offline Verifier | Verify sequence, links and signatures |

Verification command:

```bash
python infra/scripts/verify_audit_chain.py
```

### 8.3 V0 audit limitations

V0 is **tamper-evident, not WORM**.

Important limitations:

- Events newer than the last checkpoint may be removed without detection.
- A checkpoint is therefore taken at the end of every run.
- A host administrator controls all V0 processes.
- The V0 signer process provides process separation, not protection against a malicious host administrator.
- V0 must not claim certified WORM or immutable storage compliance.

### 8.4 Audit evolution

| Version | Audit implementation |
|---|---|
| V0 | PostgreSQL outbox, hash chain, separate local signer, signed checkpoint at run completion |
| V1 | External signing key through KMS/HSM |
| V1 | External checkpoint and audit storage |
| Scale | Object Lock/WORM retention, subject to provider configuration and validation |

The control plane must not have write access to the external signing key or the authoritative checkpoint store in the future architecture.

---

## 9. Ports and infrastructure adapters

Infrastructure dependencies are accessed through explicit ports.

| Port | V0 adapter | V1 / Scale |
|---|---|---|
| `TokenVerifier` | Mock OIDC | Entra ID / OIDC, step-up approval |
| `WorkerRunner` | `docker_local` | `k8s_job`, `aca_jobs`, `ecs_batch` |
| `ObjectStore` | Local volume | RustFS, S3, Azure Blob |
| `AuditSink` | Local JSONL with signed checkpoints | Object Lock / WORM storage |
| `AuditSigner` | Local signer process | KMS / HSM |
| `ExecutionPort` | `copilot_mcp` | LangGraph, Microsoft Agent Framework |

### 9.1 Configuration

Infrastructure selection is driven by configuration and client profiles.

Example:

```yaml
platform:
  profile: local-v0

identity:
  provider: mock_oidc

execution:
  mode: external_client_mcp
  runner: docker_local

storage:
  artifacts: local_volume
  audit: local_jsonl

audit:
  signer: local_process
  checkpoint_frequency: run_completion

github:
  provider: github_app
  branch_prefix: agent/
  allow_force_push: false
```

Configuration must not allow an untrusted agent or MCP caller to select infrastructure implementations or weaken security settings.

### 9.2 Future deployment adapters

**Kubernetes Job**

Required controls include:

- Deny-all `NetworkPolicy`.
- `seccomp`.
- `ResourceQuota`.
- `runAsNonRoot`.
- Resource limits.
- Pinned images.

**Azure Container Apps Jobs**

ACA does not provide Kubernetes `NetworkPolicy` or arbitrary custom `seccomp` controls. Its security profile must instead rely on:

- VNet integration.
- Egress firewall.
- Managed identity.
- Pinned images.
- Resource and execution limits.

ACA requires its own threat review.

**Object storage**

RustFS Object Lock, S3 Object Lock and Azure Blob immutability capabilities must be tested against the required retention and access-control model before making compliance claims.

---

## 10. Verification and acceptance gates

V0 is not complete merely because the demo works.

It must pass three verification levels.

### 10.1 L1 — Static and architecture verification

Required checks:

- Ruff.
- Python type checks.
- Unit tests.
- `test_clean_architecture_ast.py`.
- Dependency direction validation.
- Configuration validation.

### 10.2 L2 — Security replay tests

| Scenario | Expected result |
|---|---|
| Invalid token | `401` |
| Expired token | `401` |
| Self-approval | `403` |
| User without approver role | `403` |
| Patch modifies `.github/` | `403` |
| Patch adds a symlink | `403` |
| Patch changes a submodule | `403` |
| Cross-tenant resource access | `404` |
| Reused approval | `409` |
| Expired approval | `409` |
| Wrong `tree_sha` | `409` |
| Policy version drift | `409` |
| Agent specification digest drift | `409` |
| Over-budget request | `429` |
| Sandbox attempts network access | Blocked |
| Sandbox writes outside permitted `tmpfs` | Blocked |
| Concurrent double approval | Exactly one successful publication |
| Audit event modified or deleted before checkpoint | Verifier fails |

Every security test must also assert that the appropriate audit event was written.

### 10.3 L3 — End-to-end acceptance

Required commands:

```bash
infra/scripts/demo_flow.sh
```

```bash
uv run pytest tests/test_poc_acceptance.py
```

```bash
uv run python infra/scripts/verify_audit_chain.py
```

The acceptance scenario must demonstrate:

1. A requester authenticates.
2. A patch is submitted through MCP.
3. Policy checks are executed.
4. The resulting tree is computed server-side.
5. The sandbox executes the tests.
6. A different user reviews the evidence.
7. The approval is bound to the exact tree.
8. The GitHub branch is published.
9. A Pull Request is created.
10. The audit chain and signed checkpoint are verified.

The security replay suite must demonstrate that the defined attack scenarios are blocked.

Passing these tests is evidence against the tested scenarios; it is not proof that all possible attacks are prevented.

---

## 11. Evolution roadmap

### V0 — Secure vertical slice

Objective: demonstrate one complete and auditable development workflow.

Included:

- MCP Gateway.
- Minimal Agent Registry.
- AgentSpec revisions and `spec_digest`.
- Mock OIDC.
- Policy Engine.
- PostgreSQL RLS.
- Execution state machine.
- Docker sandbox runner.
- Approval CLI.
- GitHub App integration.
- Audit outbox and hash chain.
- Separate local audit signer.
- Offline audit verifier.

### V1 — Client production

Extend the platform with:

- Entra ID / OIDC integration.
- Production identity and role management.
- Step-up authentication for sensitive approvals.
- Full Agent Registry and lifecycle management.
- Agent SDK and developer experience.
- Web portal.
- Governance and policy management.
- External KMS/HSM signing.
- External audit storage and retention.
- Production sandbox execution profiles.
- CI/CD and continuous evaluation gates.
- Server-side orchestration adapters.

`agent-bi` requires a separate architecture and security specification before implementation.

Its future database access must include restricted views, column grants, database-level masking, query cost limits, timeouts and blocking of side-effecting functions.

### Scale — Multi-client fleet

Future capabilities:

- Repeatable per-client deployments.
- Automated deployment profiles.
- Centralized deployment health and operational visibility.
- Compliance evidence exports.
- Stronger isolation for high-risk workloads.
- Continuous offline and online evaluation gates.
- Client-specific infrastructure adapters.

---

## 12. Architecture decisions summary

| Decision | V0 choice |
|---|---|
| Architecture style | Modular Monolith + Clean Architecture |
| Backend | Python + FastAPI |
| Identity | Mock OIDC |
| Tenant boundary | Team |
| Database | PostgreSQL + forced RLS |
| Agent execution model | External client MCP |
| MCP integration | Included |
| Agent Registry | Minimal AgentSpec registry |
| Policy | Deterministic policy enforcement |
| Sandbox | Separate Docker runner and isolated container |
| Approval | Second-user, action-bound, single-use |
| Git integration | GitHub App |
| Publication | `agent/<run_id>` branch and Pull Request |
| Audit | Outbox + hash chain + separate local signer |
| Audit verification | Offline verifier |
| LLM calls | No server-side LLM calls in V0 |
| Portal | Deferred |
| BI agents | Deferred |
| Cloud execution | Deferred |
| External KMS/HSM | V1 |

---

## 13. Non-negotiable security invariants

The following invariants must remain true throughout implementation:

1. No agent can authorize itself.
2. No requester can approve their own run.
3. No tenant identity is accepted from untrusted request data.
4. No cross-tenant data access is permitted.
5. No unapproved tree can be published.
6. Approval is bound to the exact repository, base, patch, tree, policy version and AgentSpec digest.
7. Approval can be consumed only once.
8. No agent force-pushes.
9. No agent modifies GitHub workflow files.
10. No sandbox has network access or secrets.
11. No sandbox directly accesses PostgreSQL, artifact storage or GitHub.
12. No untrusted repository content can change platform permissions or policy.
13. Every meaningful execution transition and refusal is auditable.
14. The control plane cannot forge a signed audit checkpoint.
15. V0 audit limitations are explicitly documented and never presented as WORM compliance.
16. The platform does not claim to intercept local IDE operations that bypass the gateway.

**Any implementation that violates one of these invariants must be rejected, even if the functional demo succeeds.**
