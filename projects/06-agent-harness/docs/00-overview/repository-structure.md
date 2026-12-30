# Repository Structure — Agent Platform

**Project:** `agent-platform`  
**Document:** `docs/00-overview/repository-structure.md`  
**Version:** 1.0  
**Status:** Proposed — V0 baseline  
**Architecture:** Modular Monolith + Clean Architecture

---

## 1. Purpose

This document defines the repository structure for `agent-platform`.

The structure must support:

- A secure, governed agent lifecycle.
- IDE-driven agent usage through VS Code and GitHub Copilot.
- MCP-based access to platform capabilities.
- Deterministic policy evaluation.
- Human approval for sensitive operations.
- Isolated execution of untrusted code.
- GitHub-based patch publication.
- Tamper-evident audit trails with signed checkpoints.
- Incremental evolution without premature infrastructure complexity.

The repository is designed around a **V0 vertical slice**:

`Submit Patch → Policy Check → Sandbox Test → Second-User Approval → GitHub PR → Audit Verification`

The structure must remain small enough to implement and demonstrate this workflow before introducing additional platform capabilities.

## 2. Architectural Principles

### 2.1 Modular Monolith

The Control Plane is a single deployable application containing the platform's core business capabilities.

Its internal modules are separated by business responsibility:

- Registry
- Policy
- Execution
- Audit

Modules communicate through explicit application contracts and interfaces.

A module must not directly depend on another module's infrastructure implementation.

### 2.2 Clean Architecture

Each business module follows three primary layers:

| Layer | Responsibility |
|---|---|
| `domain/` | Business entities, value objects, rules and domain exceptions |
| `application/` | Use cases, application services and ports |
| `infrastructure/` | Database implementations and external integrations |

The gateway is responsible for exposing application capabilities through HTTP and MCP.

### 2.3 Security Boundaries

The following components run as separate processes:

- Control Plane
- Sandbox Runner
- Audit Signer

The sandbox itself runs in an isolated container.

The Runner is the only component allowed to access the Docker socket. The Signer owns its private signing key.

### 2.4 Incremental Implementation

Only components required by the V0 vertical slice are implemented in V0.

Future integrations must not be introduced as empty placeholder modules or premature abstractions.

---

## 3. Repository Structure

```text
agent-platform/
│
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── release.yml
│
├── .vscode/
│   └── mcp.json
│
├── docs/
│   ├── 00-overview/
│   │   ├── product.md
│   │   ├── architecture.md
│   │   └── repository-structure.md
│   │
│   ├── 01-domain/
│   │   └── domain-and-data-model.md
│   │
│   ├── contracts/
│   │   └── mcp-and-patch-api.md
│   │
│   ├── runbooks/
│   │   ├── v0-local-setup.md
│   │   └── deployment-profiles.md
│   │
│   ├── testing/
│   │   └── v0-policy-replay-evals.md
│   │
│   └── adr/
│       ├── ADR-001-non-authoritative-frameworks.md
│       ├── ADR-002-action-bound-single-use-approval.md
│       ├── ADR-003-audit-chain-and-signed-checkpoints.md
│       ├── ADR-004-modular-monolith-and-clean-architecture.md
│       └── ADR-005-sandbox-and-github-security.md
│
├── config/
│   ├── platform.example.yaml
│   │
│   ├── profiles/
│   │   └── v0-local.yaml
│   │
│   ├── guardrails/
│   │   └── runtime-rules.yaml
│   │
│   └── policies/
│       ├── tenant_isolation.rego
│       ├── sod_hitl.rego
│       └── anti_toctou.rego
│
├── agents/
│   └── agent-dev.yaml
│
├── apps/
│   │
│   ├── control-plane/
│   │   ├── pyproject.toml
│   │   └── src/
│   │       └── agent_platform/
│   │           ├── __init__.py
│   │           ├── main.py
│   │           ├── factory.py
│   │           │
│   │           ├── gateway/
│   │           │   ├── http/
│   │           │   ├── mcp/
│   │           │   └── authentication/
│   │           │
│   │           ├── shared/
│   │           │   ├── domain/
│   │           │   ├── application/
│   │           │   └── infrastructure/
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
│   │           └── infrastructure/
│   │               ├── db/
│   │               ├── github/
│   │               ├── storage/
│   │               └── telemetry/
│   │
│   ├── runner/
│   │   ├── pyproject.toml
│   │   └── src/
│   │       └── agent_platform_runner/
│   │           ├── __init__.py
│   │           ├── main.py
│   │           ├── docker_runner.py
│   │           └── job_schema.py
│   │
│   ├── signer/
│   │   ├── pyproject.toml
│   │   └── src/
│   │       └── agent_platform_signer/
│   │           ├── __init__.py
│   │           ├── main.py
│   │           └── checkpoint.py
│   │
│   └── cli/
│       ├── pyproject.toml
│       └── src/
│           └── agent_platform_cli/
│               ├── __init__.py
│               └── main.py
│
├── infra/
│   ├── docker/
│   │   ├── Dockerfile.control-plane
│   │   ├── Dockerfile.runner
│   │   ├── Dockerfile.signer
│   │   └── Dockerfile.sandbox
│   │
│   ├── postgres/
│   │   └── schema.sql
│   │
│   ├── docker-compose.yml
│   │
│   └── scripts/
│       ├── demo_flow.sh
│       ├── reset_demo.sh
│       └── verify_audit_chain.py
│
├── evals/
│   └── v0-replay-cases.jsonl
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── security/
│   ├── architecture/
│   │   └── test_clean_architecture_ast.py
│   └── acceptance/
│       └── test_v0_acceptance.py
│
├── .gitignore
├── README.md
└── pyproject.toml
```

