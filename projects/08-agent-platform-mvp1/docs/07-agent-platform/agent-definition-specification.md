# Agent Definition Specification

| Field | Value |
|---|---|
| Document ID | AP-AGENT-001 |
| Version | 1.0.0 |
| Status | Draft |
| Owner | Agent Platform |
| Last updated | 2026-12-28 |

## 1. Purpose

An agent is a versioned, declarative package that describes its identity, purpose, execution requirements, instructions, tools, hooks, knowledge needs, policies, and evaluation expectations. It is not a mechanism for granting itself permissions.

## 2. Package principles

- Agent definitions are source-controlled and reviewable.
- A published version is immutable and content-addressed.
- Tool and integration references use registered identifiers, not embedded secrets.
- Requested capabilities are declarations; the platform decides whether they are allowed.
- Platform-enforced security hooks cannot be disabled by the package.
- Runtime and engine are selected by platform policy, not arbitrary untrusted package code.

## 3. Illustrative package structure

```text
software-evolution-agent/
├── agent.yaml
├── instructions/
│   ├── system.md
│   └── workflow.md
├── hooks/
│   ├── before_execution.py
│   └── after_execution.py
├── schemas/
│   ├── input.json
│   └── output.json
├── evaluations/
│   ├── cases.yaml
│   └── rubric.md
├── tests/
└── README.md
```

The exact package layout and executable hook model must be validated before enabling arbitrary user-supplied code. MVP 1 should prefer declarative, constrained hooks or trusted packaged extensions.

## 4. Illustrative manifest

```yaml
apiVersion: agent-platform/v1
kind: Agent
metadata:
  name: software-evolution
  displayName: Software Evolution Agent
  version: 0.1.0
  description: Implements an approved specification in an authorized repository.

spec:
  domain: software-engineering
  execution:
    engine: copilot-sdk
    timeoutSeconds: 900
    resources:
      cpu: "2"
      memory: "4Gi"
  inputs:
    schema: schemas/input.json
  outputs:
    schema: schemas/output.json
  integrations:
    - github-repository-read
    - artifact-publish-request
  tools:
    allow:
      - repository.read
      - repository.search
      - artifact.create
  knowledge:
    sources:
      - repository
      - engineering-standards
  hooks:
    lifecycle:
      - before_execution
      - after_execution
      - on_error
  evaluation:
    suite: evaluations/cases.yaml
```

This is an illustrative v1 contract, not a final schema. The schema must be validated with Pydantic v2 and have a matching JSON Schema for authoring and client validation.

## 5. Required manifest fields

- API version and kind.
- Stable agent name and immutable version.
- Human-readable display name and description.
- Domain and intended audience.
- Input/output schema references.
- Engine compatibility declaration.
- Resource and timeout requirements within platform limits.
- Requested tool and integration capabilities.
- Knowledge source references.
- Lifecycle hook declarations.
- Evaluation suite reference.
- Package digest and provenance at publication time.

## 6. Permissions

Agent definition permissions are requests, not grants. Effective permissions are the intersection of:
1. caller's authority;
2. agent publication and invocation policy;
3. tenant/team policy;
4. registered integration permissions;
5. resource allowlists;
6. platform security constraints.

## 7. Hooks

Supported lifecycle hook names include `before_execution`, `after_execution`, `before_tool_call`, `after_tool_call`, `before_publish`, and `on_error`.

Platform hooks enforce authorization, PII inspection, approval, audit, and sandbox constraints. Agent hooks may perform bounded context preparation, business validation, and output formatting. Agent hooks cannot disable or override platform controls.

## 8. Versioning and publication

Draft changes create a new candidate. Published versions are immutable. Publication requires package validation, dependency and security checks, required evaluations, owner authorization, and an audit record. Rollback means selecting a prior immutable version, not mutating a published package.

## 9. MVP implementation boundary

MVP 1 supports a constrained manifest, a small set of trusted tools, immutable version identity, and the pilot Software Evolution Agent. Full self-service authoring, arbitrary hooks, evaluation gates, and lifecycle governance are expanded in MVP 2.
