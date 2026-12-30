# API Contract — Agent Harness (V0)

> **Status:** Draft (`docs/02-api/api-contract.md`)
> **Companions:** `product.md`, `architecture.md`, `domain-and-data-model.md`
> **Surfaces:** REST (`/v1`) and MCP (`/mcp`), both served by the gateway and backed by the same application services and policy checks.

---

## 1. Conventions

- Local base URL: `http://127.0.0.1:8000`. TLS is mandatory outside loopback.
- JSON, UTF-8, `snake_case`. Timestamps are RFC 3339 UTC.
- IDs are UUIDs. `patch_sha256` is 64 hex characters. `base_sha`, `tree_sha` and `commit_sha` are full Git object IDs.
- Unknown request fields are rejected. `tenant_id` and identities are never accepted from the client.
- Every response carries `X-Request-Id`, which also appears in the audit event.
- If the policy engine or audit outbox is unavailable, the request fails with `503`. Nothing proceeds unaudited.

## 2. Authentication

`Authorization: Bearer <JWT>` on every call except `GET /healthz`.

| Claim | Rule |
| :--- | :--- |
| `iss`, `aud`, `exp` | Verified against the configured issuer |
| `sub` | Identity, together with `iss` |
| `harness_tenant` | Tenant; claim name is configurable; `_system` is refused |
| `roles` | `requester`, `approver` |
| `scope` | `runs:write`, `runs:read`, `approvals:read`, `approvals:decide` |

**The token used by Copilot carries only `runs:write runs:read`.** Approval scopes are issued only to the approval CLI, which keeps its token in memory. There is no approval tool in MCP. The approver should work from a session that Copilot cannot reach.

V0 uses a pre-issued mock OIDC token. It does not implement MCP OAuth authorization and must not publish OAuth discovery metadata. V1 adds OAuth with Entra ID / OIDC.

## 3. Limits (proposed defaults, set in `platform.yaml`)

| Limit | Default |
| :--- | :--- |
| Patch size | 1 MiB |
| Files changed | 100 |
| Sandbox wall-clock time | 10 minutes |
| Approval lifetime | 60 minutes |

## 4. Patch format

- Output of `git diff --no-color --no-ext-diff --full-index <base_sha>`.
- New files must be tracked first (`git add -N`), or the diff omits them.
- Text only. Binary patches, symlinks and submodule changes are refused.
- `base_sha` must already be pushed and reachable from `base_branch`.
- Blocked: `.github/**`, `CODEOWNERS` anywhere, paths outside the repository.

## 5. REST endpoints

| Method and path | Scope | Role | Success |
| :--- | :--- | :--- | :--- |
| `POST /v1/runs` | `runs:write` | `requester` | `202` |
| `GET /v1/runs/{run_id}` | `runs:read` | owner or `approver` | `200` |
| `GET /v1/approvals?state=pending` | `approvals:read` | `approver` | `200` |
| `GET /v1/approvals/{approval_id}` | `approvals:read` | `approver` | `200` |
| `POST /v1/approvals/{approval_id}/decision` | `approvals:decide` | `approver` | `200` |
| `GET /healthz` | — | — | `200` |

### 5.1 `POST /v1/runs`

Header: `Idempotency-Key` (required, 8 to 128 characters of `A-Z a-z 0-9 _ -`).

```json
{
  "agent_name": "agent-dev",
  "repo_id": "org/repo",
  "base_branch": "main",
  "base_sha": "4b825dc642cb6eb9a060e54bf8d69288fbee4904",
  "patch": "diff --git a/src/app.py b/src/app.py\n..."
}
```

The gateway authenticates, authorizes, builds the tree and checks paths **before** answering. Testing is asynchronous.

`202 Accepted`, with `Location: /v1/runs/{run_id}`:

```json
{
  "run_id": "7f1c...",
  "status": "TESTING",
  "patch_sha256": "9a0e...",
  "tree_sha": "c3d1..."
}
```

A refusal after the run is created (bad patch, blocked path) moves it to `REJECTED` and returns the error with its `run_id`.

**Idempotency:** the key is scoped to tenant and requester. `request_sha256` is the SHA-256 of the RFC 8785 form of `{agent_name, repo_id, base_branch, base_sha, patch_sha256}`. A repeat with the same hash returns the original outcome. A different hash returns `409`.

### 5.2 `GET /v1/runs/{run_id}`

```json
{
  "run_id": "7f1c...",
  "status": "PENDING_APPROVAL",
  "failure_code": null,
  "repo_id": "org/repo",
  "base_branch": "main",
  "base_sha": "4b82...",
  "tree_sha": "c3d1...",
  "approval_id": "b2a9...",
  "approval_expires_at": "2027-01-04T15:00:00Z",
  "pr_url": null
}
```

Poll every few seconds. Final states: `REJECTED`, `TEST_FAILED`, `DENIED`, `EXPIRED`, `INVALIDATED`, `PUBLISH_FAILED`, `PR_OPENED`.

### 5.3 `GET /v1/approvals/{approval_id}`

