# Execution API

**Version:** 0.1.0  
**Status:** MVP1 implementation

## Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/executions` | Submit an execution |
| GET | `/api/v1/executions/{execution_id}` | Retrieve an execution |
| GET | `/api/v1/executions` | List executions |

## Development identity

The local development API accepts the `X-Demo-Subject` header.

Configured examples:

- `local|alice`
- `local|bob`
- `local|charlie`
- `local|diana`

The local identity provider resolves users and team permissions from the
insurance-demo YAML configuration.

This header is not authentication. It is disabled outside the development
environment. Production deployments must use a trusted OIDC authentication
adapter.

## Execution submission

Example:

    curl -X POST http://localhost:8000/api/v1/executions \
      -H "Content-Type: application/json" \
      -H "X-Demo-Subject: local|alice" \
      -d '{
        "agent_id": "<agent-uuid>",
        "agent_version_id": "<agent-version-uuid>"
      }'

A successful request returns HTTP 202 and an execution with status `queued`.

The execution creation process now publishes a queue message containing the
execution ID and tenant ID. This message can be consumed by the execution
runtime for processing.

HTTP 202 means the execution was persisted to the repository and the dispatch
message was published to the queue successfully.

HTTP 503 means the execution was persisted to the repository but the queue
dispatch failed. The response body includes the `execution_id` and `execution_status`
set to `queued`, allowing for manual recovery or redispatch.

Dispatch recovery is currently manual; a transactional outbox pattern is not
implemented. The execution remains in QUEUED status in the repository and can
be redispatched manually.

## Authorization

- `execution:create` is required to submit an execution.
- `execution:read` is required to retrieve or list executions.
- Access is scoped to the actor's tenant and team memberships.
- Inaccessible resources are returned as HTTP 404.
- The API does not accept tenant, team, requester or status fields from
  the execution request.

## Current limitations

- Execution storage is currently in-memory.
- Executions are not yet dispatched to a worker (development lifecycle only).
- No sandbox or AI execution engine is started.
- PostgreSQL persistence and runtime processing are addressed in subsequent
  implementation increments.
- The worker lifecycle (queue polling, runtime execution, shutdown) is
  configured via FastAPI startup/shutdown events and is not a production
  deployment pattern. For production, use a separate worker service with a
  durable/shared queue.

## Execution verification

### Via API

1. Submit a execution request (HTTP POST `/api/v1/executions`):
   ```bash
   curl -X POST http://localhost:8000/api/v1/executions \
     -H "Content-Type: application/json" \
     -H "X-Demo-Subject: local|alice" \
     -d '{
       "agent_id": "<agent-uuid>",
       "agent_version_id": "<agent-version-uuid>"
     }'
   ```
   A successful response returns HTTP 202 with an execution object whose
   `status` is `queued`.

2. Check the execution status:
   ```bash
   curl http://localhost:8000/api/v1/executions/{execution_id} \
     -H "X-Demo-Subject: local|alice"
   ```

### Via pytest

```python
def test_execution_lifecycle(service, execution_queue, execution_repository, create_command, actor):
    # Create execution - it is persisted and queued
    execution = service.create(actor, create_command)
    assert execution.status == ExecutionStatus.QUEUED
    assert execution_queue.pending_count == 1

    # Persistence verified before dispatch
    persisted = execution_repository.get_by_id(
        execution.tenant_id,
        execution.id,
    )
    assert persisted is not None
    assert execution_queue.pending_count == 1

    # Dispatch via queue
    delivery = execution_queue.receive(timeout_seconds=0.1)
    assert delivery is not None
    assert delivery.message.execution_id == execution.id
    assert delivery.message.tenant_id == execution.tenant_id
```
