# PII Protection, Scoped RAG & MCP Guardrails (`pii-and-mcp-guardrails.md`)

| Metadata | Value |
| :--- | :--- |
| **Location** | `docs/03-security-and-governance/pii-and-mcp-guardrails.md` |
| **Status** | Reference V0 / V1 (SOX / RSSI) |
| **Owner** | Security / Data (`BI`) |
| **Audience** | RSSI, Data Stewards, Platform Engineers |

---

## 1. Personal Data Protection (`PIIGuard`)

In an **insurance** context (policyholder records, claims, health data, banking details), **`PIIGuard`** executes deterministically **before any prompt or context leaves the local boundary** (`mode: "redact_before_cloud"`):

* **Detected & Masked Entities:** Policy numbers, IBAN/BIC, national/tax IDs (NIR/SSN), emails, phone numbers, postal addresses, and named individuals (deterministic regex + local NER).
* **Fail-Closed Policy:** If `PIIGuard` errors or times out, cloud escalation (`Azure OpenAI`) is **blocked immediately**. The run either falls back to local `Ollama` or terminates with `DENY` (`PIIGUARD_UNAVAILABLE`), emitting a `WORM` audit event.
* **Read-Only BI Access (`agent-bi-sql-ro`):**
  * Dedicated database account with **`SELECT`-only** privileges (DDL/DML blocked at DB level).
  * Enforced query timeout, maximum row cap, and mandatory column masking for regulated fields.

---

## 2. Scoped RAG & Multi-Tenant Cache Isolation

* **Mandatory Namespaces:** `tenant:{tenant_id}:team:{team}:{domain}` (e.g., `tenant:ins-01:team:bi:kpi`).
* **ACL Filtering (Ingestion & Query):** Documents missing a `required_acl` tag matching the caller's server-derived claims are excluded unconditionally. Cross-team queries (`app` ↔ `BI`) return `0` documents.
* **Scoped Cache Keys:**
  ```text
  cache_key = SHA256(tenant_id || team || rules_version || repo_ref || normalized_query)


Shared caches across tenants or teams are prohibited.

3. Hardened MCP Gateway & Anti-SSRF

Every tool invocation from the Data Plane passes through the MCP Gateway (PEP):

Tool & Domain Allowlist: Only tools explicitly listed in AgentSpec.allowed_tools and target hosts declared in the policy allowlist are permitted.
Anti-SSRF Enforcement: Unconditional rejection of:
Private RFC 1918 ranges (10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16) unless explicitly routed to an approved internal endpoint.
Loopback (127.0.0.0/8, ::1), link-local (169.254.0.0/16), and cloud metadata endpoints (169.254.169.254).
Resource & Execution Bounds: Hard CPU, memory, and execution-time quotas inside the runner sandbox; network egress disabled by default; payload truncation on oversized responses.
Audit Logging: Every MCP call logs (run_id, tool_name, target_digest, decision, latency_ms) to OpenTelemetry and WORM without raw secrets or unredacted PII.
4. Residual Risk — Split-Plane (Copilot-only) Mode

When developers use GitHub Copilot directly in VS Code, prompts leave the workstation before reaching Agent Harness's PIIGuard. Compensating controls required at the client level:

Enable GitHub Enterprise content exclusions and maintain .copilotignore covering sensitive schemas, policyholder fixtures, and secrets.
Keep Agent Harness responsible for server-side diff hashing (SHA-256), CI/SAST scanning, SoD, agent/* branch publishing, and WORM logging.
---

### 3. `docs/04-specs-and-workflows/agentspec-schema.md`

```markdown
# Declarative `AgentSpec` & `WorkflowSpec` Schema (`agentspec-schema.md`)

| Metadata | Value |
| :--- | :--- |
| **Location** | `docs/04-specs-and-workflows/agentspec-schema.md` |
| **Status** | Reference V0 / V1 |
| **Owner** | Platform / Architecture |
| **Validator** | `Pydantic v2` (`backend/control_plane/pap_compiler.py`) in CI |

---

## 1. Design Principle

Teams never deploy arbitrary agent code to production. Every agent is declared as a versioned **`AgentSpec` YAML** file compiled and validated by the Control Plane (`PAP`). Any spec violating a security invariant (`Default Deny`, missing `SoD` on mutations, or permitting `main` pushes) **fails CI immediately**.

---

## 2. Example `AgentSpec` (`agent-dev-patch.yaml`)

