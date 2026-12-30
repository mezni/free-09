# Product Vision

| Field | Value |
|---|---|
| Document ID | AP-OV-001 |
| Version | 1.0.0 |
| Status | Draft |
| Owner | Product |
| Last updated | 2026-12-28 |

## 1. Vision

`agent-platform` is an enterprise platform for defining, discovering, publishing, executing, governing, and observing reusable AI agents across an organization's software-engineering and business-intelligence teams.

The platform complements existing developer and enterprise tools—including VS Code, GitHub, GitHub Copilot, data platforms, and identity providers. It does not replace them. It provides the shared control plane, execution capabilities, enterprise context, integration controls, and operational evidence required to use agents safely at scale.

**Build once, share securely, execute with control, and measure outcomes.**

## 2. Problem

Organizations are experimenting with AI assistants and agents in isolated teams and projects. This creates recurring problems:

- Agents and prompts are duplicated, inconsistently maintained, and difficult to discover.
- Agents may access repositories, data, or tools without consistent authorization.
- Agent execution is difficult to trace, reproduce, evaluate, and audit.
- Business rules and technical standards are fragmented across repositories and documents.
- Generated code, SQL, and other artifacts may be published without adequate validation or approval.
- Costs, quality, and operational risks are difficult to attribute to teams and use cases.

## 3. Product outcomes

1. Provide a governed catalog of reusable agents and versions.
2. Let developers invoke approved agents from familiar tools such as VS Code through MCP.
3. Isolate execution and enforce permissions outside the agent prompt.
4. Give agent owners a controlled lifecycle for definition, testing, evaluation, and publication.
5. Provide end-to-end execution traces, artifacts, approvals, and audit evidence.
6. Reuse authorized enterprise knowledge and integrations without exposing secrets to agents.
7. Extend the same platform foundation to software engineering and BI workloads.

## 4. Product principles

- **Human accountability:** humans retain responsibility for consequential decisions.
- **Least privilege:** agents receive only the tools, data, and actions required for a task.
- **Secure by construction:** authorization and safety controls are enforced by platform code, not merely by instructions in prompts.
- **Traceability:** executions, tool calls, approvals, artifacts, and outcomes are attributable.
- **Reusable capabilities:** agents and integrations are versioned and discoverable.
- **Replaceable technology:** AI engines, runtimes, queues, and providers are behind explicit contracts.
- **Progressive delivery:** deliver a complete narrow workflow before expanding breadth.
- **Complement existing tools:** preserve existing developer workflows and systems of record.

## 5. Target users

The platform serves Developers and BI Developers, Agent Owners, Team Leads, Platform Administrators, Security Officers, Auditors, FinOps Analysts, and Approvers. See `personas.md`.

## 6. Initial customer context

The initial demonstration environment represents an insurance company with application engineering and BI teams, GitHub repositories, VS Code, PostgreSQL data, enterprise documentation, and an identity boundary. MVP 0 simulates this environment locally using synthetic data and non-production credentials.

## 7. Success measures

Targets below are proposed acceptance measures and must be calibrated with the pilot customer:

- 100% of platform-mediated executions have a durable execution identifier and trace.
- 100% of tool calls are authorized by platform policy before execution.
- 0 secrets are exposed to agent definitions or sandbox processes unless explicitly scoped and short-lived.
- 100% of published artifacts are associated with an execution, agent version, and publication record.
- Cross-tenant and cross-team negative authorization tests pass.
- A developer can invoke the pilot Software Evolution Agent from VS Code and inspect its execution in the portal.
- Platform usage and estimated/measured costs can be attributed to tenant, team, agent, and execution where source data permits.

## 8. Non-goals

The initial product is not:
- A replacement for GitHub, VS Code, GitHub Copilot, enterprise identity, or the customer's data warehouse.
- An unrestricted autonomous agent marketplace.
- A general-purpose no-code drag-and-drop agent builder.
- A mechanism for agents to bypass human approval or existing change-management controls.
- A production data simulator containing real customer personal information.

## 9. Release strategy

- MVP 0: Client SI Simulation.
- MVP 1: Agent Execution Foundation.
- MVP 2: Enterprise Governance and Multi-Agent Orchestration.
- MVP 3: Multi-Domain Agent Platform, including BI.

The release sequence and gates are defined in `12-build-and-delivery/build-plan.md`.
