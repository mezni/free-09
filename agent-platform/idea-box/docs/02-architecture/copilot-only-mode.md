# Mode Split-Plane (`Copilot-only`) (`copilot-only-mode.md`)

| Metadata | Value |
| :--- | :--- |
| **Location** | `docs/02-architecture/copilot-only-mode.md` |
| **Status** | Reference V0 / V1 Fallback Mode |
| **Owner** | Architecture / Security |
| **Audience** | DSI, RSSI, Architects, Developers (`app`) |

---

## 1. Purpose

When an insurance client only has **GitHub Copilot** (no `Azure OpenAI` API deployment and no GPU capacity for `Ollama`), **Agent Harness** remains deployable in **Split-Plane mode**.

* **GitHub Copilot (workstation/IDE producer):** generates draft patches, tests, or ADR outlines inside `VS Code`.
* **Agent Harness Control Plane (authoritative governor):** computes `artifact_sha256`, runs sandboxed CI/SAST checks, enforces `SoD` and `CAS` anti-TOCTOU locks, publishes only to `agent/*`, and writes immutable `WORM` audit records.

> **Hard rule:** Agent Harness **never** reuses user Copilot seat tokens server-side as a multi-tenant backend inference router.

---

## 2. End-to-End Split-Plane Flow

```mermaid
sequenceDiagram
    autonumber
    participant Dev as Developer (VS Code + Copilot)
    participant CP as Control Plane (FastAPI PEP/PDP)
    participant SB as Sandbox Runner & CI/SAST
    participant HITL as Approver (SoD != Requester)
    participant GIT as Forge Git (agent/* only)
    participant WORM as WORM + SIEM

    Dev->>Dev: Draft patch/tests with Copilot
    Dev->>CP: POST /runs/submit-diff (OIDC token, base_commit_sha, diff)
    CP->>CP: Derive tenant_id/team/roles, compute artifact_sha256, lock CAS
    CP->>WORM: Append RUN_REQUESTED
    CP->>SB: Run pytest, linters, SAST (isolated)
    SB-->>CP: Test + SAST digests
    CP->>HITL: Queue review bound to (run_id, artifact_sha256, base_commit_sha)
    HITL->>CP: Approve (SoD verified)
    CP->>GIT: Verify CAS digest -> push agent/<slice>-<run_id>-<short_sha>
    CP->>WORM: Append HITL_APPROVED & BRANCH_PUBLISHED



3. Retained Controls vs. Temporary Trade-Offs
Capability	Status in Copilot-only Mode	Notes / Compensating Controls
Server-derived SoD	Retained (100%)	Enforced in FastAPI via Entra ID claims (approver_id != requester_id).
Anti-TOCTOU CAS (SHA-256)	Retained (100%)	Any local edit after submission invalidates the approval (409 STALE_DIGEST).
agent/* branch isolation	Retained (100%)	main direct pushes blocked by Control Plane and Git branch protection.
WORM + SIEM reconciliation	Retained (100%)	Every submission, DENY, approval, and publish is hash-chained.
Centralized FinOps token routing	Degraded	Budget tracking covers Control Plane runs/CI; Copilot seat spend stays in GitHub.
Pre-inference PIIGuard	Degraded	Requires .copilotignore and GitHub Enterprise content exclusions on workstations.
Headless background runs	Limited	Depends on GitHub Enterprise actions/agents rather than local Ollama workers.
4. Migration Path to Hybrid Router
Phase V0/V1 (Copilot-only): keep submit-diff ingestion and all PEP/PDP, CAS, SoD, and WORM contracts unchanged.
Phase V1/V2 (Router enabled): add ollama-local and azure-openai-private providers to AgentSpec.models; VS Code can still use Copilot for interactive editing while background runs use the governed router.
---

### 2. `docs/02-architecture/concurrency-and-branches.md`

```markdown
# Multi-User Concurrency & Branch Isolation (`concurrency-and-branches.md`)

| Metadata | Value |
| :--- | :--- |
| **Location** | `docs/02-architecture/concurrency-and-branches.md` |
| **Status** | Reference V0 / V1 |
| **Owner** | Platform / Backend Engineering |
| **Audience** | Backend Engineers, Tech Leads, QA |

---

## 1. Core Guarantees

Multiple developers and agents frequently target the same repository simultaneously. Agent Harness prevents clobbered diffs and race conditions using four rules:

1. **Run-scoped isolation:** every execution receives a unique `run_id` and a `tenant_id`-scoped state record.
2. **Deterministic branch naming:** `agent/<slice>-<run_id>-<short_sha>` (never reusing a colleague's branch).
3. **Optimistic `PostgreSQL` CAS locking:** approvals bind `(run_id, artifact_sha256, base_commit_sha)` inside serializable/versioned transactions.
4. **No force-pushes on approved branches:** `Git Publisher` rejects force-push operations and enforces branch protection rules on `main`.

---

## 2. Two-Developer Conflict Scenario

| Step | Developer A (`run-101`) | Developer B (`run-102`) | Control Plane Response |
| :---: | :--- | :--- | :--- |
| **1** | Starts from `main @ sha_abc` | Starts from `main @ sha_abc` | Both runs locked to `base_commit_sha = sha_abc`. |
| **2** | Gets `HITL_3` approval & publishes `agent/auth-run-101-sha_abc` | Gets `HITL_3` approval on `sha_abc` | `run-101` succeeds; `WORM` records `BRANCH_PUBLISHED`. |
| **3** | PR merges into `main` (`main` is now `sha_def`) | Attempts to publish `run-102` | `CAS` check sees `sha_abc != sha_def` → **`409 STALE_DIGEST`**. |
| **4** | — | Rebases onto `sha_def`, re-runs CI, gets fresh `HITL` | Clean publish on `agent/auth-run-102-sha_def`. |

---

## 3. Queue & Retry Semantics (`RabbitMQ` / Broker)

* **Idempotency keys:** `(tenant_id, idempotency_key)` deduplicates retries from `VS Code` or portals.
* **Bounded retries:** `max_retries` (`0..5` in `AgentSpec`) with exponential backoff; transient `Ollama` timeouts do not bypass `PDP`.
* **Dead-Letter Queue (`DLQ`):** exhausted jobs move to `dlq.harness.<tenant_id>` with a `WORM` fai
