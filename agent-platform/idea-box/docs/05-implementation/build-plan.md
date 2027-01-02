# Agent Harness — Detailed Build Plan (`build-plan.md`)

| Métadonnée | Valeur |
| :--- | :--- |
| **Emplacement** | `docs/05-implementation/build-plan.md` |
| **Statut** | Référence V0 / V1 / V2 |
| **Propriétaire** | Architecture / Plateforme / Delivery |
| **Audience** | DSI, RSSI, Tech Leads, Engineering, DevOps/Platform |

---

## 1. Stratégie de delivery

- Delivery par **vertical slices** (valeur + contrôle bout-en-bout à chaque phase).
- Priorité au **Control Plane déterministe** (PEP/PDP, SoD, CAS SHA-256, WORM, FinOps) avant l'expansion du catalogue d'agents.
- Chaque phase se termine par une **revue Go/No-Go DSI/RSSI** avec preuves (tests, logs WORM, traces OTel).
- Nommage canonique : les phases livrent des **AgentSpecs** (livrables audités). Un AgentSpec `producer_reviewer` peut exécuter 2 rôles agentiques (producer + reviewer) sous le même contrôle.

---

## 2. Phase 0 — POC Vertical Slice (4 semaines, local / single-VM)

**Objectif :** prouver le socle Control Plane et la chaîne gouvernée `doc-qa` + `dev-patch` sans autorité LLM.

| Semaine | Focus | Tâches de build concrètes | Exit gate / Vérification |
|---|---|---|---|
| **W1** | Control Plane Core | Initialiser le monorepo (`uv` backend + `pnpm` frontend). Construire le compilateur `AgentSpec` (PAP) en Pydantic v2, moteur PEP/PDP (Default Deny), garde auth FastAPI (OIDC mock signé), schéma PostgreSQL (`runs`, `approvals`, `cas_locks`, `worm_events`). | `pytest`: `tenant_id` forgé → `403`; auto-approbation → `403 SOD_VIOLATION`; `AgentSpec` invalide rejetée en CI/compile. |
| **W2** | Read-Only Slice + Audit | Intégrer adaptateur LangGraph `pipeline` pour `agent-doc-qa`, RAG scopé (`app`/`BI` namespaces + ACL), routeur Ollama local, writer WORM hash-chaîné (`prev_hash`/`entry_hash`), émission de spans OpenTelemetry. | `pytest`: RAG cross-tenant retourne 0 document; vérification de chaîne WORM OK. |
| **W3** | Mutating Slice + UI | Construire graphe `producer_reviewer` pour `agent-dev-patch`, runner sandbox tests, déclencheur VS Code (incl. soumission diff Split-Plane Copilot), portail React + shadcn/ui (diff + `artifact_sha256` + décision HITL). | Vitest + E2E manuel: requester soumet → reviewer voit digest → approve/reject tracé. |
| **W4** | CAS Publisher + Demo | Construire Git Publisher imposant `agent/<slice>-<run_id>-<short_sha>` (no `main`, no force-push), vérification CAS avant publish, test concurrence 2 devs, workflow GitHub Actions CI + script démo DSI/RSSI (15 min). | `pytest`: modification 1 octet post-HITL → `409 STALE_DIGEST`; runs concurrents isolés. |

**Livrables V0 (AgentSpecs):** `agent-doc-qa`, `agent-dev-patch`.

---

## 3. Phase 1 — Pilot Production-Ready (6–8 semaines, `app` + `BI`)

**Objectif :** durcir identité, exécution, preuves et FinOps pour un pilote contrôlé.

| Sprint | Focus | Tâches de build concrètes | Exit gate / Vérification |
|---|---|---|---|
| **S1 (W5–6)** | Enterprise Identity & Network | Remplacer l'auth mock par Microsoft Entra ID (OIDC + mapping groupes + rôles de suppléance SoD). Ajouter mTLS/SPIFFE entre Control Plane, runners, MCP gateway, publisher. Intégrer coffre de secrets managé. | Test d'intégration Entra ID staging; cert service non autorisé rejeté. |
| **S2 (W7–8)** | Hardened Execution & WORM | Conteneuriser sandbox runner (réseau coupé par défaut, quotas CPU/RAM/temps). Durcir MCP gateway (allowlist domaines + anti-SSRF vers plages privées/métadata). Ajouter PIIGuard fail-closed avant Azure OpenAI. Connecter S3 Object Lock (WORM) + job réconciliation `worm_seq` ↔ SIEM (5 min). | Suite adversariale: SSRF bloqué, timeout PIIGuard bloque egress cloud, alerte gap WORM/SIEM déclenchée. |
| **S3 (W9–10)** | E2E Chain & BI Slice | Déployer `agent-func-specs` (`func_sha256`), `agent-tech-arch` (`arch_sha256`), `agent-uat-runner` (`uat_report_sha256`) et `agent-bi-sql-ro` (compte SQL read-only, row caps, timeout, namespace BI). | Flux Playwright E2E sur les 4 portes HITL; requête SQL write échoue au niveau DB/policy. |
| **S4 (W11–12)** | FinOps, Resilience & Go-Live | Implémenter hard-stop FinOps temps réel (Redis + PostgreSQL), DLQ RabbitMQ + clés d'idempotence, test backup/restore DRP (RPO/RTO), runbooks (anti-TOCTOU, gap WORM, fallback Ollama). | Tests charge/chaos verts; sign-off Go-Live V1 DSI/RSSI. |

