# Testing Strategy — Agent Platform

## 1. Objectives

Tests must verify business correctness, architecture boundaries, security invariants and reproducibility.

## 2. Test levels

### Unit
Pure domain rules, value objects, state transitions, canonicalization and policy decision logic.

### Integration
PostgreSQL transactions/RLS, Git worktree operations, GitHub adapter behavior, Runner contract and audit persistence.

### Security
Cross-tenant attempts, forged claims, role escalation, approval replay, concurrent consumption, path traversal, symlink/submodule abuse, sandbox restrictions and TOCTOU changes.

### Architecture
Import/dependency rules, module boundaries and forbidden framework dependencies in domain code.

### Acceptance
Complete vertical slice from MCP patch submission through PR and audit verification.

## 3. Database tests

Use real PostgreSQL for RLS and concurrency semantics. In-memory substitutes do not prove PostgreSQL RLS behavior.

## 4. Determinism

Use controlled clocks, deterministic fixtures, fixed policy versions and stable canonical serialization. Avoid tests that depend on external services unless explicitly marked integration tests.

## 5. Security test expectations

Every security requirement maps to at least one executable test or documented operational verification. Test both positive and negative cases.

## 6. CI

CI should run formatting, linting, type checks if adopted, unit tests, architecture tests and suitable integration tests. Secrets must not be required for ordinary pull-request CI.

## 7. Acceptance evidence

Record commands, test outcomes and relevant artifacts for each validated increment. A passing test suite is necessary but does not replace review of security configuration and residual risks.
