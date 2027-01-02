# Agent Harness — User Stories Backlog (`user-stories-backlog.md`)

| Métadonnée | Valeur |
| :--- | :--- |
| **Emplacement** | `docs/05-implementation/user-stories-backlog.md` |
| **Statut** | Référence V0 / V1 / V2 |
| **Propriétaire** | Produit / Architecture / DSI |
| **Audience** | DSI, RSSI, Product Owners, Tech Leads, Équipes `app` & `BI` |

---

## 1. Principes du Backlog

- Le backlog est aligné sur la stratégie **vertical slices** : prouver la gouvernance (V0) avant d'élargir le catalogue et l'infrastructure (V1/V2).
- Chaque story doit produire une preuve vérifiable (test automatisé, trace WORM, refus PEP/PDP, ou artefact SHA-256).
- Les stories sont ordonnées par criticité de contrôle : **Control Plane & sécurité d'abord**, puis exécution agentique, puis expansion catalogue.
- Nommage canonique : 1 `AgentSpec` = 1 livrable auditable figé par empreinte SHA-256. Les rôles runtime (producer/reviewer) ne sont pas comptés comme des AgentSpecs séparés.

---

## 2. Backlog priorisé

### Epic A — Control Plane, Identity & Governance (V0 / V1)

| ID | Persona | User Story | Acceptance Criteria (Given / When / Then) | Phase |
|---|---|---|---|---|
| US-01 | Platform Engineer | As a platform engineer, I want to define agents declaratively in YAML (`AgentSpec`) so teams never deploy custom unreviewed agent code. | Given an `AgentSpec` file, when it is validated in CI/compile-time, then Pydantic v2 rejects configs missing SoD rules where required, missing `default_effect: DENY`, or allowing direct push to `main`. | V0 |
| US-02 | Security Architect | As a security architect, I want `tenant_id`, `team`, and roles derived strictly from server-verified OIDC/Entra ID claims so callers cannot spoof identity. | Given a request containing forged `tenant_id` or `approver_id` in body/headers, when the PEP validates identity, then server-derived claims are used and the request is denied with `403 TENANT_MISMATCH` (or equivalent deny code) and no privileged action executes. | V0 / V1 |
| US-03 | RSSI | As an RSSI, I want every API call, MCP tool invocation, and Git publish guarded by PEP/PDP (Default Deny) so unauthorized actions fail closed. | Given an unmapped action or cross-team access (`app` ↔ `BI`) attempt, when evaluated by PDP/PEP, then the action returns `403` and a `DENY` event is appended to the WORM log. | V0 |
| US-04 | Compliance Officer | As a compliance officer, I want every security-critical event written to a hash-chained WORM log (`prev_hash` → `entry_hash`) and reconciled with the SIEM. | Given critical events (request, deny, approval, publish), when they are recorded, then `worm_seq` is strictly monotonic and any tampering/missing sequence triggers a `WORM_SIEM_GAP` alert within the agreed SLA (target < 5 min in V1). | V0 / V1 |

### Epic B — Core SDLC & Concurrency (V0 / V1)

| ID | Persona | User Story | Acceptance Criteria (Given / When / Then) | Phase |
|---|---|---|---|---|
| US-05 | Developer (`app`) | As a developer, I want to trigger `agent-doc-qa` from VS Code or the portal to query team-scoped docs with citations. | Given an authenticated `app` or `BI` user, when they query docs, then RAG filters strictly by `tenant_id + team + required_acl` and returns 0 unauthorized documents; responses include source citations. | V0 |
| US-06 | Developer (`app`) | As a developer, I want to trigger `agent-dev-patch` to propose a bugfix and unit tests on an isolated `agent/<slice>-<run_id>-<short_sha>` branch. | Given a scoped repo/task, when the run executes, then Agent 1 drafts code + tests, sandbox runs tests/linters/SAST, Agent 2 reviews, and no direct push to `main` occurs. | V0 |
| US-07 | Tech Lead | As a tech lead, I want to approve or reject a run in the React admin portal bound to `(run_id, artifact_sha256, base_commit_sha)` with enforced SoD. | Given a pending approval, when requester attempts self-approval, then API returns `403 SOD_VIOLATION`; when artifact/base digest changes after approval, publish returns `409 STALE_DIGEST`. | V0 |
| US-08 | Developer (`app`) | As one of two developers working on the same repo, I want concurrent runs isolated by `run_id` and branch name without force-pushes or overwritten diffs. | Given two parallel runs on same repo, when both execute, then distinct `agent/*` branches are created; if `main` advances mid-review, publish fails with `409 STALE_DIGEST` requiring rebase/re-run. | V0 / V1 |
| US-09 | Developer (Copilot-only) | As a developer using only GitHub Copilot, I want to submit IDE-generated diffs to Agent Harness (Split-Plane mode) to keep SHA-256, CI, SoD, and WORM. | Given a Copilot-generated diff submitted from IDE, when Control Plane receives it, then it computes/stores SHA-256, runs CI/SAST gates, enforces HITL+SoD, and publishes only to `agent/*` with WORM evidence. | V0 |

