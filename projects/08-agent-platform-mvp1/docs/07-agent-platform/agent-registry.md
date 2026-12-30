---
title: Agent Registry
document_id: 07-003
version: 1.0.0
status: Draft
owner: Platform Team
created: 2026-12-28
last_updated: 2026-12-28
---

# Agent Registry

## 1. Purpose

The agent registry is the authoritative source of truth for agent identity, ownership, and lifecycle status within the platform. It provides a centralized point of coordination for agent publication, lookup, and version management. The registry does not execute agents; it only manages their metadata and registration state.

## 2. Scope

This document covers:

- Agent identity and ownership models.
- Tenant and team scoping mechanisms.
- Slug uniqueness constraints.
- Immutable version registration and definition hashing.
- Lifecycle operations (register, version, status change, archive).
- The repository abstraction layer and its implementations.
- Security and operational constraints, including the limitations of the in-memory persistence layer.

Explicitly out of scope:

- Runtime execution of agent code.
- Tool permission enforcement (handled by the platform security layer).
- Hook execution semantics (covered in the agent definition contract).
- Cross-process coordination beyond the registry's direct scope.

## 3. Responsibilities

The registry is responsible for the following:

| Responsibility | Description |
|---|---|
| **Identity management** | Assigns globally unique agent IDs (`UUIDv4`) and enforces slug uniqueness per tenant. |
| **Ownership tracking** | Records `owner_id` (user) and `owner_team` (team) for every agent and its versions. |
| **Tenant isolation** | Ensures agents, versions, and listings are scoped to the invoking tenant. Cross-tenant access is denied by default. |
| **Version lifecycle** | Supports initial registration and subsequent version bumps. Published versions are immutable; only new versions may be added. |
| **Definition integrity** | Computes and stores a SHA-256 hash of the agent definition YAML at registration time. Used for change detection and provenance. |
| **Lifecycle operations** | Enables status transitions: `ACTIVE` → `DISABLED` → `ARCHIVED`. Prevents disabling an archived agent. |
| **Query support** | Provides queries for retrieving a single agent, listing agents by tenant/team, and listing all versions of a given agent. |

## 4. Agent identity and ownership

Every agent in the registry has the following identity fields:

- `id` (`UUIDv4`) – System-assigned unique identifier.
- `tenant_id` (`UUIDv4`) – The tenant that owns the agent. Isolation is enforced at the query level.
- `team_id` (`UUIDv4`) – The team within the tenant that owns the agent.
- `owner_id` (`UUIDv4`) – The individual user who submitted the registration.
- `owner_team` (`string`) – The team name string as declared in the agent definition YAML.

The combination of (`tenant_id`, `slug`) must be unique. No two agents across a tenant may share the same slug.

## 5. Tenant/team scope

- **Tenant scope**: All registry queries are scoped by `tenant_id`. An agent registered under tenant A is invisible to tenant B. This is enforced both at the query layer and in the underlying repository.
- **Team scope**: Within a tenant, agents may be further scoped by `team_id`. The `ListAgentsQuery` accepts an optional `team_id` filter. When provided, only agents belonging to that team are returned.

Example query patterns:

```python
# List all agents in the tenant
registry.list(ListAgentsQuery(tenant_id))

# List agents in the tenant belonging to a specific team
registry.list(ListAgentsQuery(tenant_id, team_id))

# List agents in the tenant (team-agnostic)
registry.list(ListAgentsQuery(tenant_id, uuid4()))  # returns empty list
```

## 6. Slug uniqueness per tenant

The agent `slug` is a machine-readable identifier that must match the pattern `[a-z0-9]+(?:-[a-z0-9]+)*` (lowercase letters, numbers, hyphens). The registry enforces that within a given `tenant_id`, no two agents may share the same slug.

Attempting to register an agent with a slug that already exists in the tenant raises `AgentAlreadyExistsError`. This check applies at registration time and at each version bump.

## 7. Immutable version registration

- An agent is initially registered with a first version (e.g., `"1.0.0"`). This creates the first `AgentVersion` entry.
- Subsequent version bumps (e.g., `"1.1.0"`, `"2.0.0"`) add new `AgentVersion` entries but do not modify the existing version.
- Published versions are **immutable**: the `version`, `definition_hash`, and `definition_path` of a version cannot be altered after creation.
- If a new version with the same semantic version string is attempted, the registry raises `AgentVersionAlreadyExistsError`.

The version chain for an agent is retrieved via `get_versions(agent_id)`, which returns versions in registration order (oldest first).

## 8. Definition hash

At registration (and version bump), the registry computes a SHA-256 hash of the raw YAML content of the agent definition file. This hash is stored alongside the version record and serves the following purposes:

- **Provenance**: Verifies that the definition has not been tampered with since registration.
- **Change detection**: Allows the platform to detect when a new version has different content from a prior one.
- **Integrity**: Ensures that the agent's declared capabilities and tools match the stored version.

The hash is a 64-character hexadecimal string (`[a-fA-F0-9]{64}`). It is computed as:

```python
import hashlib

content = Path(definition_path).read_bytes()
definition_hash = hashlib.sha256(content).hexdigest()
```

## 9. Lifecycle operations

The registry supports the following lifecycle operations through the `AgentRegistryService`:

| Operation | Command | Effect |
|---|---|---|
| **Register** | `RegisterAgentCommand` | Creates a new agent with version `"1.0.0"`. Fails if slug already exists in the tenant. |
| **Register version** | `RegisterAgentVersionCommand` | Adds a new version to an existing agent. The slug must match the already-registered agent. Fails if the version string already exists. |
| **Change status** | `ChangeAgentStatusCommand` | Transitions an agent among `ACTIVE`, `DISABLED`, and `ARCHIVED`. Cannot disable an archived agent. |
| **Get** | `GetAgentQuery` | Retrieves a single agent by (`tenant_id`, `agent_id`). Raises `AgentNotFoundError` if not found. |
| **List** | `ListAgentsQuery` | Returns agents scoped by tenant and optionally team. |
| **List versions** | `ListAgentVersionsQuery` | Returns all version records for a given agent. |

## 10. Identity-to-application connection

Every registry operation requires a trusted `ActorContext`. The application layer derives the context from a resolved identity:

```python
from agent_platform.identity.service import IdentityService
from agent_platform.authorization.context import ActorContext

identity_service = IdentityService()
identity = identity_service.resolve_identity(authenticated_subject)
actor = ActorContext.from_identity(identity)

# actor.tenant_id  → used as the tenant scope for the registry query
# actor.user_id    → stored as the agent owner_id
# actor.teams      → used for permission checks before allowing the operation

agent = registry.register(
    actor,
    RegisterAgentCommand(
        team_id=stable_id("team", "app"),
        definition_path="environments/examples/agents/code-review/agent.yaml",
    ),
)
```

- `authenticated_subject` must come from a trusted authentication boundary (e.g., OIDC, JWT). **Do not** accept an arbitrary subject from an HTTP request body or query parameter.
- `stable_id("team", "app")` represents a team identifier selected by the caller. The authorization service still checks membership and permissions before allowing the registry operation.
- The HTTP authentication dependency and OIDC validation will be integrated in a later step; this example is the application-layer contract.

## 11. Repository abstraction

The registry depends on a `AgentRepository` protocol that abstracts the persistence layer. The protocol defines the following methods:

```python
class AgentRepository(Protocol):
    def add(self, agent: Agent) -> None: ...
    def get_by_id(self, tenant_id: UUID, agent_id: UUID) -> Agent | None: ...
    def get_by_slug(self, tenant_id: UUID, slug: str) -> Agent | None: ...
    def list_by_scope(
        self,
        tenant_id: UUID,
        team_id: UUID | None = None,
    ) -> list[Agent]: ...
    def add_version(self, version: AgentVersion) -> None: ...
    def get_versions(self, agent_id: UUID) -> list[AgentVersion]: ...
    def get_version(
        self,
        agent_id: UUID,
        version_id: UUID,
    ) -> AgentVersion | None: ...
```

This abstraction allows the same service code to work with different persistence implementations (in-memory, PostgreSQL, etc.) without code changes.

## 12. In-memory persistence limitation

The platform currently provides an **in-memory implementation** of `AgentRepository` for MVP development and testing. This implementation:

- Stores agents and versions in Python process memory only.
- Does **not** persist data across process restarts; all registry state is lost when the process exits.
- Does **not** provide cross-process coordination; multiple independent processes each have their own isolated in-memory state.
- Is suitable for unit and integration tests, as well as early development prototyping.

**Important**: The in-memory registry is **temporary**. It does not provide durable storage and should not be used in production where agent identity, version history, and lifecycle state must survive process restarts and be shared across service instances.

## 13. Planned PostgreSQL implementation

A production-ready PostgreSQL-backed `AgentRepository` is planned for MVP 2. The implementation will:

- Store agent metadata, version records, and definition hashes in PostgreSQL tables.
- Provide true durability: agent state survives process restarts.
- Enable cross-process coordination: all service instances share the same registry data.
- Support the same protocol interface, ensuring zero code changes to `AgentRegistryService`.
- Add indexing on (`tenant_id`, `slug`) for fast uniqueness checks and lookups.
- Retain the same query API (`ListAgentsQuery`, `GetAgentQuery`, `ListAgentVersionsQuery`) unchanged.

The PostgreSQL schema will include tables for `agents`, `agent_versions`, and supporting indexes. Migration scripts and type definitions will be provided as part of the MVP 2 roadmap.

## 14. Acceptance criteria

- [ ] Registry enforces (`tenant_id`, `slug`) uniqueness.
- [ ] Registry computes and stores a SHA-256 definition hash at registration.
- [ ] Registry supports `ACTIVE` → `DISABLED` → `ARCHIVED` status transitions.
- [ ] Registry prevents disabling an archived agent.
- [ ] Tenant isolation is enforced: agents of one tenant are invisible to others.
- [ ] Team scoping works via `ListAgentsQuery(tenant_id, team_id)`.
- [ ] Immutable version registration: new versions are added without modifying prior ones.
- [ ] In-memory repository is used for tests and MVP 1; PostgreSQL implementation is planned for MVP 2.
- [ ] All operations raise appropriate domain errors (`AgentAlreadyExistsError`, `AgentNotFoundError`, `AgentVersionAlreadyExistsError`, `InvalidAgentError`).