

# Agent Platform

## Product Definition

| Property | Value |
|---|---|
| Product | Agent Platform |
| Repository | `agent-platform` |
| Document | `docs/product.md` |
| Version | 1.1 |
| Status | Product Definition |
| Architecture | Modular Monolith + Clean Architecture |
| Initial delivery | V0 — Secure Agent Execution Vertical Slice |
| Primary integration | VS Code, GitHub Copilot, MCP |

---

# 1. Product Vision

## 1.1 Vision

Agent Platform is an enterprise platform that enables organizations to define, publish, discover, execute, govern, and monitor reusable AI agents.

It provides a centralized control plane for managing the lifecycle of enterprise agents while allowing developers and business teams to consume those agents through their existing tools and workflows.

The platform complements existing AI development environments such as GitHub Copilot rather than replacing them.

The central idea:

- Teams define agents as code.
- The platform validates and governs agents.
- Developers discover and use authorized agents through VS Code and MCP.
- The platform enforces authorization and execution security.
- Sensitive operations require explicit approval.
- Platform-mediated executions produce traceable evidence.
- Agent owners can evaluate, version, and publish their agents.

## 1.2 Product Mission

Make enterprise AI agents reusable, secure, observable, and governable.

The platform addresses duplicated agent implementations, uncontrolled tool access, inconsistent security practices, and insufficient visibility into agent activity.

## 1.3 Product Positioning

**Agent Platform — Governed Agent Lifecycle & Execution**

Four product pillars:

1. **Agent Management:** Define, register, version, publish, discover, and maintain agents.
2. **Governance & Security:** Control identity, permissions, policies, approvals, and guardrails.
3. **Execution:** Provide secure IDE-driven and server-executed agent capabilities.
4. **Quality & Observability:** Evaluate agent quality and trace platform-mediated executions.

---

# 2. Problem Statement

Organizations are increasingly adopting AI agents, but agent development and usage are often decentralized.

Different teams create similar agents independently, use different frameworks, implement inconsistent security controls, and lack a common mechanism to monitor execution.

| Problem | Consequence |
|---|---|
| Agent duplication | Repeated development and maintenance |
| No central registry | Difficult agent discovery |
| Inconsistent permissions | Uncontrolled access to enterprise resources |
| No lifecycle governance | Agents may be used without validation |
| Limited observability | Difficult to understand platform-mediated actions |
| Weak execution controls | Unauthorized actions and data exposure |
| No standard evaluations | Difficult to assess agent quality |
| Fragmented standards | Inconsistent implementation practices |
| Limited ownership | Unclear responsibility for agents |

Agent Platform addresses these problems through a shared control plane within each client deployment.

---

# 3. Product Objectives

## 3.1 Primary Objectives

- Provide a centralized catalog of enterprise agents.
- Enable declarative agent definition using code.
- Support agent ownership and team-based access.
- Provide agent versioning and lifecycle management.
- Allow developers to discover and invoke authorized agents through MCP.
- Complement GitHub Copilot and VS Code.
- Provide secure execution environments for server-side agents.
- Enforce authorization and execution policies outside the LLM.
- Support human approval for sensitive operations.
- Provide traceability for platform-mediated executions.
- Evaluate agent quality and security before publication.
- Support progressive deployment from local infrastructure to enterprise cloud environments.

## 3.2 Business Value

- Reduce duplicated agent development.
- Increase reuse of enterprise AI capabilities.
- Accelerate developer productivity.
- Improve consistency of agent implementations.
- Reduce security and governance risks.
- Improve visibility into agent usage and execution.
- Establish measurable quality standards.
- Enable controlled adoption of agentic AI across teams.

---

# 4. Organizational and Isolation Model

The platform uses three distinct organizational concepts.

## 4.1 Client

A client represents an independent customer organization.

**Deployment rule: one deployment per client.**

Each client deployment has its own:
- Control plane.
- Database.
- Identity integration.
- Execution infrastructure.
- Audit evidence.
- Configuration and secrets.

Independent clients must not share a global control plane, database, audit store, or execution environment.

## 4.2 Tenant

A tenant represents a logical isolation boundary within a client deployment.

Tenant context must be enforced through:
- Identity claims.
- Authorization policies.
- Database-level isolation, including PostgreSQL Row-Level Security where appropriate.
- Scoped connectors.
- Tenant-scoped audit data.