### Epic C — E2E Chain, BI & Legacy Modernization (V1 / V2)

| ID | Persona | User Story | Acceptance Criteria (Given / When / Then) | Phase |
|---|---|---|---|---|
| US-10 | PO / Architect | As a PO and architect, I want `agent-func-specs` (`func_sha256`) chained to `agent-tech-arch` (`arch_sha256`) so architecture cannot drift from approved business rules. | Given a `func_sha256` reference, when `agent-tech-arch` starts, then execution is blocked with `409 DIGEST_MISMATCH_BLOCKED` (or canonical stale-digest error) if the functional digest is missing or no longer matches the approved CAS reference. | V1 |
| US-11 | BI Analyst / Actuary | As a BI analyst, I want `agent-bi-sql-ro` to generate and execute read-only SQL with PIIGuard active so I can explore data safely. | Given a BI query request, when executed, then DB role is read-only with row limit/timeout; write attempts fail; cloud escalation is blocked/fails closed if PIIGuard cannot sanitize/authorize payload. | V1 |
| US-12 | FinOps Owner | As a FinOps owner, I want per-team daily token/cost caps with hard-stop or local Ollama fallback so cloud spend never exceeds budget. | Given a team budget threshold, when usage reaches/exceeds limit, then cloud escalation is blocked (or deterministic fallback applied per policy), request returns/records `429 FINOPS_BUDGET_EXCEEDED` (or policy-defined code), and `FINOPS_CUTOFF` is logged in WORM. | V1 |
| US-13 | Migration Lead | As a migration lead, I want `agent-legacy-extractor` and `agent-migration-port` to migrate legacy PHP/Python slices to Rust/React (Strangler Fig). | Given a selected legacy slice, when extraction and porting run, then characterization tests and API/data contract parity pass before any human cutover gate; publication remains on `agent/*` with HITL+SoD evidence. | V2 |

---

## 3. Non-functional / cross-cutting stories (à tracer en backlog technique)

| ID | Theme | Story | Acceptance Criteria | Phase |
|---|---|---|---|---|
| NFR-01 | Security Testing | As an RSSI, I want an adversarial test suite covering cross-tenant, TOCTOU, SoD bypass, and SSRF. | CI blocks merge if any critical security test fails (100% pass required for blocking cases). | V0/V1 |
| NFR-02 | Observability | As an SRE/Platform engineer, I want OpenTelemetry traces correlated with `run_id`, `tenant_id`, and `worm_entry_hash`. | A single incident can be reconstructed from trace + WORM record in < 5 min. | V1 |
| NFR-03 | Resilience | As a platform owner, I want idempotent submissions/approvals/publications and DLQ handling. | Duplicate delivery does not create duplicate publish/approval side effects; failed messages are inspectable and replayable. | V1 |
| NFR-04 | Accessibility & UX | As an approver, I want a clear review UI (diff, digest, policy reason, deny reason). | Portal shows SHA-256, base commit, requester/approver context, and actionable deny codes. | V0/V1 |

---

## 4. Definition of Ready (DoR)

A story is ready when:
- Scope is mapped to one `AgentSpec` or one Control Plane capability.
- Security impact is identified (PEP/PDP, SoD, CAS, WORM, FinOps, PII).
- Acceptance criteria include at least one negative/abuse case where relevant.
- Dependencies (Entra ID, Git provider, broker, object lock, model endpoint) are explicit.

## 5. Definition of Done (DoD)

A story is done when:
- Code + tests merged (unit/integration; adversarial for security-sensitive stories).
- OTel instrumentation added for critical path.
- WORM event(s) emitted for critical transitions (if applicable).
- Docs updated (`AgentSpec`, runbook, or architecture note).
- No bypass path to `main`, no secret leakage, and policy defaults remain deny-by-default.