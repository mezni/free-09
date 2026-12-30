# Audit Design — Agent Platform V0

## 1. Objective

Provide tamper-evident, independently verifiable evidence for significant actions, decisions and refusals.

## 2. Event production

Write an outbox event in the same database transaction as the business state change. Event processing must be idempotent.

Events should include:
- event ID and schema version;
- tenant ID;
- sequence (assigned by audit writer);
- event type and timestamp;
- actor identity where applicable;
- execution correlation;
- canonical payload;
- previous hash and event hash.

Avoid secrets and unnecessary personal data in audit payloads.

## 3. Hash chain

A single writer per tenant appends ordered events:

`SHA-256(previous_hash || canonical_event)`

Canonical serialization and hash algorithm/version must be explicit and stable.

## 4. Signer

The separate Signer:
- reads eligible chain state;
- verifies continuity from the previous signed checkpoint;
- signs the new checkpoint;
- persists checkpoint metadata.

The private key is accessible only to the Signer. Control Plane must not receive key material.

## 5. Checkpoints

Produce a signed checkpoint at the end of every completed run. A checkpoint commits to tenant, sequence, chain hash, algorithm/version and signing-key identifier.

## 6. Offline verification

Verifier checks:
- event ordering and sequence continuity;
- canonical event hashes;
- previous-hash links;
- checkpoint signatures;
- checkpoint extension of prior signed state;
- expected end-of-run checkpoint presence where applicable.

## 7. Terminology and guarantees

Use:
- `AuditSink`
- `LocalAuditStore`
- `AuditSigner`
- `SignedCheckpoint`
- `AuditVerifier`

V0 is tamper-evident, not WORM. A host administrator controlling all V0 processes and storage can undermine local evidence, especially events after the last independently retained checkpoint. External KMS/HSM and independent immutable storage are future capabilities.

## 8. Failure handling

Audit failures for mandatory security decisions must fail closed or prevent the sensitive operation from proceeding. Define retry and recovery behavior without silently dropping events.
