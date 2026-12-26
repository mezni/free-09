# Agent Platform

Enterprise platform for discovering, invoking, governing,
and observing shared enterprise agents.

## Architecture

The platform provides:

- Agent registry and discovery
- Agent execution management
- Policy and permission enforcement
- MCP integration for developer tools
- Execution history and observability
- Web portal for platform management

Agents are independently developed and executed.
The platform manages their lifecycle and invocation.

## Technology Stack

- Python 3.12+
- uv
- FastAPI
- PostgreSQL
- MCP
- React
- TypeScript
- Vite
- Docker

## Development

Install dependencies:

```bash
uv sync
