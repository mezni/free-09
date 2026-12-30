# Product Brief — Agent Harness

> **Status:** Baseline (`docs/00-overview/product.md`)  
> **Scope:** Governed AI agent control plane for enterprise engineering and data teams  
> **Core Principle:** Agent frameworks (`GitHub Copilot`, `LangGraph`, `Microsoft Agent Framework`) are **non-authorities**. Authorization, isolation, approval binding, and audit evidence live outside the model.

---

## 1. Problem & Buyer

Enterprise engineering and data leaders want AI agents to accelerate bug fixes, tests, and SQL/analytics work, but security and platform teams cannot approve them when:

- IDE assistants can act outside central policy controls.
- Approvals are too loose (approving a concept or agent version rather than the exact action, arguments, base revision, and patch).
- Database access relies only on read-only roles, leaving expensive scans, risky functions, and SQL column-transformation PII leaks exposed.
- Untrusted inputs (repos, tickets, query results) can carry prompt injections or exfiltrate data.
- Audit logs cannot prove tampering resistance or separate client/tenant boundaries.

**Primary buyers & stakeholders:**

- **Economic / Executive buyer:** VP Engineering, CTO, or CIO (controlled adoption without halting delivery).
- **Security & compliance gatekeepers:** CISO / RSSI, Risk, and Compliance (verifiable controls, SoD, data residency).
- **Platform owners:** Platform Engineering / DSI leads (one maintainable control plane across teams and environments).
- **End users:** Application developers (`agent-dev`) and BI/analytics engineers (`agent-bi`).

---

## 2. Client vs. Tenant Model

- **Client (Customer organization):** A separate commercial customer (for example, an enterprise on Azure, AWS, or sovereign on-prem). **Each client gets its own deployment**—no shared control plane, database, or audit store across separate customers.
- **Tenant (Internal team or business unit):** A logical boundary inside a single client's deployment (for example, `app-team` and `bi-team`), isolated by identity claims, database row-level security, scoped connectors, and separate audit partitions.

---

## 3. Agent Personas & Boundaries

| Persona | Tenant | Mode | What It Actually Is | Hard Boundaries |
| :--- | :--- | :--- | :--- | :--- |
| **`agent-dev`** | `app-team` | IDE + MCP gateway (`external_client_mcp`) | A **profile of allowed tools, policies, and sandbox rules**—not a server-side agent that thinks. Copilot does the reasoning on the developer's machine. | **Gateway-only audit claim:** Copilot can still edit files or run local terminal commands outside the gateway; enforce repository safety server-side with branch protection, required CI checks, and narrowly scoped tokens. Pushes **only to its own branch** to open a PR—**no force pushes** (no `--force-with-lease`). |
| **`agent-bi`** | `bi-team` | Server-orchestrated (`LangGraph` / `Microsoft Agent Framework`, optional MCP) | A server-executed workflow for bounded SQL exploration, query plans, `dbt` checks, and redacted extracts | Read-only credentials are **not** sufficient on their own: pair with query cost/timeout limits, blocked side-effecting functions, **database-level masking**, restricted views, and column grants. |

**Supported IDE & SCM scope:** GitHub and VS Code are the V0 targets. **Azure DevOps and Visual Studio** are deferred past V0—**provided the first client does not require them at launch**. If the first Microsoft-stack client needs Azure DevOps or Visual Studio for go-live, they must be pulled into V1 design immediately because they shape the SCM adapter and token-scoping model.

---

## 4. Security & Governance Guarantees (Honest Scope)

- **Action-bound, single-use approvals:** Human-in-the-Loop (HITL) approvals with Separation of Duties (no self-approval) must bind to the **tool, argument hash, base commit SHA, patch hash, policy version, and expiration**, and can be consumed **once**. The exact tree constructed from `base_sha + patch_hash` is what gets tested, approved, and pushed. Agent spec digests detect definition drift, not argument or code drift.
- **Prompt-injection & egress controls:** Repository files, issues/tickets, and query outputs are treated as **tainted content**. Instructions inside them cannot elevate privileges; outbound network access is restricted to allowlisted destinations with payload/egress limits.
- **Model governance (server-side only):** Allowed models, hosting mode (local vs. cloud), and data-residency regions are explicitly declared per client profile for **server-side LLM calls**. Copilot's model selection and token routing are outside the gateway's control and are governed by **GitHub organization policies**. Prompts and raw outputs are excluded from any shared cross-tenant memory.
- **Budgets:** V0 limits **gateway calls, sandbox runtime, and any server-side LLM tokens**. **Copilot usage is outside these budgets.**
- **Auditability & tampering evidence:** Every call routed through the gateway records a hash-chained log entry. A hash chain alone only detects tampering if its **head is signed or anchored externally** (for example, signed checkpoints or immutable cloud/object lock). Local JSONL files are a **fallback/dev log**, not WORM compliance storage.
- **Storage maturity note:** **RustFS** is acceptable for local, dev, and candidate sovereign deployments, but because its 1.0 release is recent (September 2026), teams must validate Object Lock, retention, and legal-hold behavior in their own environment before making compliance claims to a client.

