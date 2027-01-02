# ADR-001: Strict Control Plane vs. Data Plane Separation

* **Status:** Accepted
* **Date:** 2026-12-31
* **Owners:** Architecture, RSSI
* **Related Specs:** `func_sha256` baseline (V0/V1 governance contract)

## Context

In insurance IT (`SOX`, policyholder data, `app` and `BI` workloads), embedding authorization, approval state, or Git publishing logic inside LLM graphs (`LangGraph`) or IDE extensions creates privilege escalation and auditability gaps.

## Decision

Decouple **Agent Harness** into:
* **Control Plane (`FastAPI`, `PEP/PDP/PAP`, `PostgreSQL`, `Redis`, `WORM`):** sole authority for identity derivation, `SoD`, `CAS` `SHA-256` locks, `FinOps` budgets, and immutable audit trails.
* **Data Plane (`LangGraph` adapter, `MCP` gateway, sandbox runners, `Ollama`/`Azure` router):** non-authoritative execution workers restricted to `agent/*` branches and scoped RAG namespaces.

## Consequences

* **Positive:** Orchestration frameworks (`LangGraph` → future `Microsoft Agent Framework`) remain swappable without altering security invariants.
* **Negative:** Extra network hops and stricter state contracts (`403`/`409` error handling) across all surfaces.

