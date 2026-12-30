# Agent Domain Model — MVP1-02

## Aggregate

`Agent` is the aggregate root for the initial Agent Registry domain.

It carries `AgentId`, `TenantId`, owner subject, validated `AgentName` and
`AgentDescription`, lifecycle status, and UTC timestamps.

## Lifecycle

```text
DRAFT ──publish──> PUBLISHED
  │                    │
  └────archive─────────┘
           │
           v
        ARCHIVED
```

`ARCHIVED` is terminal in this increment. There is no unpublish or restore operation.

## Invariants

- Name is trimmed, non-empty, and at most 100 characters.
- Description is trimmed and at most 2,000 characters.
- Owner identifier is non-empty.
- New agents always start in `DRAFT`.
- Only a `DRAFT` agent can be published.
- `DRAFT` and `PUBLISHED` agents can be archived.
- An archived agent cannot be published or archived again.
- Tenant ownership must come from trusted server-side identity context, never directly
  from an untrusted request body or MCP argument.

## Layering

- `domain`: entities, value objects, enums, and business exceptions.
- `application`: use cases and outbound ports (Protocols).
- `infrastructure`: future persistence and external-system adapters.

The domain package must not import FastAPI, Pydantic, SQLAlchemy, HTTP clients, or
application/infrastructure packages.

## Deliberate limitations

This is the first domain slice, not the complete AgentSpec schema. Immutable AgentSpec
revisions, canonical serialization, digest calculation, permissions, hooks, policy
bindings, and publication governance are deferred to later increments.