---

## 4. Directory Responsibilities

### 4.1 `apps/control-plane/`

The Control Plane is the main application and the owner of platform business workflows.

It exposes:

- HTTP APIs.
- MCP tools.
- Authentication and authorization boundaries.
- Agent registry operations.
- Policy evaluation.
- Execution lifecycle.
- Approval workflows.
- Audit event production.

The MCP Gateway is part of the Control Plane. It is not a separate deployable application in V0.

#### `gateway/`

Contains inbound adapters.

- `http/`: REST API endpoints and HTTP request/response schemas.
- `mcp/`: MCP server, tools and MCP-specific schemas.
- `authentication/`: token verification and authenticated request context.

Gateways must delegate to application use cases. They must not implement business rules.

#### `shared/`

Contains genuinely cross-cutting primitives.

Examples:

- Shared identifiers.
- Clock and ID-generation abstractions.
- Tenant context contracts.
- Common application errors.
- Transaction abstractions.

Do not use this directory as a generic dumping ground.

#### `registry/`

Owns agent definitions and revisions.

Responsibilities:

- Load and validate AgentSpec.
- Manage agent revisions.
- Calculate and preserve `spec_digest`.
- Enforce agent ownership and lifecycle rules.
- Support the kill switch.

Agent definitions are declarative. They cannot authorize themselves or override platform policies.

#### `policy/`

Owns deterministic policy evaluation.

Responsibilities:

- Tenant isolation rules.
- Role and permission checks.
- Repository allowlists.
- Tool authorization.
- Separation of duties.
- Approval requirements.
- Time-of-check/time-of-use protection.
- Resource and request limits.

The policy engine is authoritative. Agent configuration and model/framework output are not authorization sources.

#### `execution/`

Owns the execution lifecycle.

Responsibilities:

- Create execution requests.
- Validate submitted patches.
- Manage execution state transitions.
- Coordinate sandbox jobs.
- Manage approval requests.
- Coordinate GitHub publication.
- Support idempotent recovery.

Execution state transitions must be explicit and validated by the domain model.

#### `audit/`

Owns audit event contracts and audit application workflows.

Responsibilities:

- Produce audit events.
- Record refusals and security decisions.
- Coordinate transactional outbox records.
- Maintain audit sequence and hash-chain contracts.
- Expose checkpoint verification data.

