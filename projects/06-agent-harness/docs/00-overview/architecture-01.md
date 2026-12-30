# Architecture — Agent Harness

> **Status:** Baseline (`docs/00-overview/architecture.md`)
> **Companion:** `docs/00-overview/product.md`
> **Scope:** Thin V0 vertical slice (`agent-dev` via `external_client_mcp`), plus adapter boundaries for V1 and Scale behind `platform.yaml`.
> **Core principle:** Agent frameworks are **non-authorities**. Policy enforcement, approval binding, isolation and audit verification happen deterministically outside the model.

---

## 1. System topology (V0)

```mermaid
flowchart TB
    subgraph Client["Client side (outside harness authority)"]
        VS["VS Code + GitHub Copilot<br/>(reasoning and local edits)"]
        CLI["Approval CLI<br/>(approver)"]
    end

    subgraph CP["Control plane (FastAPI)"]
        GW["MCP gateway + approval API"]
        REG["registry/"]
        POL["policy/"]
        EXE["execution/"]
        AUD["audit/"]
    end

    RUN["Sandbox runner<br/>(separate process)"]
    SBX["Sandbox container<br/>(no network, no secrets)"]
    SIG["Audit signer<br/>(separate process, holds key)"]
    IDP["Mock OIDC"]
    DB[("PostgreSQL + RLS<br/>state and audit outbox")]
    OBJ[("Artifacts and audit log<br/>local volume")]
    GH["GitHub"]

    VS -->|"submit patch"| GW
    CLI -->|"review and decide"| GW
    GW -->|"verify token"| IDP
    GW --> REG
    GW --> POL
    GW --> EXE
    EXE -->|"job"| RUN
    RUN --> SBX
    RUN -->|"result and logs"| EXE
    EXE -->|"fetch, push, PR"| GH
    EXE --> OBJ
    REG --> DB
    POL --> DB
    EXE --> DB
    GW -->|"audit event"| AUD
    POL -->|"audit event"| AUD
    EXE -->|"audit event"| AUD
    AUD --> DB
    AUD --> OBJ
    AUD -->|"request checkpoint"| SIG
    SIG --> OBJ
```

The sandbox has no access to storage, the database or GitHub. The runner collects its output.

Redis, the web portal, `agent-bi` and cloud adapters are **not part of V0**. The kill switch is read from PostgreSQL on every request.

---

## 2. Client and tenant isolation

- **Client:** each customer organization gets a dedicated deployment (control plane, database, secrets, audit store). Nothing is shared across clients.
- **Tenant:** a team inside one deployment (`app-team`, `bi-team`).
- `tenant_id` is derived server-side from the verified token. It is never read from a request body or header set by the user.
- PostgreSQL tables use `ENABLE` and `FORCE ROW LEVEL SECURITY`. The application role does not own the tables and has neither `SUPERUSER` nor `BYPASSRLS`.
- The tenant context is set per transaction, so it cannot leak through a pooled connection.
- Object paths are prefixed `<tenant_id>/<run_id>/`.
- Each tenant has its own audit chain.

### Identity and roles

| Role | Can do | Cannot do |
| :--- | :--- | :--- |
| `requester` | Submit a patch, read own runs | Approve own run |
| `approver` | Read and decide pending approvals in the same tenant | Approve a run they requested |

An identity is the pair (`issuer`, `subject`). One person may hold both roles, but never on the same run.

---

## 3. Code boundaries

```text
apps/
  control-plane/src/agent_platform/
    gateway/      HTTP and MCP entry points, authentication
    registry/     AgentSpec revisions, spec_digest, kill switch
    policy/       OPA/Rego decisions, budgets, approval checks
    execution/    run state machine, Git operations, hooks
    audit/        outbox, hash chain, verification
    adapters.py   ports
    factory.py    wiring from platform.yaml and client profiles
  runner/         sandbox launcher
  signer/         audit checkpoint signer
  cli/            approval CLI
```

`tests/test_clean_architecture_ast.py` blocks forbidden imports between contexts.

---

## 4. V0 end-to-end flow (`agent-dev`)

```mermaid
sequenceDiagram
    actor R as Requester
    participant G as Gateway and policy
    participant S as Sandbox runner
    actor A as Approver
    participant H as GitHub
    R->>G: submit repo, base_branch, base_sha, patch
    G->>G: authenticate, authorize, check budget and size
    G->>H: fetch base_sha with read token
    G->>G: apply patch, check paths, compute tree_sha
    G->>S: test tree_sha
    S-->>G: result and logs
    G->>G: create pending approval
    A->>G: get diff, result and risk flags
    A->>G: approve the reviewed tree_sha
    G->>G: recheck policy, consume approval once
    G->>H: push commit to agent/run_id
    G->>H: open pull request
```

