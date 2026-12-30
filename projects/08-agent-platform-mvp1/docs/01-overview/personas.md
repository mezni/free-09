# Product Personas

| Field | Value |
|---|---|
| Document ID | AP-OV-003 |
| Version | 1.0.0 |
| Status | Draft |
| Owner | Product |
| Last updated | 2026-12-28 |

## 1. Persona summary

| Persona | Primary goal | Main platform capabilities |
|---|---|---|
| Developer | Complete engineering work faster and safely | Discover/invoke agents, review traces, retrieve artifacts |
| BI Developer | Analyze approved data and produce trusted BI outputs | Discover BI agents, inspect SQL/results, access governed datasets |
| Agent Owner | Build and maintain reusable agents | Define, test, evaluate, version, and publish agents |
| Team Lead | Enable team productivity with visibility | Manage team access, review usage and outcomes |
| Platform Administrator | Operate the platform | Configure environments, integrations, policies, and runtime |
| Security Officer | Enforce security and investigate risk | Review policies, sensitive actions, security events |
| Auditor | Verify who did what and under which authority | Read audit trails, approvals, provenance, and integrity evidence |
| FinOps Analyst | Understand and control platform cost | Analyze usage, budgets, attribution, and anomalies |
| Approver | Authorize a specific sensitive action | Review exact action payload, context, risk, and expiry |

## 2. Persona details

### Developer

Uses VS Code, GitHub, and the team's existing SDLC. Wants to invoke approved agents without learning a separate workflow. Needs clear execution status, actionable findings, and links to generated artifacts or pull requests. Cannot grant an agent permissions that the developer does not possess.

### BI Developer

Works with business metrics, data models, SQL, and reporting. Needs agents to use approved datasets and views only. Must be able to inspect generated SQL, execution limits, data lineage, and result provenance.

### Agent Owner

Owns an agent's definition, dependencies, tools, hooks, tests, evaluation criteria, and release notes. Can publish only within delegated scope and after required quality/security gates.

### Team Lead

Manages team membership and monitors agent adoption, outcomes, and execution history. Team administration must not grant access to another team's resources.

### Platform Administrator

Configures platform-level services and deployment operations. Administrative capabilities are separated from ordinary runtime permissions and audited.

### Security Officer

Defines or reviews security policy, data classification, sensitive tool permissions, and risk controls. Can investigate blocked actions and policy violations.

### Auditor

Has read-only access to authorized audit evidence. Must not be able to modify execution records or audit history.

### FinOps Analyst

Reviews provider-reported, measured, and estimated cost data separately. Can configure or review budgets according to assigned role; enforcement is implemented at platform checkpoints.

### Approver

Receives a request for one specific action. Approval is bound to the exact action digest, execution, agent version, policy version, expiry, and approver identity. For high-risk actions, the approver must not be the initiator.

## 3. Authorization principle

Personas describe responsibilities, not automatic permissions. Effective access is derived from authenticated identity, tenant membership, team membership, resource ownership, policy, and action risk. The server resolves tenant and team context; clients cannot select arbitrary scope by submitting IDs.

## 4. MVP coverage

- MVP 0: simulated users and roles for App and BI teams.
- MVP 1: Developer, Agent Owner, Platform Administrator, and basic Approver flows.
- MVP 2: full Team Lead, Security Officer, Auditor, FinOps Analyst, and governed Approver workspaces.
- MVP 3: BI Developer and data-specific authorization.