**Livrables V1 (AgentSpecs cumulés):** V0 + `agent-func-specs`, `agent-tech-arch`, `agent-uat-runner`, `agent-bi-sql-ro` (total 6).

---

## 4. Phase 2 — Scale & Modernization (3–6 mois)

**Objectif :** industrialiser le catalogue et la modernisation legacy sous les mêmes contrôles.

| Stream | Tâches de build | Exit gate / Vérification |
|---|---|---|
| **Catalogue Expansion** | Ajouter `agent-remediation` (CVE/SAST), `agent-semantic-docs` (BI), `agent-audit-pack` (exports preuves SOX depuis WORM). | Chaque nouvel AgentSpec passe validation schéma + tests adversariaux + revue gouvernance PAP. |
| **Legacy Migration (Strangler Fig)** | Déployer `agent-legacy-extractor` et `agent-migration-port` pour tranches PHP/Python → Rust/React derrière checks de parité API/contrat. | Tests de caractérisation/parité verts avant gate de cutover humain. |
| **Orchestrator Portability** | Ajouter adaptateur Microsoft Agent Framework aux côtés de LangGraph sans modifier PEP/PDP, SoD, CAS, WORM. | Tests de non-régression: mêmes politiques/denys/preuves avec backend orchestrateur différent. |
| **Ops & Compliance Scale** | Généraliser dashboards FinOps, exports audit automatisés, DRP multi-tenant, onboarding fédéré des AgentSpecs. | Dossiers audit générables < 1h; RPO/RTO validés; 0 bypass policy. |

**Livrables V2 (cible):** 10–14 AgentSpecs (catalogue maîtrisé, paramétré par namespace/ACL).

---

## 5. Structure monorepo recommandée

```text
agent-harness/
├── backend/                     # Python / FastAPI (uv)
│   ├── control_plane/           # auth, pap_compiler, pdp, pep, cas_store, finops, worm
│   ├── data_plane/              # adapters/langgraph, mcp_gateway, pii_guard, router, publisher
│   └── tests/                   # pytest (unit, concurrency, adversarial security)
├── specs/                       # AgentSpec & WorkflowSpec YAML versionnés
├── frontend/                    # React / TS / Vite / Tailwind / shadcn/ui (pnpm)
│   ├── src/apps/admin/          # HITL review, diff + SHA-256, DENY logs, FinOps dashboard
│   ├── src/apps/user/           # Run launcher, doc/BI Q&A sourcé, suivi des runs
│   └── tests/                   # Vitest + Playwright E2E
├── extensions/vscode/           # Trigger VS Code & soumission diff Split-Plane Copilot
├── docs/                        # 01-vision ... 07-client-delivery
└── .github/workflows/           # CI: validation AgentSpec, SAST, pytest, Vitest, Playwright
```

---

## 6. Gates de validation par phase (résumé)

| Domaine | V0 (POC) | V1 (Pilote) | V2 (Échelle) |
|---|---|---|---|
| **Identity / Access** | Mock OIDC signé | Entra ID + mTLS/SPIFFE | Multi-tenant fédéré |
| **Integrity** | SoD + CAS SHA-256 (tests adversariaux) | Concurrence + suppléance contrôlée | Chaînage E2E généralisé |
| **Audit** | WORM hash-chaîné local | Object Lock + réconciliation SIEM | Exports audit automatisés |
| **FinOps** | Comptage/plafonds basiques | Hard-stop + fallback déterministe | Pilotage coût/cycle E2E |
| **Runtime** | Local/Ollama + sandbox basique | Sandbox durci + MCP anti-SSRF + PIIGuard | HA/DRP + catalogue gouverné |

---

## 7. Dépendances / prérequis

- Entra ID (tenant, groupes, app registration) pour V1.
- Stockage S3-compatible avec Object Lock pour WORM V1.
- Broker (RabbitMQ/équivalent) pour exécution asynchrone résiliente.
- Environnement Ollama local + endpoint Azure OpenAI (optionnel, policy-gated).
- Politique RSSI validée (SoD, rétention, classification données, egress).