A tenant must not be able to access another tenant's resources.

## 4.3 Team

A team represents an organizational ownership and collaboration boundary within a tenant.

Teams define:
- Agent ownership.
- Agent maintainers.
- Team membership.
- Team-level permissions.
- Standards and configuration bindings.
- Usage and resource quotas.

Ownership and invocation permission are distinct. Owning an agent does not automatically grant every team member permission to invoke every capability.

---

# 5. Target Users and Personas

## 5.1 Developer

Consumes enterprise agents through VS Code, GitHub Copilot, or other supported clients.

Responsibilities:
- Discover available agents.
- Inspect descriptions and capabilities.
- Invoke authorized agents.
- Review results.
- Inspect execution status and traces.

## 5.2 Agent Owner

Creates and maintains agents.

Responsibilities:
- Define agents using the Agent SDK.
- Declare capabilities, tools, permissions, and hooks.
- Configure execution requirements.
- Test and evaluate agents.
- Publish versions.
- Maintain and deprecate agents.

## 5.3 Team Lead

Manages agent adoption within a team.

Responsibilities:
- Manage team-level access.
- Monitor usage.
- Review team-owned agents.
- Ensure alignment with team standards.

## 5.4 Approver

Authorizes sensitive operations.

Responsibilities:
- Review proposed actions.
- Inspect execution context and artifacts.
- Approve or reject operations.
- Maintain separation of duties.

The requester and approver must be distinct identities for operations requiring separation of duties.

## 5.5 Platform Administrator

Operates the platform.

Responsibilities:
- Manage environments and configuration.
- Configure integrations.
- Manage execution infrastructure.
- Monitor platform health.
- Manage operational policies.

## 5.6 Security Officer / Auditor

Reviews security governance and compliance.

Responsibilities:
- Inspect audit evidence.
- Review security policies.
- Investigate incidents.
- Verify authorization and approval decisions.
- Review agent security evaluations.

## 5.7 FinOps Analyst

Monitors platform consumption.

Responsibilities:
- Monitor execution costs.
- Review budgets and quotas.
- Analyze resource consumption.
- Identify abnormal usage.

---

# 6. Product Principles

## 6.1 The Platform Is the Authority

AI models and agent frameworks are not authorization authorities.

GitHub Copilot, LangGraph, Microsoft Agent Framework, and other frameworks may reason, plan, and execute application logic.

However, authorization, isolation, approvals, and audit evidence must be controlled by the platform and its trusted infrastructure.

## 6.2 Agent as Code

Agents must be declaratively defined and version-controlled.

An agent definition describes:
- Identity and metadata.
- Owner and team.
- Capabilities.
- Tools.
- Permissions.
- Execution mode.
- Hooks.
- Applicable standards.
- Resource constraints.
- Evaluation requirements.

## 6.3 Security by Design

Security controls must be implemented independently of agent instructions.

The platform must enforce:
- Authentication and authorization.
- Tenant and team isolation.
- Tool permissions.
- Input and output validation.
- Secret and sensitive-data protection.
- Network and egress restrictions.
- Execution limits.
- Human approval where required.

## 6.4 Reusable Agents

Agents should be reusable across teams without duplicating their implementation.

Reuse does not imply unrestricted access. Each invocation must be authorized according to the caller, agent, environment, and requested operation.

## 6.5 Observable Execution

Every execution mediated by the platform must produce traceable events.

The platform should record:
- Who initiated the execution.
- Which agent and version were used.
- Which policies were evaluated.
- Which platform-mediated tools were invoked.
- Which approvals were requested.
- Which actions were authorized or rejected.
- What result was produced.
- Whether execution succeeded or failed.

## 6.6 Progressive Delivery

The platform must be delivered through small, demonstrable vertical slices.

The initial release must prove one complete secure execution workflow before expanding into a broad agent lifecycle platform.

---

# 7. Functional Capabilities

## 7.1 Identity and Access Management

The platform delegates authentication to an external Identity Provider.

### V0 / MVP1 default

- Mock OIDC for local development and demonstration.
- OIDC-compatible identity contract.
- Separate requester and approver identities.
- Identity claims mapped to platform authorization context.
- Tenant and team context derived from trusted identity and platform configuration.

