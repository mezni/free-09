# MCP Contracts

| Field | Value |
|---|---|
| Document ID | AP-CON-001 |
| Version | 1.0.0 |
| Status | Draft |
| Owner | API / Architecture |
| Last updated | 2026-12-28 |

## 1. Purpose

Define the contract boundary for clients such as VS Code and approved agent hosts to discover and invoke platform capabilities through the Model Context Protocol (MCP). MCP is an interface, not an authorization bypass.

## 2. Gateway responsibilities

The MCP Gateway:
- authenticates the caller or validates a trusted upstream identity context;
- resolves tenant/team scope server-side;
- exposes only tools permitted for the caller and agent;
- validates tool names, schemas, arguments, and payload size;
- performs authorization and policy checks before dispatch;
- enforces rate limits and timeouts;
- records tool request, decision, outcome, and correlation identifiers;
- routes operations to platform services or authorized connectors;
- returns structured, bounded results and safe error codes.

## 3. Initial tool surface

The initial MVP 1 surface should remain small:
- `list_agents`: list agents visible and invocable by the caller, returning identifier, name, version, description, and capabilities.
- `invoke_agent`: request an execution of a selected published/allowed agent and return an `executionId`, initial status, and trace reference.
- `get_execution`: retrieve status and summary for an execution the caller may access.
- `list_execution_events`: retrieve authorized execution events with pagination.

Additional tools such as artifact retrieval, approval response, and integration-specific operations are introduced only when their authorization and contract are defined.

## 4. Invocation contract

A request should contain:
- `agent_id`;
- optional explicit immutable `agent_version` if policy permits pinning;
- task/input payload;
- approved resource references rather than arbitrary credentials;
- client request/idempotency identifier.

The server derives principal, tenant, team, and effective permissions. A caller cannot supply an arbitrary identity, tenant, role, or credential in the payload.

Response:
- `execution_id`;
- `status`;
- `created_at`;
- safe status/trace URL or reference;
- correlation ID.

Long-running work is asynchronous. The MCP call should not hold an unbounded connection while an agent runs.

## 5. Tool authorization

Each exposed tool and each downstream tool call is independently authorized. The platform must not infer permission from an agent prompt, a tool's presence in an agent definition, or the fact that a user can invoke the agent.

## 6. Error model

Return stable machine-readable error codes and concise safe messages. Distinguish authentication (`401`), authorization (`403`), validation (`400`/`422`), missing/inaccessible resources (`404` according to disclosure policy), rate limiting (`429`), and state conflict (`409`).

Do not return stack traces, secrets, raw provider tokens, or unrestricted internal diagnostics.

## 7. Versioning and compatibility

- Keep MCP tool names and schemas backward-compatible within a published contract version.
- Add optional fields before introducing breaking changes.
- Version breaking contract changes explicitly.
- Validate JSON schemas at the gateway boundary.
- Maintain contract tests for each supported client integration.

## 8. Execution events

Execution events are durable records with stable IDs and sequence metadata. Provide a paginated historical API and an optional SSE stream. SSE reconnect uses `Last-Event-ID`; authorization is checked when the stream is opened and event access remains constrained to the execution's tenant/team scope.

## 9. Security requirements

- No direct sandbox-to-MCP-gateway bypass.
- No broad credentials in MCP arguments.
- Restrict resource references to registered/allowed resources.
- Apply request size, result size, rate, and timeout limits.
- Audit both allowed and denied sensitive operations.
- Treat repository, ticket, and documentation content as untrusted data.
