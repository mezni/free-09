# API Error Model — Agent Platform

## 1. Goals

Provide predictable, safe errors across HTTP and MCP interfaces.

## 2. Error shape

Conceptual response:

```json
{
  "code": "POLICY_DENIED",
  "message": "The requested action is not permitted.",
  "retryable": false,
  "correlation_id": "..."
}
```

The exact schema is finalized with the API contract.

## 3. Error categories

| Category | Examples |
|---|---|
| Authentication | Missing, invalid, expired token |
| Authorization | Tenant mismatch, role denial, tool not allowed |
| Validation | Invalid AgentSpec, malformed patch, invalid path |
| Conflict | Invalid state transition, idempotency conflict |
| Approval | Expired, rejected, consumed or mismatched approval |
| Execution | Sandbox failure, timeout, resource limit |
| Integration | GitHub unavailable, token failure |
| Internal | Unexpected platform failure |

## 4. Safety rules

- Do not reveal secrets, tokens, stack traces or internal paths.
- Do not distinguish sensitive resource existence when that leaks information across tenants.
- Include correlation ID.
- Mark retryability accurately.
- Fail closed for security control failures.
- Preserve structured internal diagnostics in protected logs, not client responses.
