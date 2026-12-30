# ADR-004 — Modular Monolith and Clean Architecture

**Status:** Accepted for V0

## Context

V0 needs clear domain boundaries without the operational complexity of multiple network services for every business capability.

## Decision

Implement Registry, Policy, Execution and Audit as modules in one Control Plane deployable, each with domain, application and infrastructure layers. HTTP and MCP gateways are inbound adapters within the Control Plane. Runner and Signer remain separate processes because they have distinct security boundaries.

## Consequences

- No separate MCP Gateway service in V0.
- Cross-context dependencies use explicit application contracts.
- Contexts do not import one another's infrastructure.
- Runner and Signer communicate through narrow versioned contracts.
