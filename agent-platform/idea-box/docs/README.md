# Agent Harness — Documentation Index (`README.md`)

| Metadata | Value |
| :--- | :--- |
| **Platform** | Agent Harness (Zero-Trust Control Plane for Enterprise AI Agents) |
| **Domain** | Insurance IT (`app`, `BI`, `architecture`, `DSI / RSSI`, SOX-compliant) |
| **Status** | V0 (POC) → V1 (Pilot Production-Ready) → V2 (Scale) |
| **Stack** | `Python`/`FastAPI` (`uv`), `React`/`TS`/`Vite`/`Tailwind`/`shadcn/ui` (`pnpm`), `PostgreSQL`, `Redis`, `RabbitMQ`, `S3 Object Lock`, `LangGraph`, `MCP`, `OpenTelemetry` |

---

## 1. Quick Start by Role

| Role | Start Here | Key Documents |
| :--- | :--- | :--- |
| **DSI / Executive** | Vision & Market Differentiation | `01-vision-and-product/overview.md`, `07-client-delivery/presentation-executive.md`, `01-vision-and-product/roadmap-v0-v1-v2.md` |
| **RSSI / SecOps / Audit** | Zero-Trust, SoD, CAS, WORM | `03-security-and-governance/zero-trust-model.md`, `03-security-and-governance/sod-matrix.md`, `03-security-and-governance/pii-and-mcp-guardrails.md`, `06-operations-and-runbooks/go-live-checklist-v1.md` |
| **Architect** | Split-Plane & Declarative Specs | `02-architecture/system-architecture.md`, `04-specs-and-workflows/agentspec-schema.md` |
| **Developer (`app`) / `BI`** | Use Cases & Local Build | `01-vision-and-product/use-cases.md`, `03-security-and-governance/anti-toctou-cas.md` |

---

## 2. Documentation Map

* **`01-vision-and-product/`** — Product framing, insurance use-case catalogue, and V0/V1/V2 vertical-slice roadmap.
* **`02-architecture/`** — Control Plane vs. Data Plane separation, SI integration, `Split-Plane` Copilot-only mode, concurrency, and ADRs.
* **`03-security-and-governance/`** — `PEP/PDP/PAP`, `SoD` matrix, `CAS SHA-256` anti-TOCTOU, `PIIGuard` & `MCP` guardrails, `WORM` hash-chaining & SIEM reconciliation, and STRIDE threat model.
* **`04-specs-and-workflows/`** — Declarative `AgentSpec` / `WorkflowSpec` YAML schema (`Pydantic v2`) and E2E chained gates (`func → arch → dev → UAT`).
* **`05-guides/`** *(upcoming)* — Local setup (`uv`/`pnpm`/`Ollama`), `VS Code` developer flow, `HITL` approver portal, and `BI` read-only guide.
* **`06-operations-and-runbooks/`** — Go-Live V1 checklist, `FinOps` hard-stops, testing/golden dataset, and incident runbooks (`anti-TOCTOU`, `WORM` gap, DRP).
* **`07-client-delivery/`** — Client and executive presentations, demo script, and network/`Entra ID` prerequisites.

---

## 3. Core Architectural Principles

1. **Control Plane is the sole authority:** LLMs, `LangGraph` graphs, and `MCP` tools never enforce security, `SoD`, or publishing rights.
2. **Server-derived identity:** `tenant_id`, `team`, and `roles` come exclusively from verified `OIDC` / `Entra ID` claims.
3. **Anti-TOCTOU by construction:** Every `HITL` approval is bound to `(run_id, artifact_sha256, base_commit_sha)` and fails with `409 STALE_DIGEST` on drift.
4. **Copilot-only adaptable:** In environments restricted to GitHub Copilot, Copilot drafts in `VS Code` while Agent Harness governs hashing, CI/SAST, `SoD`, `agent/*` publishing, and `WORM` auditing (`Split-Plane` mode).

---

## 4. Metadata Standard for Scoped RAG

Every Markdown file indexed by `agent-doc-qa` or `agent-tech-arch` must carry ownership and ACL metadata (`owner`, `team`, `required_acl`, `rules_version`) so the Control Plane enforces strict `app` vs. `BI` isolation at ingestion and query time.

