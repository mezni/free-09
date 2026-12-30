# agent-platform — Pre-Development Documentation Baseline

| Field | Value |
|---|---|
| Baseline | 1.0.0 |
| Status | Draft — review required |
| Date | 2026-12-28 |

This archive contains the **15 essential documents populated with substantive baseline content** for starting `agent-platform`. It is not the 182-file documentation skeleton and is not merely a set of empty templates.

## Included documents

1. Product vision
2. Product scope
3. Personas
4. Use cases
5. Architecture overview
6. Execution lifecycle
7. Multi-tenancy
8. Security overview
9. Identity and access management
10. Database design
11. MCP contracts
12. Agent definition specification
13. Execution Runtime
14. Integration architecture
15. Build plan

## How to use this baseline

1. Review the product and scope documents.
2. Review architecture, security, database, and integration decisions together.
3. Resolve open technical validations before the relevant implementation step.
4. Mark documents `Accepted` only after explicit review.
5. Keep detailed MVP specifications and implementation records in their designated documentation folders.

## Important qualifications

- This is a populated baseline, not a claim that every design is production-validated.
- The agent manifest is illustrative; its schema must be finalized and validated in implementation.
- GitHub Copilot SDK authentication/licensing and production sandbox capabilities require proof-of-concept validation.
- The local insurance environment must use synthetic data and non-production credentials.
- All documents are version `1.0.0`, status `Draft`; version `1.0.0` does not imply approval.

## Document map

See each Markdown file's metadata header for its ID, version, status, and owner.


---

## 7. Update the root README

Add an MVP1 development section to `README.md`:

```markdown
## MVP1 — Agent Platform Development

The Agent Platform backend and frontend are developed independently of
the insurance-demo client environment.

### Start platform infrastructure

```bash
./scripts/platform/up.sh




Add this section without deleting the existing MVP0 instructions.

## 8. Final configuration and execution

### 8.1 Extend `.gitignore`

Append:

```gitignore
# Frontend
node_modules/
frontend/dist/
frontend/.vite/
coverage/

# Python tooling
.ruff_cache/
*.egg-info/

# Local build artifacts
dist/
build/
