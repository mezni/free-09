# Agent Definition Contract

**Schema version**: 1.0

This document defines the contract that an agent definition (typically `agent.yaml`) must satisfy to be valid, loadable, and executable within the agent platform. The contract is declarative and versioned; the runtime enforces its terms.

---

## 1. YAML schema version 1.0

All agent definitions must declare `schema_version: "1.0"` at the top of the file. This version is separate from the agent's `version` field (e.g., `"1.0.0"`). The schema version is incremented when the set of required or optional fields changes. The current platform supports schema version 1.0; future versions (e.g., 2.0) will be registered in the platform registry and may require migration steps.

Example declaration:

```yaml
schema_version: "1.0"
```

---

## 2. Required metadata and ownership

Every agent definition must include the following metadata fields:

| Field | Description |
|---|---|
| `name` | Human-readable agent name (e.g., "Code Review Agent"). Must be unique within the tenant. |
| `slug` | Machine-readable identifier (lowercase, hyphen-separated; e.g., `code-review`). Used for programmatic reference. |
| `description` | Multi-line string describing the agent's purpose and scope. |
| `version` | Semantic version string (e.g., `"1.0.0"`). New versions are published as immutable revisions. |
| `owner_team` | The team or organizational unit that owns the agent (e.g., `application-engineering`). Used for policy enforcement. |

---

## 3. Supported capabilities

Capabilities are declarative assertions of what the agent is designed to do. They are **requests**, not grants; the platform determines which capabilities are effectively allowed based on permissions, policies, and security constraints.

Supported capability categories include:

- `code_analysis` – Static or dynamic analysis of source code.
- `code_review` – Reviewing pull requests, committing feedback, or producing review artifacts.
- `test_generation` – Generating test suites or test scripts.
- `artifact_publish` – Publishing results as execution artifacts.
- `repository_read` – Reading files from a repository.
- `repository_write` – Writing/modifying files in a repository.

Each capability may appear under the `capabilities` list in the agent definition.

---

## 4. Tool permission semantics

Tools declared in an agent's `tools` section are **requests for permission**, not automatic grants. Effective permissions are computed as the intersection of:

1. The agent's declared tool permissions.
2. The caller's authority.
3. The agent's publication and invocation policy.
4. The tenant/team policy.
5. Registered integration permissions.
6. Resource allowlists.
7. Platform security constraints (e.g., network access flags).

A tool entry has the following shape:

```yaml
tools:
  - name: read_repository
    description: Read files from an authorized repository.
    permissions:
      - read
    requires_approval: false
```

- `permissions`: List of permission tags (e.g., `read`, `write`, `execute`). These are *requests*.
- `requires_approval`: If `true`, the tool call must be approved by a human or policy before execution. Default `false`.

---

## 5. Hook events and handler naming

Hooks are declarative events that the platform triggers at specific lifecycle points. Each hook declares an `event` and a `handler` reference. Handler naming follows the pattern `hooks.<event_name>`.

Supported lifecycle hook events:

| Event | Description |
|---|---|
| `before_execution` | Fired before the agent starts its main work. |
| `after_execution` | Fired after the agent completes its main work. |
| `before_tool_call` | Fired before any tool invocation. |
| `after_tool_call` | Fired after any tool invocation. |
| `before_publish` | Fired before an artifact is published. |
| `on_error` | Fired when the agent execution encounters a recoverable error. |

Hook declaration example:

```yaml
hooks:
  - event: before_execution
    handler: hooks.before_execution

  - event: after_execution
    handler: hooks.after_execution
```

The platform resolves the handler at load time; mismatched handler names or missing implementations result in a validation error at definition publish time.

---

## 6. Execution limits

Agents may declare execution constraints that the platform enforces:

| Limit | Field | Description |
|---|---|---|
| Timeout | `execution.timeout_seconds` | Maximum wall-clock time for a single execution run. Defaults apply per execution engine. |
| Max retries | `execution.max_retries` | Number of automatic retry attempts on failure. |
| Human approval | `execution.requires_human_approval` | If `true`, the platform pauses execution awaiting human sign-off. |

Example:

```yaml
execution:
  timeout_seconds: 600
  max_retries: 1
  requires_human_approval: false
```

---

## 7. Security declaration

Agents declare their security posture. These are *defaults*; the platform may further restrict based on tenant policy.

| Field | Description |
|---|---|
| `security.network_access` | If `false`, outbound network access is blocked. Default `false`. |
| `security.allowed_domains` | Whitelist of domains permissible when network access is enabled. Empty array means no domains allowed. |
| `security.allow_sensitive_data` | If `false`, the agent must not knowingly access or exfiltrate PII or secrets. Default `false`. |

Example:

```yaml
security:
  network_access: false
  allowed_domains: []
  allow_sensitive_data: false
```

---

## 8. Validation warnings versus runtime authorization

| Category | When it applies | What happens |
|---|---|---|
| **Validation warning** | Detected at definition load/publish time (e.g., missing required fields, unknown capability names, handler mismatch). | The definition may be saved as a draft, but publication is blocked until warnings are resolved. |
| **Runtime authorization** | Checked at execution time (e.g., tool permission intersection, network access enforcement, sandbox escape attempts). | If the effective permissions do not include the requested capability, the execution is rejected or sandboxed, regardless of whether the definition passed validation. |

In short: **validation** catches structural errors; **runtime authorization** enforces security and policy boundaries.

---

## 9. Definition immutability and future version registration

- **Immutability**: Once an agent definition is published, its `schema_version`, `name`, `slug`, and `version` fields become immutable. The package file on disk is not modified; instead, a new version (e.g., `1.1.0`) is published as a new entry in the agent registry.
- **Future version registration**: When the schema evolves (e.g., new required fields, additional capability types), a new schema version (e.g., `2.0`) is registered in the platform registry. Agents declared under the old schema continue to load in read-only mode; new agents must target the current schema version. Migration tools may provide automated upgrades, but cross-version compatibility is not guaranteed without explicit migration steps.

---

## Example

A short example agent definition:

```yaml
schema_version: "1.0"
name: Code Review Agent
slug: code-review
description: >
  Reviews application code for correctness, maintainability,
  security issues, and coding standards.

version: "1.0.0"
owner_team: application-engineering

capabilities:
  - code_analysis
  - code_review

tools:
  - name: read_repository
    description: Read files from an authorized repository.
    permissions:
      - read

  - name: publish_review
    description: Publish review findings as an execution artifact.
    permissions:
      - write
    requires_approval: false

hooks:
  - event: before_execution
    handler: hooks.before_execution

  - event: after_execution
    handler: hooks.after_execution

execution:
  timeout_seconds: 600
  max_retries: 1
  requires_human_approval: false

security:
  network_access: false
  allowed_domains: []
  allow_sensitive_data: false
```

See the full example at: `environments/examples/agents/code-review/agent.yaml`