The core control plane must not own password authentication.

Argon2id and local server-side password sessions are not part of the default authentication architecture. They may be considered only for a specific air-gapped client deployment profile, without changing the core identity contract.

### Future integrations

- Microsoft Entra ID.
- Enterprise OIDC identity providers.

### Authorization

Authentication and authorization are separate concerns.

The platform provides:
- Role-Based Access Control.
- Team membership.
- Tenant context.
- Resource-level authorization.
- Separation of duties.
- Policy-based authorization.

A valid identity does not imply permission to invoke an agent or execute a tool.

## 7.2 Team Registry

The Team Registry manages organizational ownership and team-level access.

Capabilities:
- Create and manage teams.
- Associate users with teams.
- Assign team roles.
- Define team ownership.
- Associate agents with owning teams.
- Manage team-level standards and quotas.

Team ownership and agent invocation permissions remain separate concepts.

## 7.3 Agent Registry and Lifecycle

The Agent Registry is the central catalog of enterprise agents.

An agent definition contains:
- Unique identifier.
- Name and description.
- Owner and owning team.
- Version.
- Capabilities.
- Declared tools.
- Permissions.
- Execution mode.
- Hooks.
- Standards.
- Publication status.
- Evaluation information.

### Planned lifecycle

`DRAFT → VALIDATION → EVALUATION → APPROVAL → PUBLISHED → DEPRECATED → ARCHIVED`

Publication does not automatically authorize every user to invoke an agent.

Access is evaluated independently at invocation time.

Capabilities:
- Register agents.
- Validate definitions.
- Manage versions.
- Publish approved versions.
- Discover available agents.
- Retrieve agent metadata.
- Deprecate agents.
- Archive agents.
- Inspect agent history.

The complete lifecycle is a product capability, not a prerequisite for the initial V0 vertical slice.

## 7.4 Agent SDK

The Agent SDK provides standard contracts for implementing agents.

Planned contracts:
- `AgentManifest`
- `AgentContext`
- `AgentRequest`
- `AgentResult`
- `AgentFinding`
- `AgentHook`

Initial hooks:
- `before_execution`
- `after_execution`
- `on_error`
- `on_timeout`

Future hooks may include:
- `before_tool_call`
- `after_tool_call`

Hooks provide extensibility. They must never replace mandatory platform security controls.

## 7.5 Policy Engine

The Policy Engine evaluates whether an actor is authorized to perform an operation.

Policy decisions may depend on:
- User identity.
- Tenant and team.
- User role.
- Agent identity and version.
- Requested capability.
- Tool and arguments.
- Resource.
- Environment.
- Execution context.

The engine must return explicit decisions, including:
- Allow.
- Deny.
- Require approval.

Authorization must be enforced server-side.

## 7.6 Standards Resolver

The Standards Resolver provides consistent standards across the organization.

Standards may be defined at:
- Global level.
- Team level.
- Repository level.

Initial format:
- YAML files.
- Version-controlled standards.
- Git-based distribution.

The resolved standard version should be recorded as execution evidence.

This capability is planned beyond the initial V0 vertical slice.

## 7.7 Guardrails

Guardrails enforce security and data-protection controls independently of agent reasoning.

Capabilities:
- Input validation.
- Output validation.
- Secret detection.
- PII detection.
- Sensitive-data handling.
- Repository content inspection.
- Prompt-injection risk handling.
- Egress restrictions.
- Payload limits.
- Execution limits.
- Artifact inspection.

Repository files, issues, query results, and external content must be treated as untrusted input.

Untrusted content must never modify platform permissions or authorization decisions.

PII detection must be implemented behind an adapter. Presidio may be used as an optional implementation.

## 7.8 Approval Manager

The Approval Manager handles human approval for sensitive operations.

Capabilities:
- Create approval requests.
- Identify authorized approvers.
- Record approval or rejection.
- Enforce separation of duties.
- Expire approval requests.
- Prevent approval replay.
- Maintain approval evidence.

### Action-bound approval

Approvals must authorize one exact operation, not a general intention.

For Git publication, approval evidence must bind at least:

- Requester identity.
- Approver identity.
- Tool and operation.
- Canonical argument hash.
- Base commit SHA.
- Patch hash.
- Resulting tree SHA.
- Policy version.
- Expiration.
- Consumption timestamp.

The platform must verify the exact approved artifact before publication.

A changed patch, base commit, tool argument, or policy context must invalidate the approval when it changes the authorized operation.

The requester and approver must be different users.

Approval tokens must be single-use and protected against replay.

## 7.9 Execution Manager

The Execution Manager controls platform-managed execution.

Responsibilities:
- Receive execution requests.
- Validate execution context.
- Resolve agent version.
- Evaluate policies.
- Apply guardrails.
- Request approvals.
- Dispatch execution.
- Enforce limits.
- Capture execution events.
- Store results and artifacts.

The Execution Manager must remain independent of a specific orchestration framework.

## 7.10 MCP Gateway

The MCP Gateway exposes authorized platform capabilities to compatible clients.

Initial client:
- VS Code.
- GitHub Copilot.

Capabilities:
- Discover available agents.
- Retrieve agent descriptions.
- Invoke authorized agents.
- Expose approved tools.
- Validate invocation context.
- Enforce platform authorization.
- Record gateway-mediated operations.

The gateway is a controlled interface to platform capabilities, not a universal interceptor of all local IDE activity.

## 7.11 Agent Evaluations and Quality Gates

The evaluation system measures agent quality and security.

Two distinct categories are required.

**Functional evaluation**
- Precision.
- Recall.
- F1 score.
- Finding validity.
- Execution success rate.
- Execution duration.

**Security evaluation**
- Unauthorized tool access.
- Cross-tenant access.
- Prompt-injection attempts.
- PII exposure.
- Approval replay.
- Policy bypass.
- Tampered artifact detection.

Quality Gates define the conditions required before publication.

Initial evaluation should use deterministic test datasets and automated tests. LLM-as-a-Judge is not mandatory.

The full evaluation and publication-gate framework is outside the initial V0 vertical slice.

## 7.12 Audit Service

The Audit Service records platform-mediated activity and security decisions.

Audit events should include:
- Actor identity.
- Tenant and team context.
- Agent identity and version.
- Execution identifier.
- Tool invocation.
- Policy decision.
- Guardrail decision.
- Approval request and result.
- Execution outcome.
- Relevant artifact references.

### Tamper-evident audit

The initial design uses:
- Append-oriented audit events.
- Hash chaining.
- Signed checkpoints.
- External anchoring of the latest chain head.

**External head anchoring is required to detect full-chain rewrites.**

A hash chain stored only alongside its own data is insufficient to detect an attacker rewriting the entire chain and recomputing its hashes.

A local JSONL file alone must not be described as immutable or WORM-compliant storage.

## 7.13 Artifact Storage

The platform manages execution artifacts independently from audit evidence.

Examples:
- Proposed patches.
- Test results.
- Agent results.
- Diagnostic information.
- Evaluation reports.

Storage must be abstracted behind a port so that local filesystem storage can later be replaced by enterprise object storage.

## 7.14 Budget Manager

The Budget Manager provides resource and consumption controls.

Planned controls:
- Gateway invocation limits.
- Server-side LLM token budgets.
- Sandbox runtime limits.
- Execution timeouts.
- Resource quotas.

The platform must distinguish measurable platform consumption from external client-side consumption.

It must not claim to meter GitHub Copilot tokens used outside the platform.

## 7.15 Portal

The React portal provides the user interface for platform administration and observability.

Planned capabilities:
- Dashboard.
- Agent catalog.
- Agent details.
- Agent version history.
- Team management.
- Agent publication status.
- Execution history.
- Execution trace viewer.
- Approval management.
- Evaluation reports.
- Policy and standards management.
- Audit inspection.
- Environment administration.

The portal is part of the broader product roadmap. It is not a prerequisite for the first V0 secure Git workflow.

---

# 8. Agent Execution Models

The platform supports two execution models.

## 8.1 IDE-Driven Execution

The developer uses an AI coding assistant such as GitHub Copilot inside VS Code.

The AI assistant performs reasoning locally, while the platform exposes controlled capabilities through MCP.