The private signing key does not belong in this module or in the Control Plane.

#### `infrastructure/`

Contains technical implementations shared by the Control Plane.

- `db/`: PostgreSQL connection management, transaction handling and database utilities.
- `github/`: GitHub App integration and repository operations.
- `storage/`: local V0 artifact and audit storage implementations.
- `telemetry/`: logging, metrics and tracing integrations.

Context-specific infrastructure implementations should remain in their respective context when they are not genuinely shared.

### 4.2 `apps/runner/`

The Runner is a separate process responsible for executing sandbox jobs.

Responsibilities:

- Receive a fixed, validated job schema.
- Prepare a controlled execution environment.
- Launch the sandbox container.
- Enforce runtime limits.
- Collect bounded output.
- Return execution results.

Security requirements:

- Only the Runner receives Docker socket access.
- The caller cannot select arbitrary images, mounts, commands or Docker flags.
- The sandbox has no network access.
- The sandbox runs as a non-root user.
- The sandbox filesystem is read-only, except for bounded temporary storage.
- CPU, memory, PID and execution-time limits are mandatory.
- No secrets, database credentials or GitHub credentials are mounted into the sandbox.

The Runner must not become a general-purpose remote shell.

### 4.3 `apps/signer/`

The Signer is a separate process responsible for signing audit checkpoints.

Responsibilities:

- Read eligible audit chain state.
- Verify checkpoint continuity.
- Produce signed checkpoints.
- Persist checkpoint metadata.
- Support offline verification.

Security requirements:

- The private signing key is accessible only to the Signer.
- The Control Plane cannot directly access or use the signing key.
- Checkpoint signing must verify extension of the previous signed checkpoint.
- Every completed execution must produce a checkpoint.

V0 uses a local signing implementation. External KMS/HSM integration is a future extension.

### 4.4 `apps/cli/`

Provides operational and demonstration commands.

Initial responsibilities:

- Submit a patch.
- Inspect execution status.
- Request or complete an approval.
- Inspect execution evidence.
- Verify audit data.

The CLI must use supported Control Plane interfaces. It must not bypass authorization or write directly to internal domain tables.

### 4.5 `agents/`

Contains declarative agent definitions.

V0 includes:

```text
agents/
└── agent-dev.yaml
```

The definition describes the agent's identity, capabilities, tools and requested permissions.

The platform validates these declarations against its own rules. An AgentSpec cannot grant itself permissions or disable mandatory guardrails.

`agent-bi.yaml` is intentionally excluded from V0.

### 4.6 `config/`

Contains example configuration, deployment profiles and policy definitions.

- `platform.example.yaml`: documented configuration template.
- `profiles/v0-local.yaml`: V0 local deployment profile.
- `guardrails/runtime-rules.yaml`: mandatory runtime constraints.
- `policies/`: deterministic policy rules.

Configuration profiles may select supported implementations. They must never disable mandatory security invariants.

Secrets must not be committed to the repository.

### 4.7 `infra/`

Contains local infrastructure and operational scripts.

#### `docker/`

Contains Dockerfiles for:

- Control Plane.
- Runner.
- Signer.
- Sandbox image.

The sandbox image is a prebuilt image used by the Runner. It is not a persistent service.

#### `postgres/`

Contains database schema and security-related SQL definitions.

PostgreSQL is the V0 persistence layer.

Tenant isolation must be enforced through Row-Level Security.

#### `docker-compose.yml`

The V0 local environment includes:

- PostgreSQL.
- Control Plane.
- Runner.
- Signer.

The sandbox is launched by the Runner on demand.

The approval CLI is invoked as an operational command rather than running as a permanent service.

No Redis, message broker or frontend portal is required for V0.

#### `scripts/`

Contains local demonstration and verification scripts.

- `demo_flow.sh`: executes the complete V0 demonstration.
- `reset_demo.sh`: resets local demonstration data.
- `verify_audit_chain.py`: verifies audit chain integrity and signed checkpoints.