Every step, including every refusal, writes an audit event.

### 4.1 Steps, enforcement and failures

| Step | Enforcement | Failure and response |
| :--- | :--- | :--- |
| 1. Authenticate | Verify token signature, issuer, audience and expiry **before** reading the patch | `401` |
| 2. Authorize | Tenant, role, allowed tool, repository allowlist, kill switch, budget, request size | `403`, `413` or `429` |
| 3. Build tree | Fetch `base_sha` (must be reachable from `base_branch`), apply the patch with Git hooks and submodules disabled, compute `patch_sha256` and `tree_sha` server-side | Malformed patch or unknown base: `400` |
| 4. Check paths | Evaluate the **resulting tree diff**, not the patch text (see 4.2) | `403`, nothing runs |
| 5. Test | Run tests on `tree_sha` in the sandbox | Failure or timeout: `TEST_FAILED`, no approval created |
| 6. Request approval | Store the binding (section 6), attach diff, test report and risk flags | — |
| 7. Decide | Approver role, same tenant, not the requester, `tree_sha` echoed back, not expired, policy version unchanged | Self-approval or missing role: `403`. Reused, expired or drifted: `409` |
| 8. Push | Create a commit with parent `base_sha` and tree `tree_sha`, push to `agent/<run_id>`, never forced | `PUBLISH_FAILED`, a new run and approval are required |
| 9. Open PR | Open a PR to `base_branch` | Push succeeded but PR failed: `PR_PENDING`, idempotent retry |
| 10. Verify audit | Offline verifier checks the chain and signed checkpoints | Non-zero exit |

### 4.2 Path rules

**Blocked:** anything under `.github/`, `CODEOWNERS`, submodule changes, new or modified symlinks, and paths escaping the repository.

**Flagged to the approver:** tests, `conftest.py`, `Makefile`, build scripts, dependency manifests and lockfiles. A patch can weaken a test to make it pass, so a green result is evidence, not proof.

### 4.3 Run states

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

If the process stops during `PUBLISHING`, recovery reads the remote branch. If it holds the approved commit, the run moves to `PR_PENDING`. Otherwise it moves to `PUBLISH_FAILED`.

### 4.4 API

| Endpoint | Role | Success |
| :--- | :--- | :--- |
| `POST /runs` | `requester` | `202` with `run_id` |
| `GET /runs/{id}` | owner or `approver` | `200` |
| `GET /approvals/{id}` | `approver` | `200` with diff, `tree_sha`, report, flags |
| `POST /approvals/{id}/decision` | `approver` | `200` |

The decision body carries `decision` and the reviewed `tree_sha`. Resources in another tenant return `404`.

---

## 5. Trust boundaries and controls

### 5.1 Copilot

Copilot reasons, edits files and runs terminal commands outside the gateway. Audit claims cover **only calls routed through the gateway**. Repository integrity relies on server-side GitHub controls.

### 5.2 GitHub

- Use a GitHub App with short-lived installation tokens: `contents:read` for fetch, and `contents:write` plus `pull_requests:write` for publishing. No `workflows` permission.
- A `contents:write` token is not limited to one branch. Repository rulesets must restrict the App to `agent/**` and protect base branches.
- Base branches require a human PR review and status checks on the up-to-date merge result (strict checks or merge queue), because the sandbox only tested `base_sha + patch`.

### 5.3 CI on agent branches

A push can start workflows **before anyone reviews the PR**, and patched tests or build scripts run inside them.

- No sensitive repository or organization secrets may be available to `agent/**` runs.
- Keep secrets in GitHub environments restricted to protected branches.
- Set the CI `GITHUB_TOKEN` to read-only.
- Cloud federation (OIDC) trust policies must exclude `agent/**`.
- Do not run these jobs on persistent self-hosted runners.

These are onboarding prerequisites: a repository is added to the allowlist only once they are verified.

### 5.4 Sandbox

- The runner is a separate process from the gateway. Access to the Docker socket is equivalent to root on the host, so only the runner has it.
- The runner accepts a fixed job schema. Callers cannot choose the image, mounts, command or flags.
- Container flags: `--network=none`, `--read-only`, `--cap-drop=ALL`, `--security-opt=no-new-privileges`, non-root user, CPU, memory and PID limits, a size-limited `tmpfs`, and a wall-clock timeout.
- Dependencies are built into a pinned image beforehand.
- Logs and reports are untrusted, size-capped and rendered as plain text.