Typical flow:
1. Developer opens a project in VS Code.
2. Developer discovers available capabilities.
3. Developer invokes an authorized operation.
4. Copilot uses exposed MCP tools.
5. The platform evaluates authorization for gateway-mediated operations.
6. Sensitive actions require approval.
7. The platform records gateway-mediated activity.
8. The developer reviews the result.

### Security boundary

The platform cannot claim to intercept every local IDE action, local terminal command, or operation performed outside its gateway.

Security must therefore also rely on:
- Repository permissions.
- Protected branches.
- Scoped GitHub App credentials.
- CI validation.
- Restricted publication paths.
- Approval before sensitive publication.

## 8.2 Server-Executed Agents

The platform executes the agent through its own execution infrastructure.

Typical flow:
1. Client submits an execution request.
2. Platform authenticates the requester.
3. Platform resolves the agent and version.
4. Policy Engine evaluates authorization.
5. Guardrails inspect the context.
6. Execution Manager dispatches the agent.
7. Runtime executes in an isolated environment.
8. Platform records execution events.
9. Results and artifacts are returned.

Mandatory controls:
- Policy enforcement.
- Guardrails.
- Execution isolation.
- Resource limits.
- Audit evidence.

## 8.3 Shared Foundation

Both models rely on shared services:
- Identity and Access Management.
- Team Registry.
- Agent Registry.
- Policy Engine.
- Guardrails.
- Standards Resolver.
- Approval Manager.
- Audit Service.

Copilot is one possible client, not a platform dependency.

---

# 9. Git and CI Security Requirements

These requirements are mandatory for any agent workflow that proposes and publishes Git changes.

## 9.1 Branch Restrictions

- Agents may publish only to branches matching `agent/<run_id>`.
- Agents must never push directly to protected branches.
- Force pushes are prohibited.
- Existing user branches must not be overwritten.
- The platform must use scoped credentials.
- Publication must be performed through the approved Git integration.

## 9.2 GitHub App Permissions

The GitHub App must use the minimum required permissions.

In particular:
- It must not receive the `workflows` permission.
- It must not be able to modify GitHub Actions workflow definitions.
- It must not have permissions that allow bypassing repository protections.

## 9.3 Workflow File Protection

Changes to the following paths must be rejected:

` .github/workflows/** `

This restriction applies to proposed patches and publication artifacts.

Workflow changes require a separate, explicitly governed administrative process outside the V0 agent publication flow.

## 9.4 CI Secret Isolation

CI workflows triggered by `agent/*` branches must not receive sensitive deployment secrets.

The platform must ensure:
- Agent branches run tests without production deployment secrets.
- Untrusted pull-request code cannot access privileged credentials.
- CI does not expose signing keys, production tokens, or deployment credentials.
- Deployment workflows remain protected by repository-level controls.

## 9.5 Approved Artifact Publication

GitHub publication must operate on the exact artifact that was approved.

The platform must:
1. Resolve the approved base commit.
2. Validate the proposed patch.
3. Construct the resulting Git tree.
4. Verify the tree against the approval evidence.
5. Run sandbox tests.
6. Obtain approval from a second user.
7. Verify that the approval is still valid and unused.
8. Create a commit referencing the approved tree and intended parent.
9. Push only to the authorized `agent/<run_id>` branch.
10. Open a pull request.

The platform must not substitute a modified tree or different base commit after approval.

Git publication creates commits referencing trees; the approved tree must be the tree referenced by the published commit.

---

# 10. Governed BI and Data Agents

Governed BI agents, including `agent-bi`, are **deferred from V0** and require a separate product and security specification.

Read-only database credentials alone are insufficient to secure agent-driven SQL exploration.

Any future BI execution profile must address:

- Restricted database views.
- Column-level grants.
- Database-level masking.
- Query execution limits.
- Query cost caps.
- Statement timeouts.
- Blocking side-effecting functions.
- Restricted database functions and extensions.
- Controlled data extracts.
- PII and sensitive-data protection.
- SQL result inspection and redaction.
- dbt execution boundaries and permissions.

The database itself must enforce relevant protections. Application-level checks must not be treated as a substitute for database authorization and resource controls.

---

# 11. V0 — First Secure Vertical Slice

## 11.1 Objective

V0 must prove one complete, secure, auditable Git-based agent workflow.

The objective is not to implement the complete Agent Platform product.