```json
{
  "approval_id": "b2a9...",
  "run_id": "7f1c...",
  "state": "pending",
  "requester": {"iss": "http://mock-oidc", "sub": "alice"},
  "tool_name": "publish_pull_request",
  "repo_id": "org/repo",
  "base_branch": "main",
  "base_sha": "4b82...",
  "patch_sha256": "9a0e...",
  "tree_sha": "c3d1...",
  "policy_version": "p1",
  "expires_at": "2027-01-04T15:00:00Z",
  "diff": "diff --git ...",
  "test_report": {"exit_code": 0, "passed": 42, "failed": 0, "log_excerpt": "..."},
  "risk_flags": [{"code": "TESTS_MODIFIED", "path": "tests/test_app.py"}]
}
```

`state` is `pending`, `approved`, `denied` or `expired`. The diff and test report are untrusted text: clients strip terminal control characters before display. The list endpoint returns the same identifiers without `diff` or `test_report`, paginated with `cursor` and `limit` (maximum 100).

Risk flag codes: `TESTS_MODIFIED`, `BUILD_FILE_MODIFIED`, `DEPENDENCIES_MODIFIED`.

### 5.4 `POST /v1/approvals/{approval_id}/decision`

```json
{ "decision": "approve", "tree_sha": "c3d1..." }
```

`200 OK`:

```json
{ "approval_id": "b2a9...", "run_id": "7f1c...", "decision": "approve", "run_status": "PUBLISHING" }
```

Publishing runs after the decision commits. A second decision, even an identical one, returns `409`. To learn the outcome after a lost response, read the approval.

## 6. MCP surface

- One Streamable HTTP endpoint: `POST /mcp`.
- Build on the official MCP SDK and serve revision `2026-07-28`, keeping `2025-11-25` for older clients. Do not depend on protocol sessions.
- Validate the `Origin` header and bind to loopback in local deployments.
- Apply authorization to the parsed request. Never trust `Mcp-Method` or `Mcp-Name` headers alone.

### 6.1 Tools

| Tool | Arguments | Result |
| :--- | :--- | :--- |
| `submit_patch` | `repo_id`, `base_branch`, `base_sha`, `patch`, `idempotency_key` | Same body as `POST /v1/runs` |
| `get_run` | `run_id` | Same body as `GET /v1/runs/{run_id}` |

`agent_name` is fixed to `agent-dev` by the server. A refused call returns a tool result with `isError: true` and the problem object of section 7.

A model may corrupt a long diff while retyping it into a tool argument. For anything beyond a small change, use the CLI, which sends the exact `git diff` output.

### 6.2 VS Code configuration (`.vscode/mcp.json`)

```json
{
  "inputs": [
    {"type": "promptString", "id": "harness-token", "description": "Harness token", "password": true}
  ],
  "servers": {
    "agent-harness": {
      "type": "http",
      "url": "http://127.0.0.1:8000/mcp",
      "headers": {"Authorization": "Bearer ${input:harness-token}"}
    }
  }
}
```

Some VS Code Copilot agent sessions do not receive servers that need `${input:...}`. For those, use the portable `.mcp.json` format (`mcpServers`) with `"Bearer ${HARNESS_TOKEN}"`. Verify with the VS Code version you demo.

## 7. Errors

`Content-Type: application/problem+json` (RFC 9457):

```json
{
  "type": "about:blank",
  "title": "Path not allowed",
  "status": 403,
  "code": "PATH_BLOCKED",
  "detail": ".github/workflows/ci.yml cannot be changed",
  "run_id": "7f1c...",
  "request_id": "req-..."
}
```

| Status | `code` |
| :--- | :--- |
| `400` | `INVALID_REQUEST`, `PATCH_INVALID`, `BASE_NOT_FOUND` |
| `401` | `UNAUTHENTICATED` |
| `403` | `FORBIDDEN`, `REPO_NOT_ALLOWED`, `PATH_BLOCKED`, `AGENT_SUSPENDED`, `SELF_APPROVAL` |
| `404` | `NOT_FOUND` (also for another tenant's or another requester's resources) |
| `409` | `IDEMPOTENCY_MISMATCH`, `APPROVAL_CONSUMED`, `APPROVAL_EXPIRED`, `TREE_MISMATCH`, `POLICY_DRIFT`, `SPEC_DRIFT` |
| `413` | `PATCH_TOO_LARGE` |
| `429` | `BUDGET_EXCEEDED` (with `Retry-After` when the budget resets) |
| `503` | `DEPENDENCY_UNAVAILABLE` |

Test and publish failures happen after the response, so they appear in `failure_code`: `TESTS_FAILED`, `SANDBOX_TIMEOUT`, `PUSH_REJECTED`, `PR_CREATE_FAILED` (run stays `PR_PENDING` and is retried).

`POLICY_DRIFT` and `SPEC_DRIFT` move the run to `INVALIDATED`. A suspended agent does the same, with `AGENT_SUSPENDED`.

## 8. Approval and submission CLI

```text
harness submit --repo org/repo --base-branch main     # builds the diff and calls POST /v1/runs
harness status <run_id>
harness approvals list
harness approvals show <approval_id>
harness approvals approve <approval_id> --tree-sha <sha>
harness approvals deny <approval_id> --tree-sha <sha>
```

## 9. Contract tests

- Each error code in section 7 has one test, including its audit event.
- A Copilot-scoped token receives `403` on every approval endpoint.
- The same submission through REST and MCP produces the same `tree_sha`.
- Replaying an `Idempotency-Key` creates exactly one run.
- A patch from `git diff` with new, deleted and renamed files builds the expected tree.