### 5.5 Prompt injection

Repository files, tickets, logs and query results are untrusted data. Their content cannot change permissions, approve a run or open network access.

### 5.6 Budgets and models

V0 caps gateway calls and sandbox runtime. V0 makes no server-side LLM calls. When they arrive, they are budgeted and restricted per client profile. Copilot usage and model choice are governed by GitHub organization policies.

---

## 6. Action-bound approval

| Field | Notes |
| :--- | :--- |
| `approval_id`, `run_id`, `tenant_id` | RLS enforced |
| `requester_iss`, `requester_sub` | From the verified token |
| `approver_iss`, `approver_sub` | `NULL` until decided |
| `tool_name`, `args_sha256` | Canonical JSON arguments |
| `repo_id`, `base_branch`, `base_sha` | Target |
| `patch_sha256`, `tree_sha` | Server-computed |
| `policy_version`, `spec_digest` | Drift invalidates |
| `expires_at`, `consumed_at` | Single use |

Database constraints:

- The approver identity differs from the requester identity.
- `consumed_at` can only be set when the approver identity is present.

Consumption is one atomic statement: `UPDATE ... WHERE approval_id = :id AND consumed_at IS NULL AND expires_at > now()`. Zero rows updated means `409`. A consumed approval is never reused, even if the push fails.

---

## 7. Audit

1. Each context writes its event to a PostgreSQL outbox in the same transaction as the state change.
2. A single writer per tenant appends events with a sequence number. Each hash is `SHA-256(previous_hash || canonical_event)`.
3. The signer checks that the new head extends the last one it signed, then signs a checkpoint.
4. The signing key and checkpoint store are not readable or writable by the control plane (read-only access for verification). V1 uses a KMS or HSM.
5. `infra/scripts/verify_audit_chain.py` verifies sequence, links and checkpoints.

**Limits:** V0 is tamper-evident, not WORM. Removal of events newer than the last checkpoint may go undetected, so a checkpoint is taken at the end of every run. A host administrator controls all V0 processes; real separation arrives with external key and storage in V1.

---

## 8. Pluggable ports

| Port | V0 | V1 / Scale | Notes |
| :--- | :--- | :--- | :--- |
| `TokenVerifier` | Mock OIDC | Entra ID / OIDC, step-up approval | Server-derived tenant |
| `WorkerRunner` | `docker_local` | `k8s_job`, `aca_jobs`, `ecs_batch` | See below |
| `ObjectStore` | Local volume | RustFS, S3, Azure Blob | Short-TTL artifacts |
| `AuditSink` | `local_jsonl` with signed checkpoints | RustFS, S3 Object Lock, Azure Blob WORM | Separate from artifacts |
| `AuditSigner` | Local signer process | KMS / HSM | Key outside control plane |
| `ExecutionPort` | `copilot_mcp` | `langgraph`, Microsoft Agent Framework | Server orchestration is V1 |

- `k8s_job`: deny-all `NetworkPolicy`, `seccomp`, `ResourceQuota`, `runAsNonRoot`.
- `aca_jobs`: no Kubernetes `NetworkPolicy` or custom `seccomp`. Relies on VNet, egress firewall, managed identity and pinned images, and needs its own threat review.
- RustFS: validate Object Lock and retention behaviour before any client compliance claim.

---

## 9. Verification gates

**L1, static and architecture:** `ruff`, type checks for Python, `test_clean_architecture_ast.py`.

**L2, security replay evals:**

| Case | Expected |
| :--- | :--- |
| Invalid or expired token | `401` |
| Self-approval, or second user without `approver` role | `403` |
| Patch touching `.github/`, adding a symlink or submodule | `403` |
| Cross-tenant access | `404` |
| Reused or expired approval, wrong `tree_sha`, policy drift | `409` |
| Over budget | `429` |
| Sandbox tries network access or a write outside `tmpfs` | Blocked |
| Concurrent double approval | Exactly one push |
| Edited, deleted or truncated audit entry (before a checkpoint) | Verifier fails |

Each case also asserts its audit event.

**L3, acceptance:** `infra/scripts/demo_flow.sh`, `tests/test_poc_acceptance.py`, `infra/scripts/verify_audit_chain.py`.