```yaml
apiVersion: agentharness.io/v1
kind: AgentSpec
metadata:
  id: agent-dev-patch
  version: "1.2.0"
  owner: team-app-platform
  domain: app

orchestration:
  adapter: langgraph               # Future: microsoft-agent-framework
  pattern: producer_reviewer       # pipeline | producer_reviewer | evaluator_optimizer
  max_retries: 2
  timeout_seconds: 180

identity_and_access:
  default_effect: DENY
  required_teams: ["app"]
  allowed_tools:
    - mcp.git.read_diff
    - mcp.sandbox.run_pytest
    - mcp.sandbox.run_linter
  rag_namespaces:
    - "tenant:${tenant_id}:team:app:architecture"

models:
  primary_provider: ollama-local
  fallback_provider: azure-openai-private
  require_pdp_egress_check: true
  pii_guard_mode: redact_before_cloud

governance:
  mutation_scope: branch_only      # read_only | branch_only (main is always forbidden)
  branch_pattern: "agent/{slice}-{run_id}-{short_sha}"
  hitl_gate:
    required: true
    stage: HITL_3_CODE
    approver_roles: ["tech-lead", "tech-lead-backup"]
    enforce_sod: true              # approver_id != requester_id (and != producer_actor_id)
    bind_cas_digest: true          # binds (run_id, artifact_sha256, base_commit_sha)

finops:
  max_tokens_per_run: 32000
  on_budget_exceeded: hard_stop    # hard_stop | fallback_local_only

audit:
  worm_events:
    - RUN_REQUESTED
    - DENY
    - HITL_APPROVED
    - ANTI_TOCTOU_MISMATCH
    - BRANCH_PUBLISHED
3. Mandatory Pydantic v2 Validation Rules (CI Gates)
Field	Validation Rule	Failure Behavior
identity_and_access.default_effect	Must equal "DENY".	CI build fails.
governance.mutation_scope	Must be "read_only" or "branch_only". "main" or "direct_push" rejected.	CI build fails.
governance.hitl_gate.enforce_sod	Must be true whenever mutation_scope == "branch_only".	CI build fails.
governance.hitl_gate.bind_cas_digest	Must be true whenever hitl_gate.required == true.	CI build fails.
models.pii_guard_mode	Must be "redact_before_cloud" whenever fallback_provider is a cloud endpoint.	CI build fails.
orchestration.max_retries	Must be between 0 and 5.	CI build fails.
4. WorkflowSpec E2E Digest Chaining

A WorkflowSpec links multiple AgentSpec stages so downstream stages cannot execute on stale upstream approvals:

Stage	Producing AgentSpec	Output Digest	Required Upstream Digest
1 — Functional	agent-func-specs	func_sha256	—
2 — Architecture	agent-tech-arch	arch_sha256	func_sha256 (APPROVED_CAS)
3 — Development	agent-dev-patch	code_sha256	arch_sha256 (APPROVED_CAS)
4 — UAT	agent-uat-runner	uat_report_sha256	func_sha256 + code_sha256

If an upstream digest changes, the Control Plane rejects downstream execution with 409 DIGEST_MISMATCH_BLOCKED and writes a WORM event.

---

### 4. `docs/06-operations-and-runbooks/go-live-checklist-v1.md`

```markdown
# Go-Live Checklist — V1 Pilot Production (`go-live-checklist-v1.md`)

| Metadata | Value |
| :--- | :--- |
| **Location** | `docs/06-operations-and-runbooks/go-live-checklist-v1.md` |
| **Status** | Release Gate — Mandatory for V1 Pilot (`app` + `BI`) |
| **Sign-Off Required** | DSI, RSSI, Architecture Lead, SRE/Ops Owner |

---

## 1. Security & Identity Gates (RSSI Blocker)