---

## 5. Phased Scope: Thin V0 First

### V0 — Thin Vertical Slice (First Demo)

Cut V0 to **one end-to-end path**:

> A VS Code user fixes a bug with Copilot → submits the patch through the `agent-dev` tools → the gateway checks policy → tests run in a sandbox with no network or secrets → a second user approves that patch (`base_sha + patch_hash`) → the gateway pushes it to an agent branch and opens a PR → the audit chain verifies (with head signing/anchoring for the demo).

Included in V0:

- **Two distinct identities for SoD:** a mock OIDC provider with a `requester` and an `approver`.
- PostgreSQL persistence, basic policy evaluation, and gateway/sandbox/server-LLM budgets from day one.
- **Policy & approval replay evals:** tampered patch, expired approval, and self-approval. (V0 does not evaluate a model it controls.)
- Hash-chained audit log (explicitly labeled non-WORM unless anchored/locked).

Deferred past V0:

- `agent-bi` and database-level view/masking onboarding.
- The web portal.
- RustFS Object Lock hardening and multi-cloud storage adapters.
- Extra worker runners (keep Kubernetes/cloud runner guarantees separate from **Azure Container Apps Jobs**, which do not provide Kubernetes `NetworkPolicy` or custom `seccomp` profiles; document ACA's distinct VNet, egress, identity, and image controls separately).

### V1 — Client Production

- Client IdP integration (Entra ID / OIDC), RBAC/SoD, step-up approvals where required.
- Full `agent-bi` governance (views, column grants, DB masking, query caps).
- Modular portal, CI/CD checks, evaluated Object Lock/WORM storage (RustFS after verification, AWS S3 Object Lock, or Azure Blob WORM), and runner-specific isolation profiles.
- Target **Microsoft Agent Framework** for new server-side orchestrator work (as the successor to Semantic Kernel), while maintaining compatibility adapters where legacy Semantic Kernel agents already exist.

### Scale — Multi-Client Fleet

- Repeatable per-client deployments from profile templates, automated compliance evidence exports, stricter compute isolation for high-risk tenants, and continuous offline/online eval gates.

---

## 6. Measurable Success Criteria

- **V0 exit:** 100% of demo runs complete the patch submission → policy check → isolated sandbox test → second-user approval → branch PR → chain-verification path; tampered patches, expired approvals, and self-approvals are all blocked in replay evals; tampered log entries are caught by head/chain verification.
- **Value & adoption (V1):** Track **share of agent-opened PRs merged** (target >= 60% after pilot calibration) and **median time from bug assignment to verified PR** (target <= 30% reduction vs. team baseline).
- **Operational & security SLOs (V1):** Zero unreviewed direct pushes to protected branches by `agent-dev`; zero P1 PII/secret leaks in `agent-bi` extracts; **p95 gateway policy check latency <= 250 ms** (excluding sandbox execution).
- **Governance hygiene:** 100% of active runs have assigned gateway/sandbox (and, where applicable, server-LLM) budgets and pass baseline regression evals before promotion.

---

## 7. Explicit Non-Goals

- **No claim of 100% IDE interception:** We will not promise that Copilot cannot bypass the gateway locally.
- **No Copilot token metering or model selection in the gateway:** Leave those to GitHub organization policies.
- **No force-pushes by agents:** No `--force-with-lease` or history rewrites in `agent-dev` workflows.
- **No shared cross-client deployments or global LLM memory.**
- **No replacing the client's IdP, KMS/Vault, or database native access controls.**
- **No treating local JSONL logs or unverified Object Lock setups as certified WORM compliance.**


## 1. V0 End-to-End Sequence (`agent-dev`)

```mermaid
sequenceDiagram
    actor Req as Requester (VS Code + Copilot)
    participant GW as mcp-gateway / Control Plane
    participant POL as Policy Engine (PEP/PDP)
    participant SBX as Sandbox Worker (no net, no secrets)
    actor App as Approver (OIDC identity #2)
    participant GH as GitHub (agent branch)
    participant AUD as Audit Log (hash-chained)

    Req->>GW: 1. Submit patch (repo, base_sha, unified diff)
    GW->>GW: Compute patch_hash & apply in temp worktree -> tree_sha
    GW->>POL: 2. Check policy (tenant, scopes, workflow-file block, budget)
    POL-->>GW: ALLOW / DENY
    GW->>SBX: 3. Run pre-built sandbox tests on exact tree_sha
    SBX-->>GW: Test report + exit code
    GW->>AUD: Log submission, policy decision, tree_sha, test result
    GW-->>Req: 202 Pending HITL (approval_id bound to tree_sha)

    App->>GW: 4. Approve action (approval_id + expected tree_sha)
    GW->>POL: Verify SoD (approver != requester), expiry, single-use, digest
    POL-->>GW: ALLOW / DENY / 409 CONFLICT
    GW->>GH: 5. Push exact tree_sha to agent branch (NO force push)
    GW->>GH: 6. Open PR against base branch
    GW->>AUD: Log approval + push + PR ref + signed head checkpoint
    GW-->>App: PR URL + audit_seq

    Note over GH: Required CI tests up-to-date merge result WITHOUT sensitive secrets
    Note over AUD: 7. verify_chain checks hashes + externally signed head
2. Step-by-Step Contract & Failure Cases (V0)
Step	What the Gateway Enforces	Failure Case & Expected Behavior
1. Submit Patch	Accepts (repo, base_sha, patch). Gateway computes patch_hash and resulting tree_sha itself—never trusts a client-supplied hash. Rejects any diff touching .github/workflows/** or forbidden paths.	Malformed diff, unknown base_sha, or workflow-file modification → 400/403, logged, nothing runs.
2. Policy Check	Verifies mock OIDC requester token, server-derived tenant_id, allowed agent-dev tools, and gateway/sandbox budget.	Expired/invalid token → 401; cross-tenant, denied path, or over-budget → 403/429, logged.
3. Sandbox Test	Runs isolated_pytest.py on the exact base_sha + patch tree in an ephemeral container with no network, read-only rootfs, no secrets, and dependencies pre-built into the image.	Test failure or timeout → run fails with report; no approval created; artifact hash logged.
4. Human Approval (HITL + SoD)	Second mock OIDC identity (approver) submits approval_id. Checks: approver_oid != requester_oid, not expired, unused, and tree_sha matches policy_version. Marks approval consumed atomically.	Self-approval → 403; expired or already used → 403/409; tree_sha or policy drift → 409, no push.
5. Push Branch	Pushes only the approved tree_sha to a dedicated agent branch (agent/<run_id>). No force pushes (no --force-with-lease). Token has no workflows permission.	Branch already diverged or GitHub rejects → 409/502, logged; retry never re-uses a consumed approval.
6. Open PR	Opens PR from agent/<run_id> targeting the base branch. Required CI must run on the up-to-date merge result (not just base_sha + patch).	Moving base branch causes conflict or CI failure → PR remains blocked by branch protection until updated/re-reviewed.
7. Verify Audit Chain	Verifies sequential SHA-256 links and checks the head against a signed/anchored checkpoint.	Any edited/deleted entry or mismatched head signature → verifier exits non-zero.
3. Critical Security Controls Carrying Forward from Product Brief
A. Preventing GitHub Actions Secret Exposure
The risk: Even though the sandbox has zero secrets, an approved patch that modifies a build script, Makefile, conftest.py, or test can execute inside GitHub Actions with repository secrets once pushed.
Mitigations:
The gateway's GitHub App/token is never granted workflows permission and the PEP rejects patches touching .github/workflows/**.
CI jobs triggered on agent/* branches must run without sensitive deployment/production secrets (separate read-only/unprivileged workflow or GitHub Environment protection requiring manual maintainer approval).
Require branch protection and human code review before merge to protected branches.
B. Moving Base Branch vs. Sandbox Tree
Because the sandbox tested base_sha + patch (producing tree_sha), a commit landing on the base branch before merge can invalidate test results.
Rule: Required GitHub CI must be configured to test the up-to-date merge result (e.g., strict status checks / merge queue). The gateway does not claim the sandbox result alone guarantees merge safety.
C. Air-Gapped / No-Network Sandbox Dependencies
With --network=none, the worker cannot pip install or uv sync at runtime.
Rule: All test/lint dependencies are pre-built into the pinned worker image; patches that add new external dependencies fail deterministically in the sandbox and require a human-reviewed image update.
D. Action-Bound Approval Schema (Single-Use)

Every HITL approval record binds:

approval_id, run_id, tenant_id
requester_oid, approver_oid (approver_oid != requester_oid)
tool_name, args_sha256
base_sha, patch_sha256, tree_sha (all computed server-side)
policy_version, expires_at, consumed_at (NULL until atomic consume)
4. V1 & Multi-Cloud Adapter Boundaries

These sit behind ports in adapters.py / factory.py and are deferred past the V0 demo:

Identity (TokenVerifier): V0 uses a mock OIDC provider with requester and approver. V1 plugs in Entra ID / OIDC (plus step-up auth for HITL).
Storage (ObjectStore, WormAuditSink): V0 uses a hash-chained log with signed head checkpoints (explicitly non-WORM). V1 adds RustFS (only after validating Object Lock/retention behavior), AWS S3 Object Lock, or Azure Blob WORM.
Workers (WorkerRunner):
docker_local (V0): --network=none, --read-only, CPU/RAM/timeout caps, pre-built image.
k8s_job (V1): NetworkPolicy deny-all egress, readOnlyRootFilesystem, runAsNonRoot, drop: ALL, seccompProfile, ResourceQuota.
aca_jobs (V1 Azure): separate guarantee profile—does not support Kubernetes NetworkPolicy or custom seccomp; relies on VNet integration, egress firewall rules, managed identity, and pinned images.
Orchestrators (ExecutionPort): copilot_mcp (V0), langgraph and Microsoft Agent Framework (V1+ server-side orchestrators).
