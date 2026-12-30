# MCP Server

## Purpose

The MCP Gateway exposes Agent Platform capabilities to MCP-compatible
clients such as VS Code.

It is an adapter over the application layer. It does not implement
business rules, authorization policies, or persistence.

## Server

Server name: `agent-platform`

Implementation:
- Official MCP Python SDK v2
- `MCPServer`
- Typed Python tool functions
- Pydantic v2 request and response contracts

## Tools

| Tool | Purpose | Status |
|---|---|---|
| `list_agents` | List accessible agents, optionally filtered by team | Implemented |
| `get_agent` | Retrieve an accessible agent | Implemented |
| `invoke_agent` | Submit a task for execution | Contract registered; implementation pending |
| `get_execution` | Retrieve an accessible execution | Implemented |

## Identity and authorization

Tool arguments must never contain:
- tenant ID
- user ID
- identity subject

The authenticated MCP request context is resolved into an `ActorContext`
through an injected actor resolver.

The application services remain responsible for authorization:
- `AgentRegistryService`
- `ExecutionService`

The gateway must not access repositories directly.

## Invocation limitation

`invoke_agent` is registered but intentionally unavailable.

The current Execution entity and persistence model do not store task input.
Execution submission must not discard the task.

Before enabling invocation, implement task persistence across:
- Execution domain entity
- Execution database model
- Database migration
- Execution repository implementations
- Execution API request and command
- MCP invocation handler

## Transports

The server factory is transport-independent.

The platform will support:
- STDIO
- Streamable HTTP

Authentication and transport configuration are implemented separately.
A server without a trusted actor resolver must not be exposed to clients.
