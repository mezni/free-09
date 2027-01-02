# Runbook — WORM ↔ SIEM Gap or Sequence Anomaly (`incident-worm-siem-gap.md`)

| Metadata | Value |
| :--- | :--- |
| **Location** | `docs/06-operations-and-runbooks/runbooks/incident-worm-siem-gap.md` |
| **Severity** | **SEV-1** (SOX / RSSI audit-integrity blocker) |
| **Owners** | SOC / SecOps, SRE On-Call, Platform Lead |
| **SLA Target** | Acknowledge `< 10 min` · Freeze mutations if unrecoverable `< 30 min` |

---

## 1. Trigger & Detection

* Reconciliation job alert: **`WORM_SIEM_GAP`** (missing `worm_seq` in SIEM, ingestion lag exceeding SLA, or `prev_hash` / `entry_hash` verification failure).

---

## 2. Immediate Containment

1. **Do not delete or rewrite** any object in `S3 Object Lock` (`WORM`) storage or local append-only buffers.
2. Check **Control Plane → `WORM` writer** health first (confirming `worm_seq` is still advancing and `Object Lock` retention is intact).
3. If `prev_hash` chain verification fails on the `WORM` store itself:
   * Immediately pause `Git Publisher` and `HITL_APPROVE` mutations for the affected `tenant_id` (fail-closed governance).
   * Page RSSI and legal/compliance immediately.

---

## 3. Recovery Procedure (Ingestion Lag / Dropped SIEM Batch)

1. Verify `OTel Collector` `mTLS` certificates, queue depth (`RabbitMQ` / buffer), and SIEM HEC/ingestion endpoint status.
2. Replay missing `worm_seq` events from the authoritative `WORM` store using the read-only backfill tool (preserving original `timestamp`, `worm_seq`, `prev_hash`, and `entry_hash`).
3. Re-run the integrity & reconciliation check across `[gap_start - 1, gap_end + 1]`.
4. Confirm alert clears and resume normal mutations only after RSSI/SOC sign-off if SEV-1 freeze was triggered.

---

## 4. Audit Evidence to Retain

* Reconciliation report showing exact `tenant_id`, `worm_seq` gap, root cause (lag vs. dropped batch vs. chain error), and replay checksums.