It is to demonstrate that an AI-assisted developer workflow can propose a change, pass platform policy checks, execute tests in an isolated environment, receive an independent human approval, publish an authorized branch, and produce verifiable audit evidence.

## 11.2 V0 Scope

The V0 workflow is:

`Submit Patch → Policy Check → Sandbox Test → Second-User Approval → Branch PR → Audit Chain Verification`

### Step 1 — Submit Patch

A developer uses VS Code and GitHub Copilot.

The developer submits a proposed patch through the platform-controlled integration.

The platform records:
- Requester identity.
- Repository.
- Base commit SHA.
- Patch hash.
- Requested operation.

### Step 2 — Policy Check

The platform evaluates:
- Requester identity.
- Repository authorization.
- Allowed Git operations.
- Target branch restrictions.
- File path restrictions.
- Applicable policies.

The platform rejects unauthorized operations and workflow file modifications.

### Step 3 — Sandbox Test

The proposed patch is tested in an isolated Docker sandbox.

V0 sandbox requirements:
- No network access.
- No production secrets.
- Read-only base filesystem where possible.
- Explicit writable workspace.
- CPU and memory limits.
- Execution timeout.
- Prebuilt dependencies.
- Structured test results.

### Step 4 — Second-User Approval

A second authenticated user reviews the exact proposed change.

The approval binds:
- Requester.
- Approver.
- Tool and arguments.
- Base commit SHA.
- Patch hash.
- Resulting tree SHA.
- Policy version.
- Expiration.

The platform rejects:
- Self-approval.
- Expired approval.
- Replayed approval.
- Modified patch.
- Changed base commit.
- Modified approved artifact.

### Step 5 — Branch Publication and Pull Request

The platform publishes the approved artifact.

Restrictions:
- Only `agent/<run_id>` branches.
- No force pushes.
- No direct pushes to protected branches.
- No GitHub App `workflows` permission.
- No `.github/workflows/**` modifications.
- No sensitive deployment secrets in CI for agent branches.

The platform opens a pull request for normal repository review and merge controls.

### Step 6 — Audit Verification

The platform records the workflow events in a hash-chained audit trail.

A signed checkpoint is externally anchored.

The demonstration verifies that tampering with audit evidence is detected, including attempts to rewrite the chain from its beginning.

## 11.3 V0 Components

Only the components needed for this vertical slice are mandatory:

| Component | V0 responsibility |
|---|---|
| Identity Adapter | Mock OIDC requester and approver identities |
| Policy Engine | Evaluate repository and operation permissions |
| Git Integration | Read repository state and publish approved branch |
| Patch Validator | Validate patch and reject forbidden paths |
| Sandbox Runner | Execute tests in isolation |
| Approval Manager | Enforce independent, action-bound approval |
| Audit Service | Record events and verify hash chain |
| Artifact Storage | Store patch and test artifacts |
| API | Expose the workflow to the client |

A full Team Registry, Standards Resolver, Agent SDK, generalized Agent Registry, Evaluation Portal, and full administrative portal are not prerequisites for V0.

Their future design must remain compatible with the V0 interfaces.

## 11.4 V0 Out of Scope

- Full multi-team agent catalog.
- General-purpose agent authoring portal.
- Governed BI agents.
- Full agent lifecycle management UI.
- Generalized multi-agent orchestration.
- Kubernetes execution.
- Distributed messaging infrastructure.
- Advanced multi-cloud support.
- Full FinOps dashboard.
- Full enterprise OIDC deployment.
- WORM storage claims without validated storage guarantees.

---

# 12. Product Roadmap Beyond V0

The broader roadmap remains the product vision, but it must not block the first secure vertical slice.

| Phase | Capability | Objective |
|---|---|---|
| 0 | Secure Git Vertical Slice | Prove the complete patch-to-PR workflow |
| 1 | Identity and Teams | Enterprise identity integration and team authorization |
| 2 | Agent Registry | Declarative agent definitions, versions, lifecycle |
| 3 | Agent SDK | Standard agent contracts and hooks |
| 4 | Governance | Policy management and Standards Resolver |
| 5 | Guardrails | Expanded input, output, PII, and egress controls |
| 6 | Execution Platform | Generalized Execution Manager and runtimes |
| 7 | MCP Integration | Agent discovery and invocation through VS Code |
| 8 | GitHub Integration | Generalized GitHub App and publication workflows |
| 9 | Audit Expansion | Signed checkpoints and external evidence integration |
| 10 | Evaluations | Functional and security evaluation framework |
| 11 | Portal | Agent catalog, execution traces, approvals, evaluations |
| 12 | Enterprise Deployment | Entra ID, advanced integrations, cloud deployment |
| 13 | Governed BI | Separate governed data-agent capability |