### 4.8 `tests/`

Tests are organized by verification purpose.

| Directory | Purpose |
|---|---|
| `unit/` | Domain rules and isolated application logic |
| `integration/` | PostgreSQL and external adapter integration |
| `security/` | Authorization, isolation and adversarial scenarios |
| `architecture/` | Dependency direction and architectural boundaries |
| `acceptance/` | Complete V0 business workflow |

Security tests must include cross-tenant access attempts, requester self-approval, approval replay, expired approval, changed patch/tree, policy changes and unauthorized GitHub publication.

### 4.9 `evals/`

Contains deterministic replay scenarios for policy and security validation.

`v0-replay-cases.jsonl` provides reproducible inputs and expected decisions.

These evaluations complement automated tests; they do not replace them.

---

## 5. Dependency Rules

The repository must enforce the following dependency direction:

```text
Gateway
   |
   v
Application
   |
   v
Domain

Infrastructure ---> Application / Domain contracts
```

Rules:

1. Domain code must not import FastAPI, SQLAlchemy, Docker SDK, GitHub SDK or MCP SDK.
2. Application code must depend on domain objects and declared ports.
3. Infrastructure implements application ports.
4. Gateway adapters invoke application use cases.
5. A business context must not import another context's infrastructure.
6. Cross-context communication must use explicit application contracts.
7. The Runner and Signer must not import Control Plane internals.
8. Sandbox code must not have access to platform credentials or infrastructure.
9. Circular dependencies between business contexts are prohibited.

The architecture test suite must enforce these rules.

---

## 6. V0 Technology and Infrastructure Scope

| Capability | V0 implementation |
|---|---|
| Backend API | FastAPI |
| MCP | MCP server integrated into Control Plane |
| Language | Python |
| Dependency management | uv |
| Persistence | PostgreSQL |
| Tenant isolation | PostgreSQL RLS |
| Authentication | Mock OIDC |
| Agent definition | Declarative YAML |
| Policy evaluation | Deterministic policy engine |
| Git integration | GitHub App |
| Sandbox | Docker |
| Audit | Hash chain + signed checkpoints |
| Artifact storage | Local storage |
| CLI | Python CLI |
| Frontend portal | Excluded |
| Redis | Excluded |
| Message broker | Excluded |
| Server-side LLM calls | Excluded |

V0 must remain runnable locally using the documented Linux setup and Docker Compose workflow.

---

## 7. GitHub Security Requirements

The platform's own repository CI is separate from CI workflows executed in customer repositories.

Customer repository integration must enforce:

- GitHub App authentication with short-lived installation tokens.
- Minimum required GitHub permissions.
- Repository allowlisting.
- Protected base branches.
- Repository rulesets restricting the App to `agent/**`.
- No force pushes.
- Human review before merging.
- Required status checks on the up-to-date merge result.
- No access to GitHub Actions workflows.
- No sensitive secrets exposed to agent branches.
- Read-only `GITHUB_TOKEN` for untrusted branch CI.
- No cloud OIDC trust for `agent/**`.
- No persistent self-hosted runners for untrusted agent code.

The platform must block modifications to:

- `.github/**`
- `CODEOWNERS`
- Git submodules.
- New or modified symlinks.
- Paths escaping the controlled repository workspace.

Changes to tests, build scripts, dependency manifests and lockfiles must be flagged for approval.

Policy evaluation must use the resulting repository tree, not only the submitted patch text.

---

## 8. Audit and Storage Terminology

Use the following names consistently:

| Concept | Name |
|---|---|
| Audit abstraction | `AuditSink` |
| Local audit implementation | `LocalAuditStore` |
| Signing process | `AuditSigner` |
| Signed evidence | `SignedCheckpoint` |
| Offline verification | `AuditVerifier` |

V0 provides a tamper-evident audit chain with signed checkpoints.

It is not a WORM storage implementation and does not claim protection against a malicious host administrator capable of controlling all local processes and storage.

External KMS/HSM and independently controlled immutable audit storage are future capabilities.

