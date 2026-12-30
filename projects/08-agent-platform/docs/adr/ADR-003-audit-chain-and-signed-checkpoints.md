# ADR-003 — Audit Chain and Signed Checkpoints

**Status:** Accepted for V0

## Context

Execution and policy decisions require evidence that can be checked independently.

## Decision

Use a transactional outbox, per-tenant ordered hash chain and separate Signer process that signs checkpoints. The Signer exclusively owns its private key. Provide an offline verifier.

## Consequences

- Outbox event and business state change commit atomically.
- A single writer per tenant controls sequence/hash append.
- V0 is tamper-evident, not WORM.
- External KMS/HSM and independently controlled immutable storage are deferred.
