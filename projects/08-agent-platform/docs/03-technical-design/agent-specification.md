# Agent Specification — Agent Platform V0

## 1. Purpose

AgentSpec is a declarative, versioned description of an agent's identity and requested capabilities. It is input to the platform, not an authorization policy.

## 2. V0 requirements

- YAML input.
- Strict schema validation.
- Unknown fields rejected unless explicitly versioned as extensions.
- Stable schema version.
- Server-computed canonical digest.
- Immutable registered revisions.
- Owner and tenant association resolved by platform.
- Requested tools checked against platform policy.
- Kill switch enforced independently of the file.

## 3. Illustrative shape

```yaml
apiVersion: agent-platform/v1
kind: Agent
metadata:
  name: agent-dev
  description: Governed development assistance agent
spec:
  capabilities:
    - submit_patch
    - inspect_execution
  tools:
    - patch.submit
    - execution.get
  requested_permissions:
    - repository.read
    - patch.propose
```

This is illustrative, not the final normative schema. Exact fields, enums, validation and compatibility rules must be finalized in MVP1-07.

## 4. Authority rules

- AgentSpec cannot assign users or tenant membership.
- AgentSpec cannot grant itself effective permissions.
- AgentSpec cannot disable guardrails, approval requirements or audit.
- Platform policy determines effective permissions.
- A revision's content and digest cannot change after registration.

## 5. Digest

Canonicalize validated semantic content using a documented deterministic serialization, then compute a cryptographic digest. Record canonicalization and digest algorithm versions.

## 6. Lifecycle

Candidate lifecycle: `DRAFT`, `VALIDATED`, `PUBLISHED`, `DISABLED`, `ARCHIVED`. Exact transition rules and role requirements must be finalized with the Registry domain design.

## 7. Validation

Test malformed YAML, unknown fields, invalid identifiers, duplicate tools, unsupported schema versions, permission escalation attempts and digest stability.
