# Integration Architecture

| Field | Value |
|---|---|
| Document ID | AP-INT-001 |
| Version | 1.0.0 |
| Status | Draft |
| Owner | Integration Architecture |
| Last updated | 2026-12-28 |

## 1. Purpose

Integrations connect the platform to enterprise identity, source control, AI execution engines, data systems, knowledge sources, and observability services. Integrations must be explicit, scoped, auditable, and replaceable.

## 2. Integration principles

- Use provider-neutral domain contracts.
- Keep credentials in trusted platform services or managed secret stores.
- Resolve credentials server-side and scope them to the requested operation/resource.
- Do not expose provider secrets to agent prompts or general sandbox environment variables.
- Enforce resource allowlists and tenant/team ownership.
- Separate read/query connectors from write/publication contracts.
- Record provider identity, resource, operation, outcome, and correlation.
- Treat all external content as untrusted input.

## 3. Integration Registry

The Integration Registry stores:
- provider type and configuration;
- tenant/team scope;
- enabled/disabled state;
- secret reference, not secret value;
- authorized resource identifiers and allowlists;
- permitted operations;
- credential rotation metadata;
- health and capability metadata.

Only authorized administrators may configure integrations. Runtime resolves an integration reference and receives a narrowly scoped capability, not the underlying secret.

## 4. Core integration contracts

### IntegrationConnector

Provides authorized read/query capabilities against external systems. Examples: list repository files, read file contents, search code, retrieve pull request metadata, query approved database views.

### ArtifactPublisher

Performs controlled write/publication operations. Examples: create execution branch, commit validated files, open pull request, publish an approved artifact.

These are separate contracts because read access and write authority have different risk, credential, approval, and audit requirements.

## 5. GitHub

- Prefer GitHub App installation permissions or another customer-approved provider mechanism.
- Restrict repository access to registered allowlists.
- Read connector and publisher permissions are separate.
- Publisher writes only to an execution-specific branch such as `agent/<run_id>`.
- No force push.
- No direct push to protected/default branches.
- Changes to `.github/workflows/**`, CI configuration, or security policy files require elevated explicit approval.
- Pull requests include execution and agent-version provenance where feasible.

GitHub App authentication does not automatically authenticate the Copilot SDK. Validate Copilot SDK authentication separately.

## 6. Copilot SDK

The Copilot SDK is the initial candidate AI Execution Engine adapter. Validate:
- supported user and service authentication modes;
- organization policy and licensing;
- billing and usage reporting;
- supported hosting/runtime constraints;
- tool invocation and event APIs;
- agent definition compatibility.

Do not assume that VS Code `.agent.md` definitions are directly compatible with SDK agent definitions without a proof of compatibility.

## 7. MCP

MCP Gateway exposes approved platform tools to VS Code and other clients. Gateway authorization, validation, rate limiting, and audit apply regardless of client.

## 8. PostgreSQL

MVP 0 runs a synthetic insurance database. MVP 3 adds a platform connector using a read-only database identity and approved views. Enforce query validation, statement timeout, row and byte limits, masking, and data-access policy.

## 9. Identity and secrets

MVP 0 uses local non-production identity fixtures and generated local secrets. Pilot uses customer-approved Entra ID/OIDC and managed secrets. Never commit credentials or use real customer secrets in local demo configuration.

## 10. Observability integrations

Use OpenTelemetry-compatible instrumentation and Jaeger locally. Production telemetry may route to the customer's approved observability platform. Trace propagation should use W3C Trace Context where supported.