Phase 0 is the first delivery commitment. Later phases must be prioritized based on demonstrated requirements and dependencies.

---

# 13. Technology Direction

The initial technology choices are intentionally simple and replaceable.

| Area | Initial direction |
|---|---|
| Backend | Python 3.12 |
| API | FastAPI |
| Python dependency management | uv |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| Authentication | Mock OIDC / OIDC abstraction |
| Authorization | RBAC and Policy Engine |
| Agent protocol | MCP |
| MCP implementation | FastMCP |
| Git integration | GitHub App |
| Execution isolation | Docker sandbox |
| Frontend | React, TypeScript, Vite |
| UI styling | Tailwind CSS |
| UI components | shadcn/ui |
| Backend testing | pytest |
| Frontend testing | Vitest |
| End-to-end testing | Playwright |
| Code quality | Ruff |
| Security analysis | Semgrep and Gitleaks |
| PII detection | Optional Presidio adapter |
| Local infrastructure | Docker Compose |
| Standards | YAML and Git |
| Initial artifact storage | Local filesystem |

Fluent UI may be selected for a client-specific deployment if a deliberate Microsoft design-system requirement exists. It is not the default product UI decision.

The architecture must remain independent of a specific agent framework.

LangGraph and Microsoft Agent Framework may be integrated later through adapters if justified by actual use cases.

---

# 14. Non-Functional Requirements

## 14.1 Security

- Enforce authorization server-side.
- Apply least-privilege access.
- Isolate tenant and team resources.
- Protect secrets.
- Validate untrusted inputs and outputs.
- Restrict execution network access.
- Enforce resource limits.
- Prevent approval replay.
- Prevent self-approval for sensitive operations.
- Maintain tamper-evident audit evidence.
- Protect CI from sensitive secret exposure.
- Prevent direct publication to protected branches.

## 14.2 Reliability

- Provide explicit execution states.
- Handle failures and timeouts.
- Avoid duplicate execution where idempotency is required.
- Preserve audit evidence when execution fails.
- Handle unavailable external integrations gracefully.

## 14.3 Maintainability

- Apply Clean Architecture.
- Separate domain logic from infrastructure.
- Use explicit interfaces and ports.
- Keep business rules testable without external infrastructure.
- Avoid unnecessary coupling to frameworks.

## 14.4 Extensibility

Support future integrations with:
- Agent runtimes.
- MCP clients.
- Identity providers.
- Git providers.
- Storage providers.
- Policy implementations.
- Evaluation strategies.

## 14.5 Observability

Provide:
- Structured logs.
- Execution identifiers.
- Trace events.
- Error details.
- Metrics.
- Audit evidence.

## 14.6 Portability

The initial implementation targets local Docker-based deployment.

The architecture must allow progressive migration to Azure or other enterprise environments without rewriting domain logic.

---

# 15. Success Metrics

Success criteria must be measurable and associated with the correct delivery phase.

## 15.1 V0 Acceptance Targets

| Metric | Target |
|---|---:|
| End-to-end secure workflow | 100% of defined V0 scenarios pass |
| Approval replay tests | 100% blocked |
| Expired approval tests | 100% blocked |
| Self-approval tests | 100% blocked |
| Tampered patch tests | 100% blocked |
| Forbidden workflow-file modifications | 100% blocked |
| Unauthorized publication attempts | 100% blocked |
| Direct pushes to protected branches by platform | 0 |
| Agent-branch CI exposure to sensitive deployment secrets | 0 |
| Audit tampering detection | 100% of defined tampering scenarios detected |

The security percentages apply to the defined automated test suite, not to every conceivable attack.

## 15.2 Platform Performance Targets

These targets apply when the relevant capabilities are introduced and benchmarked.

