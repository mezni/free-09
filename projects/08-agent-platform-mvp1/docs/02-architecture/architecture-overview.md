# Architecture Overview

| Field | Value |
|---|---|
| Document ID | AP-ARCH-001 |
| Version | 1.0.0 |
| Status | Draft |
| Owner | Architecture |
| Last updated | 2026-12-28 |

## 1. Architecture goals

The architecture must support governed agent execution, replaceable AI engines, isolated workloads, enterprise integrations, traceability, and progressive expansion from one pilot workflow to multiple teams and domains.

## 2. Logical architecture

```text
VS Code / Portal / API Clients
            |
       MCP Gateway
            |
       Platform API
            |
  +---------+-------------------------------+
  |              CONTROL PLANE              |
  | Identity Context | Authorization        |
  | Agent Registry   | Policy / Approvals    |
  | Knowledge Service| Execution Management |
  | Artifact Manager | Audit / Cost          |
  | Portal API       | Evaluation            |
  +-----------------+-----------------------+
                    |
              Queue / Worker
                    |
  +-----------------v-----------------------+
  |              EXECUTION PLANE            |
  | Execution Runtime                       |
  |  - lifecycle / timeout / cancel         |
  |  - session and resource management      |
  |  - retry / recovery / cleanup           |
  | AI Execution Engine Adapter             |
  | Per-execution Sandbox                   |
  | Authorized Tools and Connectors         |
  +-----------------------------------------+
       |            |              |
     GitHub       PostgreSQL    Knowledge Sources
       |
 Artifact Publisher (separate write contract)
```

## 3. Architectural style

- Modular monolith for the initial Control Plane, organized by business capability and Clean Architecture boundaries.
- Separate execution worker/runtime boundary for isolated and resource-intensive agent workloads.
- API-first contracts for portal, MCP, connectors, and execution events.
- Asynchronous execution for long-running work.
- Provider-neutral interfaces for AI engine, queue, identity, storage, and integrations.
- One portal with role-based workspaces rather than separate applications per persona.

## 4. Control Plane responsibilities

The Control Plane is the system of record for users' platform-mediated actions and execution metadata. It authenticates requests, resolves tenant/team scope, authorizes operations, resolves agent versions and policies, creates executions, manages approvals, stores artifacts metadata, and exposes audit and trace data.

It does not run untrusted agent code inside the API process.

## 5. Execution Plane responsibilities

The Execution Plane runs an execution under a bounded context and resource policy. It manages sandbox lifecycle, engine sessions, authorized tool invocation, cancellation, timeouts, retries, heartbeats, result collection, and cleanup.

The AI Execution Engine is the adapter that invokes the chosen SDK or framework. The Execution Runtime is the platform service that manages the execution lifecycle. They are separate abstractions.

## 6. Key components

| Component | Responsibility |
|---|---|
| Portal | Human-facing role-based workspaces |
| Platform API | Authenticated business API |
| MCP Gateway | MCP authentication, authorization, validation, rate limiting, audit |
| Agent Registry | Resolve agent definitions and immutable versions |
| Policy Engine | Evaluate access and action policies |
| Approval Manager | Request and validate human approvals |
| Execution Manager | Durable execution state and dispatch |
| Execution Runtime | Workload lifecycle and isolation |
| AI Execution Engine | SDK/framework adapter |
| Knowledge Service | Resolve authorized enterprise context |
| Integration Registry | Provider configuration and resource allowlists |
| Integration Connector | Read/query operations against external systems |
| Artifact Publisher | Controlled write/publication operations |
| Artifact Manager | Validate, store, and track generated artifacts |
| Audit Service | Append-only security and business evidence |
| Observability | Metrics, logs, traces, and correlation |

## 7. Data and trust boundaries

- Browser/client to API: untrusted network boundary.
- API to worker: authenticated service boundary and durable queue.
- Worker to sandbox: workload isolation boundary.
- Sandbox to tools: restricted egress and per-tool authorization.
- Platform to external systems: connector-specific credentials and resource allowlists.
- Tenant/team boundaries: enforced in application authorization and database controls.

## 8. Deployment profiles

Local development uses Docker Compose and local adapters. A pilot deployment may use Azure services such as Entra ID, Container Apps or an appropriate sandbox service, PostgreSQL, Service Bus, Key Vault, and Application Insights. Selection of a production sandbox service requires a technical proof of capability; do not assume that a general-purpose container host provides the required isolation.

Support dedicated single-tenant deployments and logically isolated multi-tenant deployments.

## 9. Quality attributes

Security, isolation, traceability, reliability, maintainability, portability, and cost visibility take precedence over premature horizontal decomposition. The initial modular monolith should preserve module boundaries so services can be extracted when scale or isolation requirements justify it.
