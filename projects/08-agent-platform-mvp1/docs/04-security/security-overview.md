# Security Overview

| Field | Value |
|---|---|
| Document ID | AP-SEC-001 |
| Version | 1.0.0 |
| Status | Draft |
| Owner | Security |
| Last updated | 2026-12-28 |

## 1. Security objectives

Protect enterprise identities, source code, business data, credentials, generated artifacts, and execution evidence. Prevent unauthorized actions, cross-tenant disclosure, uncontrolled code/data access, and untraceable publication.

## 2. Security principles

- Zero trust between clients, services, workers, sandboxes, and external systems.
- Least privilege and explicit deny by default.
- Separate human identity from workload identity.
- Server-side authorization; prompts are not security controls.
- Isolated execution with restricted egress.
- Short-lived, scoped credentials resolved by trusted platform services.
- Human approval for sensitive actions.
- Data minimization, classification, masking, and retention.
- Append-only audit evidence and traceability.
- Secure defaults and negative security tests.

## 3. Threat areas

- Prompt injection in repository files, tickets, documentation, web pages, and database content.
- Agent misuse of tools or confused-deputy behavior.
- Cross-tenant or cross-team data leakage.
- Credential theft or accidental exposure in prompts, logs, environment variables, or artifacts.
- Malicious or unsafe generated code.
- Unauthorized publication or changes to protected GitHub resources.
- SQL injection, unsafe queries, excessive data extraction, or PII disclosure.
- Replay, duplicate queue delivery, stale approvals, and execution-state tampering.
- Compromised dependencies, agent packages, or integration endpoints.

## 4. Mandatory controls

- OIDC-based human authentication; Entra ID is the target enterprise provider.
- Distinct workload identity for services and workers.
- Server-side tenant/team resolution and authorization.
- PostgreSQL role separation and RLS.
- Per-execution sandbox, resource limits, restricted egress, and cleanup.
- MCP Gateway allowlists, schema validation, authorization, rate limits, and audit.
- Integration secrets never exposed to agent definitions or broadly to sandbox processes.
- PII inspection and masking according to classification and use case.
- Approval bound to exact action digest and expiry.
- Git publication restricted to execution-scoped branches; no force push or protected-branch direct push.
- Audit records append-only with integrity verification.
- OpenTelemetry trace propagation and secure logging.

## 5. Data classification baseline

Use at least:
- Public
- Internal
- Confidential
- Restricted / Personal Data

Each source and artifact must have a classification or an explicit unknown state. Unknown classification must not silently be treated as public. Access and processing policies determine whether content may enter an agent context, be logged, or be published.

## 6. Secure development requirements

- Dependency pinning and vulnerability scanning.
- Secret scanning and no committed local credentials.
- Static analysis and type checking.
- Unit, integration, authorization, tenant-isolation, and security tests.
- No production credentials or customer data in local MVP 0.
- Security-sensitive configuration must fail closed.
- Errors and logs must not reveal tokens, passwords, private keys, or sensitive payloads.

## 7. Security ownership

Security requirements are cross-cutting and owned jointly by platform engineering and security. Each MVP has explicit security acceptance tests. Security controls must be implemented in trusted platform components, not delegated solely to agent instructions.
