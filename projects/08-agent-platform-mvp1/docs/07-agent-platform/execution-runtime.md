# Execution Runtime

## Responsibilities

- **Runtime orchestration and lifecycle transitions**: Managing the state machine of executions from creation through completion (succeeded, failed, cancelled).
- **Execution context fields**: Tracking `tenant_id`, `team_id`, `agent_id`, `agent_version_id`, `requested_by`, `status`, `created_at`, `started_at`, `completed_at`, and `failure_reason`.
- **Execution engine interface**: Defining the contract for what an execution engine must implement (create, get, list, update, status transitions).
- **Deterministic engine as a development implementation**: An in-memory repository that persists status transitions for testing and development, without durable queue recovery.
- **Tenant-scoped execution lookup**: All repository operations scope executions by `tenant_id`, ensuring isolation between tenants.
- **Persistence of terminal states**: `succeeded`, `failed`, and `cancelled` states are persisted and serve as terminal states that no longer transition.
- **Current limitations**:
  - No durable queue recovery (in-memory only, data lost on restart)
  - No sandbox (execution environment not provided)
  - No Copilot SDK integration
  - No automatic retry policy
  - No distributed tracing or correlation IDs beyond `requested_by`
  - In-memory queue and deterministic engine are development-only patterns;
    production uses a separate worker service with a durable/shared queue

## Protocol

The `ExecutionRepository` protocol defines the contract:

```python
class ExecutionRepository(Protocol):
    def add(self, execution: Execution) -> None: ...
    def get_by_id(self, tenant_id: UUID, execution_id: UUID) -> Execution | None: ...
    def list_by_scope(self, tenant_id: UUID, team_ids: frozenset[UUID]) -> list[Execution]: ...
    def update(self, execution: Execution) -> None: ...
```

## In-Memory Implementation

`InMemoryExecutionRepository` persists executions in a dictionary with `RLock` for thread safety. Key behaviors:

- `add`: Raises `ValueError` if execution already exists
- `get_by_id`: Scopes by both `tenant_id` and `execution_id`
- `list_by_scope`: Filters by `tenant_id` and `team_ids`
- `update`: 
  - Raises `ValueError` if execution does not exist
  - Raises `ValueError` if `tenant_id` is being changed
  - Atomically replaces the execution in the dictionary

## PostgreSQL Implementation

`PostgresExecutionRepository` uses the existing `ExecutionModel` ORM and session factory:

- `update`: Finds the row by both `execution.id` and `execution.tenant_id`, then updates `status`, `started_at`, `completed_at`, and `failure_reason`
- Raises `ValueError` if the execution does not exist
- Commits the transaction

Uses the same `_to_domain` and `_ensure_*` helper methods already defined in the repository.

## Implementation Notes

1. **In-memory repository attribute**: The `update()` implementation uses `_executions` (the actual dictionary name defined in `InMemoryExecutionRepository`).

2. **PostgreSQL repository**: Implement `update()` using the existing `ExecutionModel` ORM model and session factory. Do not replace the repository or change the existing API persistence wiring.

3. The runtime should remain independent of FastAPI, PostgreSQL-specific models, and Copilot SDK.

4. The `update` method on the protocol was added to support persisting status transitions, which is essential for the execution lifecycle (start → running → succeeded/failed/cancelled).

## Field Mapping (ORM → Domain)

| Model Field       | Domain Field         |
|-------------------|----------------------|
| `id`              | `execution.id`       |
| `tenant_id`       | `execution.tenant_id`|
| `team_id`         | `execution.team_id`  |
| `agent_id`        | `execution.agent_id` |
| `agent_version_id`| `execution.agent_version_id` |
| `requested_by`    | `execution.requested_by` |
| `status` (int)    | `ExecutionStatus(model.status)` |
| `created_at`      | `execution.created_at` |
| `started_at`      | `execution.started_at` |
| `completed_at`    | `execution.completed_at` |
| `failure_reason`  | `execution.failure_reason` |