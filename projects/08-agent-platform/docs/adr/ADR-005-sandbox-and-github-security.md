# ADR-005 — Sandbox Isolation and GitHub Security

**Status:** Accepted for V0

## Context

Patch content and repository code are untrusted. GitHub credentials and host access must not be exposed to test workloads.

## Decision

A separate Runner alone accesses Docker socket and launches fixed, constrained sandbox jobs. Sandbox has no network or secrets. GitHub App uses short-lived tokens and least privilege. Publication targets only `agent/<run_id>` with no force push and protected base branches.

## Consequences

- Caller cannot choose arbitrary image, command, mount or Docker flags.
- Sandbox cannot access DB, GitHub or platform storage.
- Repository rulesets must constrain App branch access.
- Untrusted CI receives no sensitive secrets and no cloud OIDC trust.
