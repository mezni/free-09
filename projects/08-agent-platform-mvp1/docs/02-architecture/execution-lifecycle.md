# Execution Lifecycle

| Field | Value |
|---|---|
| Document ID | AP-ARCH-002 |
| Version | 1.0.0 |
| Status | Draft |
| Owner | Architecture |
| Last updated | 2026-12-28 |

## 1. Purpose

Define the platform-controlled lifecycle for an agent execution from invocation to durable result, including authorization, isolation, tool calls, artifacts, approvals, telemetry, and cleanup.

## 2. Lifecycle

1. **Receive request:** MCP Gateway or Platform API receives invocation, request ID, idempotency key, and authenticated principal.
2. **Authenticate:** validate identity token or trusted local identity adapter assertion.
3. **Resolve context:** resolve tenant and team memberships server-side. Do not trust caller-supplied tenant/team identifiers as authorization evidence.
4. **Authorize invocation:** verify the principal can invoke the agent and access the requested resources.
5. **Resolve agent:** load an approved immutable agent version, package digest, dependencies, hooks, tool allowlist, and policy references.
6. **Create execution:** persist execution record and enqueue dispatch. Return execution ID and status.
7. **Prepare context:** Knowledge Service retrieves only authorized, classified, provenance-bearing context.
8. **Run platform hooks:** execute mandatory platform checks such as authorization, PII controls, policy checks, audit initialization, and sandbox policy.
9. **Provision sandbox:** create an isolated per-execution environment with bounded CPU, memory, duration, filesystem, and network egress.
10. **Start engine:** AI Execution Engine adapter starts the selected SDK/framework using the approved agent definition.
11. **Authorize tool calls:** each tool call passes through gateway/connector authorization, input validation, rate limits, and audit.
12. **Handle sensitive actions:** pause execution and request approval where required. Approval binds to the exact action digest and relevant execution/version/policy context.
13. **Collect outputs:** capture structured result, logs/events, and candidate artifacts. Validate type, size, malware/content policy as appropriate, and PII policy.
14. **Publish if authorized:** Artifact Publisher performs only explicitly authorized write operations. Generation permission does not imply publication permission.
15. **Finalize:** persist result, status, artifact metadata, costs, trace events, and audit events.
16. **Cleanup:** terminate engine session, revoke temporary credentials, destroy sandbox, and release resources.
17. **Expose evidence:** portal and API expose execution timeline and durable events; SSE may stream updates, with persisted event history as source of truth.

## 3. State model

Minimum states:
- `queued`
- `provisioning`
- `running`
- `awaiting_approval`
- `succeeded`
- `failed`
- `cancel_requested`
- `cancelled`
- `timed_out`

Terminal states are `succeeded`, `failed`, `cancelled`, and `timed_out`. State transitions must be validated by domain logic. A duplicate dispatch must not create duplicate side effects.

## 4. Reliability requirements

- Use idempotency keys for client submission and idempotent handlers for queue delivery.
- Assume at-least-once queue delivery.
- Persist state transitions before acknowledging work where required.
- Use leases/heartbeats to detect abandoned workers.
- Define bounded retry budgets and dead-letter handling.
- Cancellation must propagate to engine and sandbox and be recorded.
- Cleanup must run on success, failure, timeout, and cancellation.
- Platform execution state is authoritative; an SDK session is not the system of record.

## 5. Tool-call controls

Every tool call is evaluated independently. The agent's requested tool name is not proof of permission. Enforce tenant/team/resource scope, schema validation, rate limits, policy, and audit. Credentials are resolved by the platform and are not copied into agent prompts or exposed as broad environment variables.

## 6. Hook model

Platform-enforced hooks cannot be disabled by an agent package:
- `before_execution`
- `before_tool_call`
- `after_tool_call`
- `before_publish`
- `after_execution`
- `on_error`

Agent-defined lifecycle hooks may perform bounded context preparation, business validation, formatting, and artifact preparation. They run within the same permission and resource boundaries and cannot weaken platform controls.

## 7. Observability

Propagate W3C `traceparent` across MCP, API, queue, worker, runtime, sandbox-side instrumentation, and connectors where supported. Persist execution events with stable event IDs and sequence/order metadata. Provide:
- historical events endpoint;
- live SSE endpoint `GET /api/v1/executions/{execution_id}/events/stream`;
- `Last-Event-ID` reconnect support;
- authorization on every stream connection;
- persisted event history as source of truth.

## 8. Failure handling

Errors must be classified (validation, authentication, authorization, policy, provider, sandbox, timeout, cancellation, transient infrastructure, permanent execution). User-visible failures should include a safe error code and correlation/execution ID without leaking secrets or internal stack traces.
