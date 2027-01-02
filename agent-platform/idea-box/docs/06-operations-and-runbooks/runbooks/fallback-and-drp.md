# Runbook — Inference Fallback, DLQ & DRP (`fallback-and-drp.md`)

| Metadata | Value |
| :--- | :--- |
| **Location** | `docs/06-operations-and-runbooks/runbooks/fallback-and-drp.md` |
| **Severity** | **SEV-2** (degraded routing / DLQ backlog) / **SEV-1** (Control Plane outage) |
| **Owners** | SRE On-Call, Backend / Data Lead |

---

## 1. Model Router Outage & `PIIGuard` Fallback

* **Primary (`Ollama` local) degraded / timeout:**
  1. Do **not** bypass `PDP` or `FinOps` quotas.
  2. If `AgentSpec.models.fallback_provider` is `azure-openai-private` and `PIIGuard` is healthy, allow governed cloud escalation; otherwise pause affected runs (`PAUSED_PROVIDER_UNAVAILABLE`).
* **`PIIGuard` failure / timeout:**
  * Enforce **fail-closed** (`PIIGUARD_UNAVAILABLE`): block all cloud egress immediately and keep execution strictly local or halted.

---

## 2. Queue Backlog & Dead-Letter Queue (`DLQ`) Drain

1. Inspect `RabbitMQ` `dlq.harness.<tenant_id>` depth and top `reason_code` values (e.g., `PROVIDER_TIMEOUT`, `SANDBOX_OOM`, `409 STALE_DIGEST`).
2. Fix the underlying cause (scale workers, adjust sandbox limits, or resolve `base_commit_sha` drift).
3. Replay eligible messages with original `idempotency_key` so duplicate runs are never created; log replay counts in `WORM`.

---

## 3. Disaster Recovery & Restore (`PostgreSQL`, `Redis`, `WORM`)

1. **Declare DRP** if Control Plane API or `PostgreSQL` primary is unrecoverable within `RTO`.
2. Promote/restore `PostgreSQL` from the latest verified snapshot (`RPO` check) and verify `cas_locks`, `runs`, and `approvals` consistency.
3. Rebuild ephemeral `Redis` `FinOps` counters from `PostgreSQL` ledger + `WORM` usage events (fail-closed to conservative caps until reconciled).
4. Confirm `S3 Object Lock` `WORM` read access and `WORM` ↔ SIEM reconciliation before re-enabling `HITL` approvals and `Git Publisher`.
5. Run smoke suite (`pytest` auth/SoD/CAS checks) and record `RPO`/`RTO` in the incident log.

