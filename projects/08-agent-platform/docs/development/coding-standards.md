# Coding Standards — Agent Platform

## 1. General

- Prefer explicit, typed and readable code.
- Keep functions and modules cohesive.
- Avoid hidden global state.
- Use dependency injection at composition boundaries.
- Keep security-sensitive behavior explicit and auditable.

## 2. Python

- Use type annotations for public interfaces.
- Use immutable value objects where appropriate.
- Raise domain-specific exceptions for domain rule violations.
- Keep framework and SDK imports out of domain layers.
- Use `uv` for dependency management.
- Pin and lock dependencies reproducibly.

## 3. Clean Architecture

- Domain contains business rules only.
- Application contains use cases and ports.
- Infrastructure implements ports.
- Gateway translates external requests into application commands.
- Do not leak ORM models or framework request objects into domain.

## 4. Security

- Validate untrusted input at boundaries.
- Fail closed when mandatory security context is missing.
- Do not log secrets or credentials.
- Treat subprocess output, patch content and repository files as untrusted.
- Use constant-time comparison where secret/token comparison requires it.
- Avoid shell interpolation; use argument arrays and fixed commands.

## 5. Tests

- Name tests after observable behavior.
- Include negative and adversarial cases for security rules.
- Avoid mocking the behavior the test intends to verify.
- Use real PostgreSQL for RLS and transaction guarantees.

## 6. Documentation

Update contracts, architecture and ADRs when behavior or design decisions change. Examples must be clearly marked illustrative unless normative.
