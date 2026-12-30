# Agent Platform Documentation

**Documentation baseline:** 1.0.0  
**Product:** Agent Platform  
**Status:** Draft structure

This directory is the single entry point for Agent Platform documentation.

## Documentation domains

| Directory | Purpose |
|---|---|
| `01-overview/` | Product vision, scope, personas and use cases |
| `02-architecture/` | Architecture principles, components and interactions |
| `03-requirements/` | Functional and non-functional requirements |
| `04-security/` | Security architecture and controls |
| `05-data/` | Domain and database models |
| `06-api-and-contracts/` | REST, MCP, event and integration contracts |
| `07-agent-platform/` | Agent definitions, lifecycle, runtime and orchestration |
| `08-integrations/` | External systems, connectors and publishers |
| `09-frontend-and-ux/` | Portal experience and design system |
| `10-infrastructure-and-operations/` | Infrastructure, configuration and operations |
| `11-testing-and-quality/` | Testing strategy and quality gates |
| `12-build-and-delivery/` | MVP roadmap and delivery conventions |
| `13-client-environments/` | Client-specific simulated environments |
| `14-adr/` | Architecture Decision Records |
| `15-runbooks/` | Setup, operation, troubleshooting and demos |

## Document conventions

- New documents start at version `1.0.0`.
- `1.x.0` represents approved substantive evolution; `1.0.x` represents corrections.
- Initial status is `Draft`. Version `1.0.0` does not imply approval.
- Use the metadata header template in `DOCUMENT-TEMPLATE.md`.
- Keep one authoritative location for each subject. Link to related documents rather than duplicating their content.
- Record material architecture decisions in `14-adr/`.
- Update `12-build-and-delivery/` when scope, sequencing or acceptance gates change.

## Status values

- `Draft`
- `In Review`
- `Accepted`
- `Superseded`

## Baseline and migration note

This ZIP provides the agreed directory structure, document inventory, metadata conventions and starter templates. Existing product, architecture and build-plan content should be migrated into the corresponding documents and reviewed before being marked `Accepted`.
