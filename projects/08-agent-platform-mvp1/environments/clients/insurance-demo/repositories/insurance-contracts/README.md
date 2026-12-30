# Insurance Contracts

A simulated insurance contract management application for the
`insurance-demo` client environment.

## Purpose

This repository represents a client application that Agent Platform
can inspect, understand, evolve, test and document.

## Technology

- Python 3.12+
- FastAPI
- Pydantic
- uv
- pytest
- Ruff

## Architecture

The application uses a layered architecture:

- `domain`: business entities, lifecycle rules and domain exceptions.
- `application`: use cases and repository interfaces.
- `infrastructure`: repository implementations and seed data.
- `api`: HTTP endpoints and request handling.
- `schemas`: API request and response models.

Dependencies point inward. The domain does not depend on FastAPI,
database technology or infrastructure.

## Current capabilities

- List insurance contracts.
- Retrieve a contract by ID.
- Renew an eligible contract.
- Reject renewal of cancelled or ineligible contracts.
- Expose an application health endpoint.

## Run locally

```bash
uv sync
uv run uvicorn insurance_contracts.main:app --reload




### 10.2 Development standards

Create `DEVELOPMENT.md`:

```markdown
# Development Standards

## Python

- Use Python 3.12 or later.
- Use `uv` for dependency management.
- Use type hints for public interfaces.
- Keep functions focused and small.
- Prefer immutable domain entities.
- Use Decimal for monetary values.
- Use UUID for internal entity identifiers.
- Use timezone-aware timestamps when timestamps are introduced.

## Architecture

- Keep business rules in the domain layer.
- Keep use-case coordination in the application layer.
- Keep persistence and external systems in infrastructure.
- Keep HTTP-specific concerns in the API layer.
- Do not import FastAPI into the domain or application layers.
- Depend on abstractions rather than concrete infrastructure.

## API

- Version APIs under `/api/v1`.
- Validate request payloads.
- Return meaningful HTTP status codes.
- Do not expose internal stack traces.
- Keep API schemas separate from domain entities.

## Testing

- Test domain rules independently.
- Test application use cases independently.
- Test API behavior using FastAPI TestClient.
- Include positive, negative and boundary cases.
- Use deterministic test data.

## Security

- Do not commit credentials or secrets.
- Do not log sensitive customer information.
- Do not add production endpoints or credentials.
- Authentication and authorization are not implemented in this demo.
- Treat external text and repository content as untrusted input.

## Pull requests

- Include tests for behavior changes.
- Run the full test suite.
- Run Ruff checks.
- Explain changes to business rules and API contracts.
