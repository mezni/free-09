# Agent Harness — Project Plan (`project-plan.md`)

| Métadonnée | Valeur |
| :--- | :--- |
| **Emplacement** | `docs/05-implementation/project-plan.md` |
| **Statut** | Draft de pilotage (baseline V0) |
| **Date** | 2027-01-01 |
| **Propriétaire** | Product / Architecture / Platform |
| **Audience** | DSI, RSSI, Tech Leads, Delivery, Équipes `app` & `BI` |

---

## 1. Objectif

Livrer **Agent Harness** comme Control Plane Zero Trust pour agents IA en assurance, par tranches verticales, avec preuves de gouvernance à chaque phase :

- **V0 (4 semaines)** : prouver le socle (`PEP/PDP`, `SoD`, `SHA-256 CAS`, `WORM`, branche `agent/*`) avec 2 AgentSpecs (`agent-doc-qa`, `agent-dev-patch`).
- **V1 (6–8 semaines)** : production-ready sur périmètre pilote (`1 équipe app + 1 équipe BI`) avec Entra ID, mTLS/SPIFFE, Object Lock WORM, SIEM, FinOps hard-stop.
- **V2 (3–6 mois)** : passage à l'échelle (10–14 AgentSpecs), modernisation legacy Strangler Fig, interop orchestration (LangGraph + Microsoft Agent Framework).

**Principe de pilotage :** aucun passage de phase sans Go/No-Go DSI/RSSI basé sur preuves (tests adversariaux, traces OTel, journal WORM, démonstration).

---

## 2. État actuel (baseline)

### Déjà disponible
- Vision/produit : `docs/01-vision-and-product/overview.md`, `use-cases.md`, `roadmap-v0-v1-v2.md`
- Architecture : `docs/02-architecture/system-architecture.md`
- Delivery/exécutif : `docs/07-client-delivery/presentation-client.md`, `presentation-executive.md`
- Implémentation (cadre) : `docs/05-implementation/user-stories-backlog.md`, `build-plan.md`

