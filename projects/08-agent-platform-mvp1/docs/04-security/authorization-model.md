# Authorization Model

## Purpose

The authorization layer controls access to tenant- and team-scoped
platform resources.

## Identity resolution

The identity provider resolves a trusted subject into an IdentityContext.

The IdentityContext contains:
- User identity
- Tenant identity
- Team memberships
- Roles
- Resolved permissions
- Identity issuer and audience

The local identity provider is for development and demonstration only.
It does not authenticate users.

## Actor context

ActorContext is created from a resolved IdentityContext.

It contains:
- Stable platform user UUID
- Stable platform tenant UUID
- Subject
- Team memberships
- Team-scoped permissions

Tenant and user identity are never accepted from registry commands.

The requested team identifier is validated against the actor's memberships.

## Authorization rules

- Deny by default.
- Permissions are evaluated within team scope.
- Membership alone does not grant permission.
- Tenant scope comes from ActorContext.
- An inaccessible agent is returned as not found.
- Platform administration permissions are explicitly granted.
- No implicit permission inheritance is assumed.

## Initial registry permissions

| Permission | Purpose |
|---|---|
| agent:read | Read agents and versions |
| agent:register | Register an agent |
| agent:version:create | Create a new agent version |
| agent:status:change | Enable or disable an agent |
| agent:archive | Archive an agent |

## Identifier mapping

The local demo uses UUIDv5 to map string identifiers to stable domain UUIDs.

This is a transitional mapping strategy, not a substitute for persistent
tenant, user, and team records.

The UUID namespace must remain stable across deployments using this strategy.

## Security boundaries

Application-level authorization does not replace:
- Authentication and OIDC token validation
- Database row-level security
- Workload identity
- Integration credential isolation
- Execution sandbox isolation

These controls are implemented in subsequent increments.
