# ADR-003: Hash-Chained `WORM` Audit & `CAS` `SHA-256` Anti-TOCTOU

* **Status:** Accepted
* **Date:** 2026-12-31
* **Owners:** RSSI, SOC, Backend Engineering
* **Related Specs:** `anti-toctou-cas.md`, `worm-and-siem-mapping.md`

## Context

Human approvals in `HITL` workflows are vulnerable to *TOCTOU* drift if artifacts or base commits change before publication, and compliance audits require tamper-evident event history.

## Decision

1. Bind every `HITL` approval to `(run_id, artifact_sha256, base_commit_sha)` and re-verify via `PostgreSQL` `CAS` before publishing; reject mismatches with `409 STALE_DIGEST`.
2. Persist security events in a hash-chained `WORM` log (`prev_hash` → `entry_hash`, monotonic `worm_seq`) backed by `S3 Object Lock` in V1, paired with a continuous `WORM` ↔ SIEM reconciliation job.

## Consequences

* **Positive:** Cryptographically verifiable audit trail and deterministic rejection of post-approval tampering.
* **Negative:** Developers must rebase and re-verify when `main` advances during review; storage retention policies must be approved before V1.

