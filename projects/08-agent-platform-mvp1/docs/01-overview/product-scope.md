# Product Scope

| Field | Value |
|---|---|
| Document ID | AP-OV-002 |
| Version | 1.0.0 |
| Status | Draft |
| Owner | Product |
| Last updated | 2026-12-28 |

## 1. Scope statement

This document establishes the product boundary for the initial four-MVP delivery. Features are included only when assigned to an MVP and covered by an acceptance gate.

## 2. In scope by MVP

### MVP 0 — Client SI Simulation

- Local `insurance-demo` tenant with App and BI teams.
- Synthetic users, roles, memberships, and OIDC-compatible local identity adapter.
- Simulated application and BI repositories.
- PostgreSQL insurance schema and synthetic seed data.
- Business glossary, insurance domain documentation, and development standards.
- Local integration endpoints and non-production credentials.
- Docker Compose startup, reset, and validation procedures.
- Team isolation and reproducibility tests.

MVP 0 is a client-environment simulation, not part of the agent-platform domain model. It must not require production credentials or production data.

### MVP 1 — Agent Execution Foundation

- Platform API and minimal portal.
- Declarative agent package and version identity.
- Agent registry sufficient to resolve approved agents.
- MCP Gateway and VS Code invocation path.
- Execution Runtime and replaceable AI Execution Engine adapter, initially using GitHub Copilot SDK subject to authentication and licensing validation.
- Per-execution Docker sandbox.
- GitHub read connector and separate artifact publication contract.
- Execution state, tool-call trace, artifact metadata, and basic audit.
- Baseline authorization, tenant/team scope, PII controls, and basic human approval.
- Basic cost attribution where provider data is available.
- End-to-end demo for specification-to-code evolution.

### MVP 2 — Enterprise Governance and Multi-Agent Orchestration

- Team administration and delegated ownership.
- Agent lifecycle: draft, validate, publish, deprecate, archive.
- Versioned policy engine and integration registry.
- Evaluation suites and quality gates.
- Approval workflows with exact action-digest binding and Separation of Duties.
- Enhanced audit integrity, FinOps budgets and enforcement checkpoints.
- Code Review Agent and controlled agent-to-agent orchestration.
- Administrative and security workspaces.

### MVP 3 — Multi-Domain Agent Platform

- BI Analyst and Data Quality agents.
- PostgreSQL connector with read-only database identity.
- Approved views, query validation, masking, timeouts, and result limits.
- SQL and BI artifacts with provenance.
- BI evaluation and cross-domain knowledge controls.

## 3. Explicit exclusions from initial delivery

- Direct write access to production systems.
- Unrestricted internet egress from execution sandboxes.
- Direct push to protected/default Git branches.
- Autonomous approval of sensitive actions.
- Unrestricted agent-to-agent discovery or invocation.
- Real customer data in the local demo.
- Full multi-cloud deployment automation.
- A complete enterprise marketplace with billing and commercial subscriptions.
- Replacing GitHub Copilot or the customer's existing development environment.

## 4. Deployment model

The architecture must support:
1. A dedicated single-tenant deployment for a customer.
2. Logical multi-tenant isolation in a shared deployment.

The first local demo can run as a single logical tenant. This does not remove the need to design tenant-scoped records and authorization boundaries from the beginning.

## 5. Scope control

A feature is not considered included merely because a component appears in the target architecture. It must have:
- an owning MVP;
- a documented user or system outcome;
- an API or domain contract where applicable;
- security and failure behavior;
- tests and measurable acceptance criteria.

Changes to MVP scope require an update to this document, the build plan, and relevant requirements traceability.
