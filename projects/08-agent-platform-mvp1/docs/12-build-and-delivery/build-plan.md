# Build Plan

| Field | Value |
|---|---|
| Document ID | AP-BUILD-001 |
| Version | 1.0.0 |
| Status | Draft |
| Owner | Engineering |
| Last updated | 2026-12-28 |

## 1. Delivery strategy

Build a narrow end-to-end workflow before broadening platform capabilities. MVP 0 creates the simulated customer environment. MVP 1 proves a developer can invoke an agent from VS Code, execute it safely, create a traceable artifact, and inspect the execution in the portal. MVP 2 adds enterprise governance and orchestration. MVP 3 adds BI.

## 2. Technical baseline

| Area | Standard |
|---|---|
| Frontend | React, TypeScript, Vite |
| Frontend package manager | pnpm |
| UI | shadcn/ui |
| Frontend unit tests | Vitest |
| Browser/E2E tests | Playwright |
| Backend | Python, FastAPI |
| Python environment/dependencies | uv |
| Database | PostgreSQL |
| Migrations | Alembic |
| Validation | Pydantic v2 / Zod |
| AI engine candidate | GitHub Copilot SDK |
| Agent protocol | MCP |
| Sandbox | Docker for local development/demo |
| Identity | Local OIDC-compatible adapter; Entra ID target |
| Observability | OpenTelemetry, Jaeger |
| Local infrastructure | Docker Compose |
| Backend tests | pytest |

Use `uv` for Python environment, dependency installation/synchronization, and backend command execution. Do not introduce `pip` as the project workflow.

## 3. Repository conventions

Repository: `agent-platform`.

Suggested top-level structure:

```text
agent-platform/
├── frontend/
├── backend/
├── database/
├── environments/
│   └── clients/insurance-demo/
├── docs/
├── infrastructure/
├── scripts/
├── tests/
├── docker-compose.yml
├── pyproject.toml
├── uv.lock
├── pnpm-workspace.yaml
└── README.md
```

Use concise feature branches:
- MVP 0: `feature/00-client-environment-foundation`, then numbered branches.
- MVP 1: continue with concise numbered branches such as `feature/07-platform-foundation`.
- Each implementation step must include tests, verification commands, documentation updates, and a Git commit message.

## 4. MVP 0 — Client SI Simulation

| Step | Branch | Deliverable |
|---|---|---|
| MVP0-01 | `feature/00-client-environment-foundation` | Client environment structure, configuration, Compose baseline |
| MVP0-02 | `feature/01-insurance-identity` | Users, roles, memberships, local identity adapter |
| MVP0-03 | `feature/02-insurance-app-system` | Application repository and documentation |
| MVP0-04 | `feature/03-insurance-bi-system` | PostgreSQL schema, synthetic data, BI repository |
| MVP0-05 | `feature/04-client-integrations` | Local integration endpoints and configuration |
| MVP0-06 | `feature/05-client-security` | Simulated policies, local-only credentials, network boundaries |
| MVP0-07 | `feature/06-demo-environment-validation` | Reproducible startup, reset, isolation and demo validation |

MVP 0 must use synthetic data and non-production credentials only. It must not provision real Entra ID, GitHub App, or customer secrets.

### MVP 0 exit gate

- A clean checkout can start the environment using documented commands.
- Tenant `insurance-demo`, App and BI teams, users, roles, and memberships are present.
- Application and BI repositories are available locally.
- PostgreSQL schema and synthetic insurance data are seeded reproducibly.
- Business glossary and engineering standards are present.
- App/BI access boundaries have passing positive and negative tests.
- Reset returns the environment to a known state.

## 5. MVP 1 — Agent Execution Foundation

| Step | Branch | Deliverable |
|---|---|---|
| MVP1-01 | `feature/07-platform-foundation` | Backend/frontend foundation, configuration, database roles and RLS baseline |
| MVP1-02 | `feature/08-identity-context` | Authentication adapter, principal and tenant/team context |
| MVP1-03 | `feature/09-authorization-core` | Authorization contracts and resource scoping |
| MVP1-04 | `feature/10-agent-definition` | Declarative agent manifest and validation |
| MVP1-05 | `feature/11-agent-registry` | Resolve allowed agent versions |
| MVP1-06 | `feature/12-execution-domain` | Execution aggregate and state transitions |
| MVP1-07 | `feature/13-execution-api` | Submit, status, and cancel APIs |
| MVP1-08 | `feature/14-mcp-gateway` | `list_agents` and `invoke_agent` |
| MVP1-09 | `feature/15-queue-worker` | Durable dispatch, idempotency, worker lifecycle |
| MVP1-10 | `feature/16-execution-runtime` | Runtime lifecycle and engine abstraction |
| MVP1-11 | `feature/17-docker-sandbox` | Per-execution sandbox and cleanup |
| MVP1-12 | `feature/18-github-integration` | Separate read connector and ArtifactPublisher contracts |
| MVP1-13 | `feature/19-copilot-engine` | Copilot SDK adapter proof and integration |
| MVP1-14 | `feature/20-artifact-management` | Artifact collection, validation, metadata and storage |
| MVP1-15 | `feature/21-execution-tracing` | Durable events, trace propagation, SSE |
| MVP1-16 | `feature/22-basic-approval` | Basic approval gate for sensitive operations |
| MVP1-17 | `feature/23-security-validation` | Tenant pool hygiene, PII, sandbox, Git and authorization tests |
| MVP1-18 | `feature/24-portal-demo` | Minimal portal for executions, traces, and artifacts |

