# Runbook — Incident Anti-TOCTOU / Digest Mismatch (`incident-anti-toctou.md`)

| Metadata | Value |
| :--- | :--- |
| **Location** | `docs/06-operations-and-runbooks/runbooks/incident-anti-toctou.md` |
| **Severity** | **SEV-2** (isolated mismatch) / **SEV-1** (repeated or cross-tenant) |
| **Owners** | SRE On-Call, SecOps / RSSI, Backend Lead |
| **SLA Target** | Acknowledge `< 15 min` · Contain `< 30 min` |

---

## 1. Trigger & Detection

* **HTTP / PEP signals:** spikes in `409 STALE_DIGEST` or `409 DIGEST_MISMATCH_BLOCKED` on `POST /runs/{id}/publish` or downstream `WorkflowSpec` transitions.
* **WORM / SIEM alerts:** `ANTI_TOCTOU_MISMATCH` events, especially if multiple attempts occur within minutes or against an already-approved `HITL` record.

---

## 2. Triage (First 5 Minutes)

1. Correlate `trace_id`, `run_id`, `tenant_id`, `base_commit_sha`, and `worm_entry_hash` in the SIEM / `OpenTelemetry` view.
2. Check whether the mismatch is **benign concurrency** (another PR merged into `main` during `HITL` review) or **suspicious mutation** (diff digest changed after approval without a new `run_id`).
3. Verify no `agent/*` branch for the affected `run_id` was published after the mismatch timestamp.

---

## 3. Containment & Resolution

* **Benign race (expected `main` advance):**
  1. Keep the `409` denial intact; do **not** bypass `CAS` or force-push.
  2. Instruct the developer to rebase onto the new `base_commit_sha`, re-run sandbox CI/SAST, and obtain a fresh `HITL` approval bound to the new `artifact_sha256`.
* **Suspected tampering / SEV-1:**
  1. Revoke active `Git Publisher` credentials for the affected `run_id` and freeze the target `agent/*` branch via forge protection rules.
  2. Inspect `PostgreSQL` `cas_locks` and `approvals` rows (read-only) for unexpected actor IDs or `Entra ID` group anomalies.
  3. Escalate to RSSI/SecOps and preserve the `WORM` export slice (`run_id`, `worm_seq` range) for forensic review.

---

## 4. Verification & Post-Mortem

* Confirm `0` unauthorized commits landed on `main` or `agent/*`.
* Confirm `WORM` contains both `ANTI_TOCTOU_MISMATCH` and any containment/revocation actions.
* File a blameless post-mortem including `func_sha256` / `AgentSpec` version and any required regression `pytest` case.

