# Enterprise Agent Platform — Local Demo

A small, runnable demonstration of governed agent discovery, invocation and
execution traceability.

## Architecture

`VS Code / MCP → MCP Gateway → Platform API → Policy + Standards → Agent → SQLite Audit`

- Platform API: FastAPI modular monolith.
- MCP Gateway: FastMCP adapter over HTTP.
- Agent: independent Python subprocess using JSON stdin/stdout.
- Standards: YAML.
- Audit: SQLite.
- No external LLM, Azure service, PostgreSQL, broker or Kubernetes is required.

## Requirements

- Linux
- Python 3.12
- `uv`

Install uv if required:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Restart your shell or load the uv environment, then from the repository root:

```bash
uv python install 3.12
uv sync --all-packages --all-groups
```

## Run the API

```bash
uv run --package platform-api uvicorn agent_platform.entrypoints.api.main:app \
  --app-dir apps/platform-api/src --host 127.0.0.1 --port 8000 --reload
```

Check it:

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/agents
```

## Run the demo

Keep the API running in one terminal. In a second terminal:

```bash
uv run --package platform-api python scripts/demo.py
```

The bad sample should produce `SEC-001` and `QUAL-001` findings. The fixed
sample should produce no findings.

## Run tests and lint

```bash
uv run pytest
uv run ruff check .
```

## VS Code MCP

1. Open this repository folder in VS Code.
2. Ensure the Platform API is running on `127.0.0.1:8000`.
3. The repository includes `.vscode/mcp.json`.
4. Start or refresh the `enterprise-agent-platform` MCP server from VS Code.
5. In Copilot Chat Agent mode, ask to list agents, invoke `code-review-agent`
   with source code, or retrieve an execution by ID.

The MCP server communicates over stdio. Do not add debug prints to stdout in
the MCP process; stdout is reserved for the MCP protocol.

## API

- `GET /health`
- `GET /agents`
- `POST /executions`
- `GET /executions/{execution_id}`

Example invocation:

```bash
curl -X POST http://127.0.0.1:8000/executions \
  -H 'Content-Type: application/json' \
  -d '{"agent":"code-review-agent","code":"API_KEY = \\"demo\\""}'
```

## Configuration

- `AGENT_PLATFORM_ROOT`: repository root override.
- `AGENT_CATALOG_PATH`: agent catalog JSON override.
- `AGENT_STANDARDS_PATH`: standards YAML override.
- `AGENT_DB_PATH`: SQLite database path override.
- `DEMO_DB`: legacy alias for `AGENT_DB_PATH`.
- `PLATFORM_API`: API base URL used by the MCP Gateway.

## Governance behavior in this demo

- Only the demo identity `demo-developer` is authorized.
- The agent must request `source.read`.
- Mandatory standards cannot be disabled.
- `QUAL-001` is optional and can be disabled.
- Agent entrypoints must resolve inside the registered `agents/` directory.

## Limitations

This demo does not implement OAuth/OIDC, delegated user identity, tenant
isolation, strong process/container isolation, GitHub access control, a
durable distributed queue, a portal, secrets management or production-grade
security scanning. The subprocess runner is for trusted local demo code only.
Do not expose it as a production execution service.
