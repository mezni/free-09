# Product Use Cases

| Field | Value |
|---|---|
| Document ID | AP-OV-004 |
| Version | 1.0.0 |
| Status | Draft |
| Owner | Product |
| Last updated | 2026-12-28 |

## 1. Application use cases

### A1 — Ticket to Specification

**Goal:** turn an approved work item into a structured technical specification using authorized repository and business context.

**Primary actor:** Developer.

**Outcome:** specification artifact with source references, assumptions, open questions, and traceable execution.

**Target:** Later.

### A2 — Evolution from Specification

**Goal:** implement an approved specification in an existing application repository.

**Primary actor:** Developer.

**Main flow:** developer invokes Software Evolution Agent from VS Code; platform authenticates and authorizes; runtime resolves agent version and context; sandbox checks out an allowed repository revision; agent analyzes code and creates changes; platform validates and collects artifacts; optional approval is obtained; Artifact Publisher creates an execution-scoped branch and pull request; portal displays trace and artifacts.

**Guardrails:** read-only repository access by default; write operations use a dedicated `agent/<run_id>` branch; no force push or direct push to protected/default branches; sensitive workflow and policy files require elevated approval.

**Target:** MVP 1 pilot and main demo.

### A3 — Pull Request Review

**Goal:** review a pull request for correctness, maintainability, test coverage, and security issues.

**Primary actor:** Developer.

**Outcome:** structured review findings with severity, evidence, and suggested remediation.

**Target:** MVP 2 pilot.

### A4 — Vulnerable Dependency Remediation

**Goal:** identify and propose remediation for vulnerable dependencies.

**Primary actor:** Developer / Security Officer.

**Outcome:** dependency update proposal, test evidence, and risk summary.

**Target:** Later.

## 2. BI use cases

### B1 — Create a Business Metric

**Goal:** define a business metric from approved business definitions and data sources.

**Primary actor:** BI Developer.

**Outcome:** metric definition, SQL or semantic expression, validation evidence, and documentation.

**Target:** MVP 3 pilot.

### B2 — Data Quality Analysis

**Goal:** profile approved datasets and identify quality anomalies.

**Primary actor:** BI Developer.

**Outcome:** data quality report with reproducible checks and source provenance.

**Target:** MVP 3 pilot.

### B3 — Schema Change Impact Analysis

**Goal:** identify downstream reports, metrics, and agents affected by a schema change.

**Target:** Later.

### B4 — BI Documentation

**Goal:** generate or update documentation for approved data assets.

**Target:** Later.

## 3. Governance use cases

### G1 — Add and Manage a Team

Create a team, assign owners and members, and scope resources and agent access.

**Target:** MVP 2.

### G2 — Publish an Agent

Validate an agent package, run quality gates, assign a version, and publish it to an authorized audience.

**Target:** MVP 2. MVP 1 supports only the minimum registry and controlled pilot configuration.

### G3 — Approve a Sensitive Action

Present the exact action and risk context to an eligible approver. Approval is digest-bound, time-limited, and subject to Separation of Duties where required.

**Target:** basic gate MVP 1; full policy and SoD MVP 2.

### G4 — Trace an Execution

Inspect execution status, timeline, tool calls, policy decisions, approvals, artifacts, and cost evidence.

**Target:** MVP 1.

### G5 — Manage Costs and Budgets

Attribute costs to tenant, team, agent, and execution; configure budgets and enforce limits at controllable checkpoints.

**Target:** basic attribution MVP 1; budget governance MVP 2.

## 4. Cross-cutting use-case rules

- All operations are authenticated and authorized server-side.
- Each execution is associated with tenant, team, initiating identity, agent ID, and immutable agent version.
- Tool calls are independently authorized.
- External content is treated as untrusted input and may contain prompt injection.
- Sensitive actions require an explicit platform approval decision.
- Artifacts retain provenance to the originating execution.
- Failure, cancellation, retry, and cleanup are visible in execution history.
