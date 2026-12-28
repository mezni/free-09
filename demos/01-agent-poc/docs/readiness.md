# Agent Harness — Production Readiness Tracker

**Project:** Agent Harness (App & BI Governed Automation)\
**Target Architecture:** Local Docker POC → Azure Production (`ENVIRONMENT=azure`)\
**Security Posture:** Default Deny, Anti-TOCTOU, WORM Audit Trail

---

## 1. Completed (POC Phase)

### Core Architecture & Infrastructure

* \[x\] **Monorepo & Tooling:** `uv` workspace initialized for Python services (`control-plane`, `mcp-gateway`) and `pnpm` setup defined for `apps/web-console`.
* \[x\] **Local Stack:** Docker Compose orchestration running `mcp-gateway` (`:8080`), `control-plane` (`:8000`), `db-bi` (PostgreSQL 16 mock), and `git-bare`.
* \[x\] **Adapter Pattern (Ports & Adapters):** Abstract protocols defined in `adapters.py` (`AuthVerifier`, `SecretProvider`, `WormAuditSink`) with `factory.py` switching based on `ENVIRONMENT`.
* \[x\] **VS Code Integration:** `.vscode/mcp.json` configured for App (`agent-dev`) and BI (`agent-bi`) workflows.

### Security, Governance & Audit

* \[x\] **Default Deny Auth:** Role and tenant validation (`resolve_principal`, `ROLE_TOOLS`) returning `401 Unauthorized` / `403 Forbidden`.
* \[x\] **Guardrails Engine (`guardrails.py`):**
  * \[x\] SQL read-only enforcement (blocking `DROP`, `DELETE`, `UPDATE`, `INSERT`).
  * \[x\] Automatic SQL `LIMIT` injection (default `100`, max `500`).
  * \[x\] Secret regex scanning on request payloads (`403 Forbidden`).
  * \[x\] PII masking (`email`, `ssn`, `phone`, `credit_card` → `***REDACTED***`).
* \[x\] **Anti-TOCTOU Protection:** Payload SHA-256 digest verification via `X-Approval-Digest` header (`409 Conflict` on mismatch).
* \[x\] **Git Guardrails:** Blocking direct pushes/operations against `main`/`master` branches (`git_pr` restricted to feature branches).
* \[x\] **WORM Audit Chain (Local):** Append-only (`O_APPEND`) JSONL logger (`audit.jsonl`) with SHA-256 hash-chaining (`prev_hash` → `entry_hash`) and `trace_id` correlation.
* \[x\] **Isolated Execution:** Ephemeral test runner (`worker/isolated_pytest.py`) enforcing `--network=none`, `--read-only`, and `--cap-drop=ALL`.

### Quality, Automation & Documentation

* \[x\] **CI Pipeline:** GitHub Actions workflow (`.github/workflows/ci.yml`) running `ruff`, `pytest`, and `docker compose build`.
* \[x\] **Acceptance Tests:** `tests/test_poc_acceptance.py` validating `401`, `403`, `409`, PII masking, and hash-chain integrity.
* \[x\] **Operational Scripts:** `infra/scripts/demo_flow.sh` and idempotent `infra/scripts/reset_demo.sh`.
* \[x\] **Documentation & Diagrams:** `README.md`, `presentation.md` (Marp), and Mermaid diagrams (Architecture, Sequence, Component, Class, Use Case, Activity, State Machine).
* \[x\] **Web Console Prototype:** React/TypeScript/Tailwind UI (`apps/web-console`) for interactive MCP calls and trace inspection.

---

## 2. Remaining for Production Readiness

### A. Azure Adapter Implementation (`ENVIRONMENT=azure`)

* \[ \] **Identity (`EntraIdAuthVerifier`):** Replace mock headers (`X-Agent-Role`, `X-Tenant-Id`) with real Microsoft Entra ID OIDC JWT/JWKS validation and group/app-role mapping.
* \[ \] **Secrets (`KeyVaultSecretProvider`):** Integrate Azure Key Vault using Managed Identity (zero hardcoded secrets or `.env` files in prod).
* \[ \] **Immutable Audit (`AzureBlobWormSink`):** Implement Azure Blob Storage append-blob writer backed by an account-level **immutability policy (WORM)** (time-based retention or legal hold).

### B. Infrastructure & Networking (Azure)

* \[ \] **Infrastructure as Code (IaC):** Author Terraform or Bicep modules for Azure Container Apps (ACA), Virtual Network (VNet), Private Endpoints, Key Vault, and Blob Storage.
* \[ \] **Internal TLS & mTLS:** Enforce HTTPS/TLS between `mcp-gateway`, `control-plane`, and `web-console`; restrict `control-plane` to internal VNet ingress only.
* \[ \] **Database Hardening:** Connect `control-plane` to production read-replicas using a dedicated, least-privilege read-only DB role (`SELECT` only, statement timeouts enabled).
* \[ \] **CORS & API Gateway:** Configure strict origin allowlists for `apps/web-console` and consider fronting `mcp-gateway` with Azure API Management (APIM) for rate limiting and throttling.

### C. Observability, Alerting & Audit Operations

* \[ \] **Distributed Tracing & Metrics:** Export OpenTelemetry (`trace_id`, latency, `ALLOW`/`DENY` counters) to Azure Monitor / Application Insights.
* \[ \] **Security Alerting:** Set up automated alerts for repeated `401`/`403` bursts, `409` anti-TOCTOU conflicts, and `SECRET_DETECTED` events.
* \[ \] **Chain Verification Job:** Schedule a periodic background job to verify the cryptographic integrity of the SHA-256 hash chain in Azure Blob Storage.
* \[ \] **Audit Read API:** Add a secured, read-only `GET /audit/recent` endpoint on `control-plane` for `admin`/`RSSI` roles to power the React console.

### D. Web Console (`apps/web-console`) Productionization

* \[ \] **Dockerfile & Deployment:** Add a multi-stage Dockerfile (Vite build → hardened Nginx) and deploy to ACA or Azure Static Web Apps.
* \[ \] **User Authentication:** Integrate MSAL (Microsoft Authentication Library) so users sign in via Entra ID SSO instead of manually selecting roles.

### E. Security, Compliance & Operational Readiness

* \[ \] **Penetration Testing & Red Teaming:** Validate SQL parser against advanced bypass techniques (CTEs, comments, stacked queries, dialect quirks) and expand PII/secret regex patterns.
* \[ \] **CI/CD Promotion Pipeline:** Extend GitHub Actions with container vulnerability scanning (e.g., Trivy), image signing, and staged deployments (`dev` → `staging` → `prod`) with manual approvals.
* \[ \] **Disaster Recovery & Runbooks:** Define RPO/RTO targets, backup/restore procedures for configuration and audit indexes, and on-call incident response runbooks.
* \[ \] **Governance Approval:** Formal sign-off from DSI and RSSI teams covering data residency, PII handling, and WORM retention duration.