### Manques actuels
- **Aucun code applicatif** (backend/frontend/extensions/infra) dans le repo.
- Incohérences documentaires à corriger avant développement (catalogue AgentSpec, numérotation HITL, codes d'erreur, noms de rôles, liens manquants).
- Pas de conventions repo exécutables (CI, lint, tests, templates AgentSpec, environnements).

### Décision de baseline (à valider en kick-off)
Les documents de référence source-of-truth sont :
- Catalogue/phases : `use-cases.md` + `roadmap-v0-v1-v2.md`
- Contrôles techniques : `system-architecture.md`
- Exécution delivery : `user-stories-backlog.md` + `build-plan.md`

Les présentations doivent être alignées sur ces sources (pas l'inverse).

---

## 3. Périmètre et non-objectifs

### Périmètre V0-V1
- Control Plane FastAPI (auth, PAP compilation, PEP/PDP, CAS/SoD, WORM, FinOps).
- Data Plane borné (LangGraph adapter, RAG scopé, MCP gateway durcie, sandbox runner, Git publisher `agent/*`).
- Portails React (admin HITL + user run/status) et déclencheur VS Code (incl. mode Split-Plane Copilot).
- Observabilité OTel + preuves audit WORM/SIEM.

### Hors périmètre (toutes phases initiales)
- Décisions autonomes actuarielles/tarification/indemnisation/paiement.
- Push direct sur `main` ou auto-approbation.
- Réutilisation de jetons IDE utilisateur comme backend d'inférence multi-tenant.
- Multiplication d'agents sans AgentSpec versionné + tests adversariaux.

---

## 4. Organisation de delivery (workstreams)

| Workstream | Responsable (rôle) | Portée | Livrables clés |
|---|---|---|---|
| **WS1 — Control Plane / Policy** | Tech Lead Platform + Security Architect | Auth, AgentSpec compiler, PEP/PDP, CAS/SoD, WORM, FinOps | API gouvernée, schéma DB, policies, refus explicites |
| **WS2 — Data Plane / Agents** | Tech Lead AI/Backend | LangGraph, RAG, MCP, router Ollama/Azure, sandbox, publisher | AgentSpecs V0/V1 exécutables, isolation runs |
| **WS3 — Frontend / UX** | Frontend Lead | Portail admin HITL, portail user, design system shadcn | Revue diff+SHA256, statuts runs, motifs DENY |
| **WS4 — Platform / DevOps** | Platform/DevOps Lead | Monorepo, CI/CD, env local, secrets, Azure/VNet, observabilité | CI verte, déploiements, runbooks, DRP |
| **WS5 — Security / Compliance** | RSSI + Compliance | Threat model, tests adversariaux, WORM/SIEM, SoD matrix, DPA/retention | Preuves Go/No-Go, dossier audit |
| **WS6 — Product / Delivery** | Product Owner + Architecte | Scope, priorisation, démos, validation métier, docs | Backlog, décisions, démos DSI/RSSI, sign-offs |

**RACI simplifié (exemple):** Architecture décide design; Platform implémente; RSSI valide contrôles; DSI arbitre portée/budget; PO valide valeur métier.

---

## 5. Plan de phases (macro)

| Phase | Durée | Objectif | AgentSpecs (cumul) | Go/No-Go |
|---|---|---|---|---|
| **P0 — Baseline & Setup** | 1 semaine | Aligner docs, créer monorepo, CI, environnements | 0 (socle) | Repo + CI + décisions actées |
| **V0 — POC** | 4 semaines | Gouvernance bout-en-bout prouvée | 2 (`agent-doc-qa`, `agent-dev-patch`) | 100% contrôles bloquants verts |
| **V1 — Pilote** | 6–8 semaines | Production-ready sur `app` + `BI` | 6 (+ `func-specs`, `tech-arch`, `uat-runner`, `bi-sql-ro`) | RSSI/DSI sign-off pilote |
| **V2 — Échelle** | 3–6 mois | Catalogue + legacy + interop | 10–14 | Auditabilité/DRP/coûts maîtrisés |

---

## 6. Planning détaillé (P0 + V0)

### P0 — Baseline & Setup (Semaine 0)

| Jour / Bloc | Actions | Sortie attendue |
|---|---|---|
| J1-J2 | Corriger incohérences docs (catalogue, HITL 1-4, `STALE_DIGEST`, rôles, noms AgentSpecs, liens cassés) | Docs cohérents, source-of-truth explicite |
| J2-J3 | Créer monorepo (`backend/`, `frontend/`, `specs/`, `extensions/vscode/`, `.github/workflows/`) | Structure exécutable |
| J3-J4 | Mettre en place CI minimale (lint, pytest, vitest, validation AgentSpec schema) | CI verte sur PR |
| J4-J5 | Préparer environnements local (Postgres/Redis/Ollama) + conventions branches/commits | Dev env reproductible |

**Critère de sortie P0 :** un développeur peut lancer le socle local et une PR passe la CI.

### V0 — POC (4 semaines)

| Semaine | Focus | User stories cibles | Livrables | Tests / Preuves |
|---|---|---|---|---|
| **S1** | Control Plane Core | US-01, US-02, US-03 | AgentSpec compiler (Pydantic v2), PEP/PDP default-deny, auth mock OIDC signée, schema PG (runs/approvals/cas_locks/worm_events) | `pytest`: tenant forgé 403, action non mappée 403, SoD 403, AgentSpec invalide rejetée |
| **S2** | Read-only + Audit | US-04, US-05 | `agent-doc-qa` (pipeline), RAG scopé app/BI, Ollama local, WORM hash-chaîné, OTel spans | `pytest`: 0 fuite cross-tenant RAG, chaîne WORM vérifiable, événements DENY tracés |
| **S3** | Mutation gouvernée + UI | US-06, US-07, US-09 | `agent-dev-patch` (producer/reviewer), sandbox tests, VS Code trigger + Split-Plane diff submit, portail React HITL (diff + SHA-256) | Vitest/Playwright: parcours soumission→revue→approbation; refus SoD visible |
| **S4** | CAS Publish + Concurrence + Démo | US-08, NFR-01 (partiel) | Git publisher `agent/<slice>-<run_id>-<short_sha>`, CAS anti-TOCTOU, tests concurrence, workflow CI, script démo DSI/RSSI | `pytest`: 409 STALE_DIGEST post-modif, no push main, runs concurrents isolés, démo 15 min |

**Go/No-Go V0 (bloquant, 100%) :**
- 0 fuite inter-tenant/inter-équipe RAG.
- 0 auto-approbation (`approver_id == requester_id` → 403).
- 0 publication après altération digest/base (`409 STALE_DIGEST`).
- 0 push direct `main`.
- Chaîne WORM vérifiable `RUN_REQUESTED` → `BRANCH_PUBLISHED`.
- 0 secret en clair dans logs/spans.

---

## 7. Planning V1 (6–8 semaines) — jalons

| Sprint | Focus | Stories cibles | Gate |
|---|---|---|---|
| **S1 (Sem 5-6)** | Identité & réseau entreprise | US-02 (durci), NFR-02 | Entra ID OIDC + mTLS/SPIFFE, claims serveur only |
| **S2 (Sem 7-8)** | Exécution durcie & WORM/SIEM | US-03/04 (durci), NFR-01/03 | Sandbox réseau off, anti-SSRF, PIIGuard fail-closed, Object Lock, réconciliation SIEM |
| **S3 (Sem 9-10)** | E2E chain + BI RO | US-10, US-11 | 4 portes HITL E2E + `agent-bi-sql-ro` read-only |
| **S4 (Sem 11-12)** | FinOps + résilience + Go-Live | US-12, NFR-03/04 | Hard-stop budgets, DLQ/idempotence, DRP, runbooks, sign-off |

**Go/No-Go V1 :** SoD validée RSSI (incl. suppléance), 0 CVE critique/haute ouverte, WORM↔SIEM sans trou 30j, charge multi-users OK, 0 dépassement FinOps non bloqué, RPO/RTO testés.

---

## 8. Planning V2 (3–6 mois) — jalons

| Trimestre / Bloc | Focus | Stories cibles | Résultat |
|---|---|---|---|
| **V2-A** | Catalogue gouvernance/sécurité | US-13 (prépa), + `agent-remediation`, `agent-audit-pack` | Remédiation + preuves audit industrialisées |
| **V2-B** | BI & knowledge | + `agent-semantic-docs`, (option `agent-dq-triage` si validé) | BI gouvernée élargie |
| **V2-C** | Legacy Strangler Fig | US-13 | `agent-legacy-extractor` + `agent-migration-port` |
| **V2-D** | Portabilité & scale | NFR-02/03 scale | Adaptateur Microsoft Agent Framework, HA/DRP multi-tenant |

**Gate V2 :** 10–14 AgentSpecs gouvernés, audits SOX exportables < 1h, coût/cycle stable, aucun bypass Control Plane.

---

## 9. Dépendances

| Dépendance | Nécessaire pour | Propriétaire | Date cible |
|---|---|---|---|
| Décision stack repo / conventions | P0 | Tech Lead | Semaine 0 |
| Environnement local (Postgres/Redis/Ollama) | V0 S1 | DevOps | Semaine 0 |
| Accès Git forge (branch protection, CI runners) | V0 S3-S4 | Platform | Semaine 2 |
| Tenant Entra ID + groupes rôles | V1 S1 | DSI/IAM | Semaine 5 |
| Stockage S3 Object Lock (WORM) | V1 S2 | Platform/Security | Semaine 7 |
| SIEM/collector OTel cible | V1 S2 | SOC/Platform | Semaine 7 |
| Azure OpenAI (optionnel, policy-gated) | V1 S2-S3 | DSI/Cloud | Semaine 8 |
| Validation matrice SoD/RSSI (suppléance) | V1 | RSSI | Semaine 6 |

---

## 10. Risques majeurs et mitigations

| Risque | Impact | Prob. | Mitigation | Owner |
|---|---|---|---|---|
| Dérive périmètre (trop d'AgentSpecs trop tôt) | Retard, surface attaque | Élevée | Limiter V0 à 2 specs; gate "1 spec = 1 livrable auditable" | PO/Architecte |
| Contournement SoD/TOCTOU en implémentation | Échec RSSI | Moyenne | Tests adversariaux CI bloquants dès V0; CAS transactionnel | Security/Platform |
| Complexité intégration Entra ID/mTLS | Retard V1 | Moyenne | Mock OIDC en V0, interface auth stable, intégration S1 V1 dédiée | Platform |
| Fuite données via RAG/MCP/cloud | Incident conformité | Moyenne | ACL tenant/team, anti-SSRF, PIIGuard fail-closed, no cloud by default | Security/Data |
| Coût cloud incontrôlé | Dépassement budget | Moyenne | Ollama default, quotas hard-stop, métriques FinOps par équipe | FinOps/Platform |
| Adoption faible (UX revue trop lourde) | Échec pilote | Moyenne | Portail HITL minimal clair (diff, SHA256, motif DENY), démo early | Product/Frontend |

---

## 11. Gouvernance de pilotage

- **Cadence :** weekly delivery + revue risques RSSI/DSI bi-hebdo en V0, hebdo en V1.
- **Artefacts de pilotage :** backlog (GitHub issues), board sprint, rapport tests adversariaux, dashboard FinOps, extrait WORM/SIEM.
- **Definition of Done globale :** code + tests + OTel + événements WORM (si applicable) + doc/runbook + aucun bypass `main`/SoD.
- **Changement de scope :** tout nouvel AgentSpec requiert fiche (owner, livrable, digest, pattern, risques, tests adversariaux, approbateur).

---

## 12. Actions immédiates (prochaines 10)

1. Valider ce plan et nommer les owners WS1-WS6.
2. Trancher les incohérences docs (source-of-truth + corrections listées en revue).
3. Figer le catalogue V0/V1/V2 canonique (noms + phases + HITL 1-4).
4. Créer le monorepo et la CI de base (`uv`, `pnpm`, pytest/vitest/playwright).
5. Définir le schéma `AgentSpec` v0 (Pydantic) et 2 specs YAML (`agent-doc-qa`, `agent-dev-patch`).
6. Implémenter le modèle de données PG (`runs`, `approvals`, `cas_locks`, `worm_events`).
7. Implémenter PEP/PDP default-deny + auth mock signée.
8. Implémenter WORM hash-chain local + vérificateur d'intégrité.
9. Implémenter RAG scopé app/BI + routeur Ollama local.
10. Préparer le scénario de démo V0 (2 devs, même repo, conflit TOCTOU, refus SoD, publication `agent/*`).