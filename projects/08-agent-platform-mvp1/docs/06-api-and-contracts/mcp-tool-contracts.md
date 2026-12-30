# MCP Tool Contracts

## Overview

This document describes the Machine-Readable Contract (MRC) tools available in the agent platform. These tools provide programmatic access to agent management and execution operations.

## Security Rules

- **Tenant identity** comes from the authenticated context.
- **User identity** comes from the authenticated context.
- **Team access** is checked by the application authorization service.
- **Clients cannot provide permissions** or impersonate another user.
- **Agent definitions and tool descriptions are not authorization policies**.
- **Task input must be validated** and treated as untrusted content.
- **Authentication is a mandatory part of the next stage.** FastAPI's ordinary dependencies do not automatically protect MCP tools; the MCP authentication mechanism must be configured explicitly.

## Tool Definitions

### `list_agents`

**Input:**
- `team_id` (optional) - Filter agents by team

**Output:**
- Authorized agent summaries limited by the viewer's team and tenant membership

**Security:**
- Returns only agents the caller is authorized to view
- Tenant and team scoping applied based on authenticated user

---

### `get_agent`

**Input:**
- `agent_id` (required) - The unique identifier of the agent

**Output:**
- Full agent details including configuration, status, and metadata

**Security:**
- Caller must have appropriate read access to the agent's tenant and team
- Agent definition details are not authorization policies

---

### `invoke_agent`

**Input:**
- `agent_id` (required) - The unique identifier of the agent
- `agent_version_id` (required) - The version of the agent to invoke
- `task` (required) - The task description for the agent to execute

**Output:**
- Execution ID and initial status (queued)

**Security:**
- Caller must have `execution:create` permission
- Task input is validated and treated as untrusted content
- User identity is derived from authenticated context
- Tenant and team scoping applied

---

### `get_execution`

**Input:**
- `execution_id` (required) - The unique identifier of the execution

**Output:**
- Execution details including status, timestamps, and results

**Security:**
- Caller must have `execution:read` permission for the execution's tenant and team
- Inaccessible executions return appropriate error responses

---
Authentication is a mandatory part of the next stage. The MCP authentication mechanism must be configured explicitly; FastAPI's ordinary dependencies do not automatically protect these tools.