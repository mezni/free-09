# MCP and Patch API Contract — V0

**Status:** Contract outline; finalize schemas in the corresponding implementation increments.

## 1. Principles

- MCP server runs inside the Control Plane.
- All protected tools require verified identity context.
- Tenant context is resolved server-side.
- MCP arguments are untrusted input.
- Tools call application use cases; they do not implement business rules.
- Responses expose stable, versioned contracts and correlation identifiers.

## 2. Initial tool candidates

| Tool | Purpose |
|---|---|
| `list_agents` | Discover agents visible to the authenticated user |
| `get_agent` | Retrieve an authorized agent definition/revision summary |
| `submit_patch` | Submit patch request for policy-controlled processing |
| `get_execution` | Retrieve execution state and permitted evidence |
| `request_approval` | Create/inspect approval request where policy allows |
| `get_audit_evidence` | Retrieve authorized audit evidence |

Exact tool list and schemas are finalized during gateway implementation.

## 3. Patch request conceptual fields

- repository reference resolved against server allowlist;
- base branch;
- base commit SHA;
- patch content or controlled artifact reference;
- requested agent/revision;
- idempotency key;
- bounded metadata.

Do not accept tenant ID, Docker options, arbitrary command, arbitrary image, mount list or GitHub token from caller.

## 4. Server-computed evidence

The server computes:
- canonical request/argument hash;
- patch SHA-256;
- resulting Git tree SHA;
- policy version and decision evidence.

## 5. Error contract

Errors include stable code, safe message, retryability where applicable and correlation ID. Never expose stack traces, secrets, internal filesystem paths or raw credential data.

## 6. Versioning

Version MCP tool schemas and HTTP contracts. Breaking changes require explicit versioning and compatibility tests.