| # | Control | Verification Evidence | Owner | Status |
| :-: | :--- | :--- | :--- | :---: |
| **S1** | **`Microsoft Entra ID` (`OIDC`) live** with group mapping (`app`, `bi`, `architect`, `rssi`, backup roles). | Integration test with expired/forged JWT returns `401`/`403`. | IAM / Security | `[ ]` |
| **S2** | **`mTLS` / `SPIFFE` inter-services** between Control Plane, runner sandbox, `MCP` gateway, and Git publisher. | Negative test with invalid cert fails handshake. | SRE / SecOps | `[ ]` |
| **S3** | **`SoD` enforced server-side** (`approver_id != requester_id`), including documented backup approver flow. | Adversarial `pytest`: self-approval returns `403 SOD_VIOLATION`. | Security | `[ ]` |
| **S4** | **Anti-TOCTOU `CAS` (`SHA-256`)** active under concurrent `PostgreSQL` transactions. | Test modifying 1 byte post-`HITL` or advancing `main` returns `409 STALE_DIGEST`. | Backend Lead | `[ ]` |
| **S5** | **Sandbox isolation & `MCP` anti-SSRF** (network off by default, metadata IPs blocked, CPU/RAM caps). | Test probing `169.254.169.254` and RFC 1918 blocked and logged. | SecOps | `[ ]` |
| **S6** | **`PIIGuard` fail-closed** active before any cloud fallback (`Azure OpenAI`). | Simulated `PIIGuard` timeout blocks cloud egress cleanly. | Data / Security | `[ ]` |
| **S7** | **Zero secrets in logs/spans** and managed secret vault rotation verified. | Log/OTel scan across test runs yields `0` secret hits. | SecOps | `[ ]` |

---

## 2. Auditability & Observability Gates (SOC / SOX Blocker)

| # | Control | Verification Evidence | Owner | Status |
| :-: | :--- | :--- | :--- | :---: |
| **A1** | **`WORM` storage immutable** (`S3 Object Lock` enabled with approved retention policy). | Attempt to overwrite/delete an audit object is denied by storage layer. | SRE / Cloud | `[ ]` |
| **A2** | **Hash chain integrity** (`prev_hash` → `entry_hash`, monotonic `worm_seq`). | Verification script passes across full pilot history. | Backend Lead | `[ ]` |
| **A3** | **`WORM` ↔ SIEM reconciliation job** running every 5 min with active SOC alert (`WORM_SIEM_GAP`). | Simulated dropped event triggers alert within SLA. | SOC / SRE | `[ ]` |
| **A4** | **`OpenTelemetry` correlation** links `trace_id`, `run_id`, `tenant_id`, and `worm_entry_hash`. | Sample end-to-end trace inspected in Collector/SIEM. | SRE | `[ ]` |

---

## 3. Reliability, FinOps & Concurrency Gates (DSI Blocker)

| # | Control | Verification Evidence | Owner | Status |
| :-: | :--- | :--- | :--- | :---: |
| **R1** | **`FinOps` hard-stop** active per `tenant_id`/team (`Redis` + `PostgreSQL`). | Exceeding test quota returns `429 FINOPS_BUDGET_EXCEEDED` and logs `FINOPS_CUTOFF`. | FinOps / Backend | `[ ]` |
| **R2** | **Idempotency & DLQ (`RabbitMQ`)** verified for submissions, approvals, and `Ollama` timeouts. | Duplicate request produces single run; failed job lands cleanly in DLQ. | Backend Lead | `[ ]` |
| **R3** | **Multi-user concurrency** tested on same repo (`agent/<slice>-<run_id>-<short_sha>`, no force-push). | 2 parallel runs isolated; branch conflict requires clean rebase. | QA / Backend | `[ ]` |
| **R4** | **Backup / Restore DRP drill** completed for `PostgreSQL`, `Redis`, and object storage. | `RPO` and `RTO` measured and signed off. | SRE | `[ ]` |

---

## 4. Quality, Supply Chain & Operations Gates

| # | Control | Verification Evidence | Owner | Status |
| :-: | :--- | :--- | :--- | :---: |
| **Q1** | **CI green on all suites:** `AgentSpec` `Pydantic v2`, `pytest` (unit + adversarial), `Vitest`, `Playwright`, SAST/CVE. | Latest release pipeline run green with `0` critical/high CVEs. | DevOps / QA | `[ ]` |
| **Q2** | **Read-only `BI` role verified** (`agent-bi-sql-ro`). | Attempted `INSERT`/`UPDATE`/`DELETE` fails at DB level. | DBA / BI Lead | `[ ]` |
| **Q3** | **Runbooks published & drilled** (`anti-TOCTOU`, `WORM` gap, `Ollama` fallback, `Entra ID` revocation). | Tabletop review completed with on-call team. | SRE / SecOps | `[ ]` |
| **Q4** | **Formal sign-off** (DPA, data residency, retention periods, pilot scope). | Approved decision record linked in `WORM`/change ticket. | DSI / RSSI | `[ ]` |

---

## 5. Final Go / No-Go Decision

* **GO** requires **100% pass** on Sections 1–2 and zero open Critical/High defects in Sections 3–4.
* **NO-GO** is automatic if any `SoD`, `anti-TOCTOU`, `PIIGuard`, `WORM`, or `main`-branch protection te
