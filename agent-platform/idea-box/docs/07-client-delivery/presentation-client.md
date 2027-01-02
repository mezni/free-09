# Agent Harness — Présentation Client (`presentation-client.md`)

| Métadonnée | Valeur |
| :--- | :--- |
| **Audience** | DSI, RSSI, Direction Architecture, Responsables `app` & `BI` |
| **Contexte** | Secteur Assurance (SOX, données sensibles/actuarielles, multi-tenant) |
| **Format** | Support exécutif / trame de présentation (15 à 20 minutes) |
| **Statut** | Cible V0 (POC) → V1 (Pilote Azure / Souverain) |

---

## 1. Pitch en 30 Secondes

**Agent Harness** est un **Control Plane Zero Trust** pour agents IA : il sépare strictement **l'autorité de gouvernance** (identité serveur, politiques `PEP/PDP`, séparation des tâches `SoD`, verrouillage `SHA-256` anti-TOCTOU, budgets `FinOps`, audit `WORM`) de **l'exécution IA** (`LangGraph`, `MCP`, `Ollama` / `Azure OpenAI` ou mode `Split-Plane` avec GitHub Copilot).

> **Message clé :** un LLM propose, vérifie ou synthétise ; **jamais** il ne décide de ses droits, ne pousse sur `main`, ni ne s'auto-approuve.

---

## 2. Le Constat : Pourquoi les Agents IA Bloquent en Assurance

* **Risque de contournement :** les agents exécutés en direct sur les dépôts, bases ou API créent du *shadow IT* et cassent l'isolation multi-tenant.
* **Problème du *TOCTOU* en revue :** un diff approuvé humainement peut être modifié avant publication si l'approbation n'est pas liée cryptographiquement à l'empreinte `SHA-256`.
* **Angle mort d'audit :** sans journal **WORM** chaîné ni corrélation `OpenTelemetry` / SIEM, impossible de prouver qui a demandé, revu, approuvé et publié quoi.
* **Dérive budgétaire & souveraineté :** escalade cloud non maîtrisée ou exposition de données clients/actuarielles.

---

## 3. L'Architecture : Control Plane vs Data Plane

```mermaid
flowchart LR
    IDE["VS Code / Portails React\n(Entra ID / OIDC)"] --> CP["Control Plane (FastAPI)\nPEP/PDP · SoD · CAS SHA-256\nFinOps · WORM"]
    CP --> DP["Data Plane (LangGraph / MCP)\nRAG scopé · Sandbox CI/UAT\nOllama local / Azure OpenAI"]
    CP --> GIT["Branches agent/*\n(Zéro push direct main)"]
    CP --> SIEM["OTel Collector -> SIEM\n+ Stockage WORM"]
```

*Control Plane (autorité)* : dérive `tenant_id`, `team` et `role` côté serveur, compile les `AgentSpec` (Pydantic v2), refuse par défaut (DENY), impose `approver_id != requester_id`.
*Data Plane (exécution)* : graphes bornés (pipeline, producer_reviewer), filtrage ACL, PIIGuard, exécution isolée.

---

## 4. Parcours Complet : De la Règle Métier à l'UAT

Règles fonctionnelles (`func_sha256`) → validation HITL 1 (Métier / PO).
Architecture technique (`arch_sha256`, ADR, OpenAPI, SQL) → validation HITL 2 (Architecte / RSSI).
Développement & CI (branche `agent/<slice>-<run_id>`, Agent 1 → Agent 2, tests) → validation HITL 3 (Tech Lead).
Recette UAT (`uat_report_sha256`) → Go/No-Go HITL 4 (Métier + RSSI) + preuve WORM.

---

## 5. Use Cases Prioritaires Assurance

| Domaine | Cas d'usage | Patron | Garde-fou principal |
|---|---|---|---|
| Ingénierie (app) | `agent-dev-patch` (bugfix, tests, remédiation) | producer_reviewer | SoD + SHA-256 + branche agent/* |
| Modernisation Legacy | Migration tranches Python/PHP → Rust/React (Strangler Fig) | producer_reviewer + HITL | Parité contrats + portes chaînées |
| Architecture | `agent-tech-arch` (ADR, impacts SI, conformité AgentSpec) | producer_reviewer | Traçabilité `func_sha256` + revue RSSI |
| Data & BI (BI) | `agent-bi-sql-ro` (requêtes lecture seule, catalogue) | evaluator_optimizer | Compte read-only + masquage PII |

---

## 6. Adaptabilité à l'Existant (dont GitHub Copilot)

Trajectoire souveraine / hybride : Ollama local par défaut + repli Azure OpenAI contrôlé par le PDP et FinOps.
Mode Split-Plane (Copilot-only) : si le client n'a que GitHub Copilot, Copilot produit le brouillon côté IDE et Agent Harness assure le sas de gouvernance (SHA-256, CI/SAST, SoD, branche agent/*, WORM, SIEM) jusqu'à l'ouverture d'un endpoint API/GPU.
Concurrence multi-utilisateurs : isolation par `run_id`, `STALE_DIGEST` (409) en cas de conflit de base, interdiction du force push.

---

## 7. Comment Évaluer & Valider (Critères Go / No-Go)

**Portes bloquantes (100 % requis)** :
* 0 fuite inter-tenant
* 0 auto-approbation (SoD)
* 0 publication après altération SHA-256 (TOCTOU)
* 0 push direct main
* 0 trou non détecté WORM ↔ SIEM

**Valeur opérationnelle** :
* taux de succès CI/tests
* réduction du temps de revue humaine
* 0 dépassement budgétaire FinOps

---

## 8. Roadmap Proposée (POC → V1 → Échelle)

| Phase | Objectif | Livrables clés |
|---|---|---|
| **V0 — POC** (4 sem.) | Prouver la gouvernance de bout en bout | `agent-doc-qa`, `agent-dev-patch`, SoD, SHA-256, WORM local, démo VS Code |
| **V1 — Pilote** (6–8 sem.) | Durcir pour la production assurance | Entra ID, mTLS/SPIFFE, Object Lock WORM, réconciliation SIEM, app + BI |
| **V2 — Échelle** | Généraliser le catalogue (10–14 AgentSpec) | Chaîne `func` → `arch` → dev → UAT, migrations Strangler Fig, multi-équipes |

---

## 9. Prochaine Étape Recommandée

Valider le périmètre du POC V0 (1 dépôt app + 1 périmètre BI lecture seule), la liste des groupes Entra ID (requester, architect, rssi) et les tests adversariaux de recette RSSI.