# agent-platform

Initial monorepo foundation for the Agent Platform control plane. This increment initializes the FastAPI API and React portal, loads team/user assignments from `config/teams.json`, exposes read-only team endpoints, and displays the team directory in the portal.

## Included

- `apps/api`: FastAPI application and a `modules/teams` vertical slice (schemas, repository, service, router).
- `apps/portal`: React + TypeScript + Vite portal with the Teams screen.
- `config/teams.json`: file-backed users, roles, team repositories, agents, and knowledge scopes.
- API endpoints: `GET /health`, `GET /api/v1/teams`, `GET /api/v1/teams/{team_id}`.

## Prerequisites

- Python 3.11+
- `uv`
- Node.js 20+ and npm

## Run locally (Linux)

From the repository root:

```bash
# API dependencies and lock file
uv sync --all-packages --all-extras

# Start API (terminal 1)
cd apps/api
uv run uvicorn agent_platform.main:app --reload --app-dir src
```

In a second terminal, from the repository root:

```bash
cd apps/portal
npm install
npm run dev
```

Open http://localhost:5173. API docs: http://localhost:8000/docs.

## Verify

```bash
cd apps/api
uv run --extra dev pytest
```

## Team configuration

Edit `config/teams.json`. The API validates the JSON structure and checks that every user's team exists. Restart the API after changing the file. The current implementation is intentionally read-only; it does not yet implement identity-provider authentication, authorization enforcement, team editing, database persistence, or tenant isolation. The portal is a UI client, not a security boundary.

## Architecture notes

The Teams module follows a small clean vertical slice: router → service → repository → JSON configuration. HTTP concerns stay in the router; data loading and validation stay in the repository; team aggregation stays in the service. Later increments can replace the JSON repository with PostgreSQL without changing the API contract or portal API client.

## Agent registry (v0.2)

Each agent is declared by its own `agent.json` file:

```text
agents/
├── dev-agent/agent.json
├── review-agent/agent.json
└── bi-agent/agent.json
```

The manifest contains catalog metadata, owner team, capabilities, resource scopes, runtime, entrypoint reference, and execution limits. It does not contain executable code, prompts, credentials, or secrets. The `entrypoint` is descriptive metadata in this increment; the API does not import or execute it.

The API validates each manifest with Pydantic, requires the manifest `id` to match its directory name, rejects duplicate IDs, and checks that agent IDs referenced by `config/teams.json` exist. Team membership remains controlled by `config/teams.json`; an agent's `owner` is its owning team, not its access-control list.

New endpoints:

- `GET /api/v1/agents` — list registered agent manifests.
- `GET /api/v1/agents/{agent_id}` — get one agent manifest.
- `GET /api/v1/teams/{team_id}/agents` — list agents assigned to a team.

The portal's **Agents** page displays the catalog and manifest metadata. The **Teams** page continues to display the team-level agent assignments. These endpoints are currently read-only and do not implement authentication or authorization; do not expose this API beyond a trusted local development environment.

### Add an agent

1. Create `agents/<agent-id>/agent.json`.
2. Set `id` to exactly `<agent-id>` and use a semantic version such as `1.0.0`.
3. Add the agent ID to the appropriate team(s) in `config/teams.json`.
4. Restart the API and refresh the portal.

A manifest must follow the shape of the existing examples. Unknown fields are rejected to catch configuration mistakes early.


## Knowledge Registry (MVP1-03)

Knowledge domains are declared with one `knowledge.json` per directory under `knowledge/`. This increment includes `common`, `app`, and `bi`, a read-only registry API, and a portal page.

API endpoints:

- `GET /api/v1/knowledge`
- `GET /api/v1/knowledge/{knowledge_id}`

The registry validates manifest structure, safe relative source paths, and directory/manifest ID consistency. The API reports teams that list each domain in `config/teams.json`, agents that declare it in their manifest, and the number of supported documents found under declared source directories.

**Security and scope:** team associations are configuration metadata only in this increment. There is no authentication or runtime authorization enforcement yet. Document ingestion, chunking, embeddings, vector storage, and retrieval are not implemented. Do not treat this registry as an authorization boundary.

Place Markdown, text, or PDF source files in the source folders declared by each manifest.