| Metric | Target |
|---|---:|
| Policy evaluation overhead | p95 ≤ 250 ms |
| Execution event correlation | 100% of V0 workflow events have a correlation identifier |
| Audit verification | 100% of defined integrity tests pass |

## 15.3 Future Product Metrics

| Metric | Target |
|---|---:|
| Agent PR merge rate | ≥ 60% |
| Median bug-to-verified-PR cycle time | 30% reduction against baseline |
| P1 PII leakage incidents attributable to platform execution | 0 |
| Agent reuse | Measured across teams |
| Agent execution success rate | Measured by agent and version |
| Cost per execution | Measured by execution profile |

Business targets must be validated against a baseline before being treated as achieved outcomes.

---

# 16. Explicit Non-Goals

The platform does not aim to:

- Replace GitHub Copilot.
- Replace enterprise identity providers.
- Replace GitHub or source-control systems.
- Intercept every action performed locally by an IDE or terminal.
- Meter Copilot token consumption outside the platform.
- Control Copilot model selection independently of GitHub organization policies.
- Provide unrestricted agent-to-agent communication.
- Require a specific agent orchestration framework.
- Require Kubernetes for V0.
- Introduce distributed messaging infrastructure without a demonstrated need.
- Provide a shared global control plane across independent customer deployments.
- Claim immutable audit storage without validated storage guarantees.
- Deliver governed BI agents as part of V0.

---

# 17. Key Product Risks

| Risk | Mitigation |
|---|---|
| Agent permissions become too broad | Explicit capability declarations and centralized authorization |
| Agent definitions drift after approval | Versioned manifests and definition digests |
| Prompt injection influences behavior | Treat external content as untrusted and enforce controls outside the model |
| Local IDE actions bypass the gateway | Define the gateway boundary and use repository/CI controls |
| Approval is reused for a modified action | Bind approval to exact operation and artifact hashes |
| Audit chain is rewritten | Signed checkpoints and external head anchoring |
| CI exposes sensitive credentials | No deployment secrets in CI for agent branches |
| GitHub App can modify workflows | Exclude `workflows` permission and reject workflow file changes |
| Database agents expose sensitive data | Separate BI specification with database-enforced protections |
| Product scope delays delivery | Prioritize the V0 vertical slice |
| Framework lock-in | Platform-owned contracts and runtime adapters |
| Ownership is confused with access | Separate ownership, membership, and invocation permissions |

---

# 18. Product Definition of Done

## V0

V0 is complete when:

- Mock OIDC provides distinct requester and approver identities.
- A patch can be submitted through the platform.
- The Policy Engine evaluates the proposed operation.
- Forbidden workflow file changes are rejected.
- The patch is tested in an isolated sandbox.
- A second user can approve the exact artifact.
- Self-approval, expired approval, replay, and artifact modification are rejected.
- The GitHub App publishes only to `agent/<run_id>`.
- Force pushes are prohibited.
- The GitHub App has no `workflows` permission.
- CI on agent branches has no sensitive deployment secrets.
- A pull request is created.
- Audit events are recorded.
- External head anchoring is implemented for the V0 audit verification model.
- The defined audit tampering tests pass.
- The complete V0 workflow is covered by automated integration and security tests.

## Broader Product

The broader product is established when the platform additionally provides:
- Enterprise identity integration.
- Team and tenant administration.
- Agent Registry and lifecycle.
- Agent SDK and hooks.
- Standards and policy management.
- Generalized execution management.
- MCP agent discovery and invocation.
- Functional and security evaluations.
- Portal-based observability.
- Enterprise deployment integrations.

---

# 19. Final Product Statement

Agent Platform is an enterprise control plane for secure and governed AI agent development and execution.

It enables organizations to create reusable agents, control how they are accessed and executed, and provide developers with governed capabilities through familiar tools such as VS Code and GitHub Copilot.

The platform centralizes identity integration, authorization, policies, guardrails, approvals, execution management, and audit evidence.

Its fundamental architectural principle is that **AI models may propose and perform work, but the platform remains responsible for authorization, execution boundaries, approval, and evidence**.

The first release proves this principle through one secure vertical slice: submit a patch, validate it, test it in isolation, obtain independent approval, publish a controlled pull request, and verify the audit chain.

The long-term objective is to make enterprise agents reusable, secure, measurable, and trustworthy.


