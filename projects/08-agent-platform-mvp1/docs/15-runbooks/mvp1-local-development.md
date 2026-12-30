# MVP1 — Local Development

**Project:** agent-platform  
**Increment:** MVP1-01 — Project Foundation  
**Version:** 0.1.0  
**Status:** Initial implementation

## 1. Overview

The local development environment contains:

- FastAPI backend.
- React and TypeScript frontend.
- PostgreSQL platform database.
- Docker Compose infrastructure.
- uv-managed Python workspace.
- pnpm-managed frontend workspace.

The platform infrastructure is isolated from the MVP0 insurance-demo environment.

## 2. Prerequisites

- Linux
- Python 3.12+
- uv
- Node.js 20+
- pnpm
- Docker Engine
- Docker Compose

## 3. Configuration

Create `.env` from `.env.example` if it does not exist.

Configure:

- PLATFORM_POSTGRES_DB
- PLATFORM_POSTGRES_USER
- PLATFORM_POSTGRES_PASSWORD
- PLATFORM_POSTGRES_PORT
- PLATFORM_DATABASE_URL

Never commit `.env`.

## 4. Install dependencies

From the repository root:

```bash
uv lock
uv sync
pnpm install

## 5. Running the backend

```bash
uv run uvicorn agent_platform.main:app --host 0.0.0.0 --port 8000
```

The backend is now running at `http://localhost:8000`.

### Development worker lifecycle

The application includes a development-only execution worker that processes
queued executions. It is started automatically on FastAPI startup and stopped
on shutdown.

- The worker pulls one message at a time from the in-memory queue,
  delegates to the `DeterministicExecutionEngine`, and persists the result.
- Poll interval is 1 second (configurable via `ExecutionWorkerRunner`).
- **Do not run multiple worker threads against the same in-memory queue** —
  this may cause race conditions.
- For production deployments, use a separate worker service with a durable
 /shared queue (e.g., RabbitMQ, SQS).

To verify the worker is running, check that executing an submission results in
the execution being processed (status transitions from `queued` to `succeeded`
or `failed`):

```bash
# 1. Submit an execution
curl -X POST http://localhost:8000/api/v1/executions \
  -H "Content-Type: application/json" 
  -H "X-Demo-Subject: local|alice" 
  -d '''{ 
    "agent_id": "<agent-uuid>",
    "agent_version_id": "<agent-version-uuid>"
  }'''

# 2. Check the execution status after a moment
curl http://localhost:8000/api/v1/executions/{execution_id} \
  -H "X-Demo-Subject: local|alice"
```

## 6. Running the frontend

```bash
cd frontend
pnpm run dev
```

The frontend is now running at `http://localhost:5173`.
```
