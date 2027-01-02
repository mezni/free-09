# Architecture — initial foundation

## Runtime components

- **Portal**: React/TypeScript single-page application. It calls the API and renders team membership and resource scopes.
- **API**: FastAPI application. `main.py` composes the app and routers. The Teams module owns its schemas, service, repository, and HTTP routes.
- **Configuration**: `config/teams.json` is the MVP source of truth for user-to-team assignments and team resource scopes.

## Teams request flow

`Portal → GET /api/v1/teams → Teams router → TeamsService → TeamsConfigRepository → config/teams.json`

`GET /api/v1/teams/{team_id}` returns a team with its derived member list. Unknown team IDs return HTTP 404.

## Current limitations

This first increment is a local development foundation, not a production security implementation. The sample usernames and roles are configuration data only. Requests are not authenticated, and the API does not yet authorize callers against the team mapping. Do not expose this service to untrusted networks until identity, authorization, secret management, and deployment hardening are implemented.


## Knowledge domains

Knowledge metadata is stored in `knowledge/<knowledge-id>/knowledge.json`. The initial domains are `common`, `app`, and `bi`. Manifests declare filesystem source paths, accepted document formats, and future chunking parameters. The API registry is read-only in this increment. Team assignments are derived from `config/teams.json`; agent declarations are derived from each `agents/*/agent.json`. This is descriptive metadata only and does not enforce runtime access control.