---

## 9. Python Workspace and Dependency Management

Use `uv` as the standard Python environment and dependency manager.

The root `pyproject.toml` coordinates the monorepo workspace.

Each deployable application has its own `pyproject.toml`:

- `apps/control-plane/pyproject.toml`
- `apps/runner/pyproject.toml`
- `apps/signer/pyproject.toml`
- `apps/cli/pyproject.toml`

Workspace membership and shared dependency versions must be defined explicitly.

Avoid duplicating project metadata or creating conflicting dependency declarations.

The lockfile must be committed to ensure reproducible environments.

---

## 10. Documentation and Architecture Decision Records

The `docs/` directory is the source of truth for product and architecture decisions.

The ADRs record the rationale behind important architectural choices:

| ADR | Decision |
|---|---|
| ADR-001 | AI frameworks are non-authoritative |
| ADR-002 | Approvals are action-bound and single-use |
| ADR-003 | Audit hash chain and signed checkpoints |
| ADR-004 | Modular Monolith and Clean Architecture |
| ADR-005 | Sandbox isolation and GitHub security |

Implementation changes that affect these decisions must update the relevant ADR and architecture documentation.

---

## 11. Explicitly Deferred Capabilities

The following are not part of the V0 repository implementation:

- Web portal and frontend application.
- BI agent and BI-specific execution.
- Generalized multi-agent orchestration.
- Server-side LangGraph execution.
- Microsoft Agent Framework integration.
- Entra ID production authentication.
- Kubernetes, Azure Container Apps and ECS deployment.
- Redis and distributed message broker.
- Cloud object storage.
- External KMS/HSM.
- External WORM audit storage.

These capabilities can be introduced in later increments through explicit architecture decisions.

They must not be represented by empty placeholder modules in V0.

---

## 12. Recommended Implementation Sequence

The repository structure supports the following implementation order:

| Step | Scope | Main outcome |
|---|---|---|
| MVP1-01 | Repository Foundation | Monorepo, uv workspace, configuration and CI |
| MVP1-02 | Domain Foundation | Core domain models and Clean Architecture boundaries |
| MVP1-03 | Persistence | PostgreSQL schema, transactions and RLS |
| MVP1-04 | Authentication | Mock OIDC and authenticated identity context |
| MVP1-05 | Agent Registry | AgentSpec validation, revisions and digest |
| MVP1-06 | Policy Engine | Deterministic authorization and guardrails |
| MVP1-07 | Gateway | HTTP API and MCP tools |
| MVP1-08 | Patch Processing | Patch validation, Git worktree and tree digest |
| MVP1-09 | Sandbox Runner | Isolated execution and bounded results |
| MVP1-10 | Approval Workflow | Second-user approval and single-use enforcement |
| MVP1-11 | GitHub Publication | Branch creation and pull request |
| MVP1-12 | Audit Signer | Hash chain, signed checkpoints and verifier |
| MVP1-13 | Security Validation | Adversarial and replay tests |
| MVP1-14 | V0 Demonstration | Complete end-to-end vertical slice |

Each increment must include implementation, tests, documentation updates and a Git commit.

---

## 13. Definition of Done for the Repository Foundation

The repository foundation is complete when:

- The repository uses the name `agent-platform`.
- The root workspace is correctly configured for `uv`.
- Each application has valid project metadata.
- The dependency boundaries are documented.
- The initial configuration profile is validated.
- The CI pipeline runs successfully.
- Docker Compose starts the required V0 infrastructure.
- No secrets are committed.
- The documentation matches the actual repository.
- A clean Linux environment can reproduce the documented setup.

---

## 14. Final Architecture Rule

The repository structure must preserve one central principle:

**Agents may propose actions, but the platform controls authorization, execution boundaries, approvals and audit evidence.**

The Control Plane is the authority for business decisions. The Runner is an isolated execution mechanism. The Signer protects audit checkpoint integrity.

This separation is the foundation of the V0 implementation and must remain intact as the platform evolves.