### MVP 1 required security and database baseline

MVP1-01 must establish separate PostgreSQL roles:
- `platform_migrator`
- `platform_runtime`
- `platform_audit_writer`
- `platform_audit_reader`
- `platform_admin`

Runtime must not own tenant tables or have `BYPASSRLS`. Apply `FORCE ROW LEVEL SECURITY` where appropriate. Keep migration/admin roles out of normal API and worker configuration.

MVP1-17 must test cross-tenant and cross-team access, including alternating tenant requests through reused database connections to detect pool-context leakage.

### MVP 1 Git publication controls

MVP1-12 must define `IntegrationConnector` separately from `ArtifactPublisher`. Publisher writes only to `agent/<run_id>` or another explicitly scoped execution branch; no force push; no direct push to protected/default branches. Changes to `.github/workflows/**`, CI configuration, and security policy files require elevated explicit approval.

### MVP 1 exit gate

- Developer can invoke the approved Software Evolution Agent from VS Code through MCP.
- Platform creates a durable execution and returns an execution ID.
- Execution runs in a per-execution sandbox with bounded resources and restricted egress.
- Tool calls are authorized and traced.
- Generated artifacts are collected and linked to the execution.
- Publication is separately authorized and uses a scoped branch.
- Portal displays execution status, events, and artifacts.
- Authentication, authorization, tenant isolation, cancellation, timeout, and cleanup tests pass.
- Copilot SDK authentication, licensing, and organization-policy assumptions are validated.

## 6. MVP 2 — Enterprise Governance and Multi-Agent Orchestration

Planned capabilities:
- Team and membership administration.
- Agent lifecycle, immutable versions, publishing and deprecation.
- Integration Registry and secret references.
- Policy Engine and versioned policy decisions.
- Evaluation suites and quality gates.
- Approval workflows with exact action digest, expiry, and Separation of Duties.
- Enhanced audit integrity and FinOps budgets.
- Code Review Agent.
- Controlled sequential/parallel/hierarchical agent orchestration.
- Parent-child execution lineage and independent authorization for each child agent.

### MVP 2 exit gate

Publication is policy-controlled; approvals are digest-bound and SoD-enforced for high-risk operations; agent-to-agent calls are explicitly allowlisted and independently authorized; budget controls operate at defined checkpoints; audit evidence is integrity-verifiable.

## 7. MVP 3 — Multi-Domain Agent Platform

Planned capabilities:
- BI Analyst and Data Quality agents.
- PostgreSQL read-only connector.
- Approved views and dataset allowlists.
- Query validation and statement timeouts.
- Row and byte limits.
- PII masking and data classification enforcement.
- SQL, metric, and data-quality artifacts with provenance.
- BI evaluation suites and role-based BI workspace.

### MVP 3 exit gate

BI agents can access only approved datasets/views, execute within query limits, protect restricted data, and produce traceable results. Unauthorized SQL/data access tests return a denial.

## 8. Definition of Done for each step

A step is complete only when:
- implementation matches the documented scope;
- unit and relevant integration tests pass;
- security and negative tests are included where applicable;
- formatting, linting, type checks, and static checks pass;
- migrations and configuration are reproducible;
- documentation and run commands are updated;
- no secrets or generated local state are committed;
- the demo or acceptance scenario is verified;
- a suitable Git commit message is provided.

## 9. Release and versioning

Document versions are independent from software release tags. Proposed MVP tags:
- `v0.1.0-mvp0`
- `v0.2.0-mvp1`
- `v0.3.0-mvp2`
- `v1.0.0-mvp3`

Do not create a release tag until the relevant MVP exit gate passes. Feature branches should be merged through review and CI.

## 10. Known technical validations

Before committing to pilot deployment, validate:
- Copilot SDK authentication, licensing, organization policy, billing, and hosting model.
- Production-grade sandbox capability and isolation guarantees.
- Queue semantics, retry, DLQ, and recovery behavior.
- Artifact storage durability and access controls.
- SSE behavior through the intended ingress/proxy.
- Audit storage immutability and integrity verification.
- PostgreSQL RLS behavior with actual runtime roles and connection pooling.
- Data residency, retention, and customer compliance requirements.
