# Agent Harness — Architecture Système (`system-architecture.md`)

| Métadonnée | Valeur |
| :--- | :--- |
| **Statut** | Référence V0 / V1 (Production-ready target) |
| **Propriétaire** | Architecture / Plateforme |
| **Périmètre** | Assurance SI (`app`, `BI`, `architecture`, `DSI / RSSI`) |
| **Équipes ACL** | `team:app`, `team:bi`, `role:architect`, `role:rssi` |

---

## 1. Objectif & Principe Fondamental

**Agent Harness** est un **Control Plane Zero Trust** dédié à l'orchestration et à la gouvernance d'agents IA dans un environnement d'assurance. Le principe non négociable est la **séparation stricte entre Control Plane et Data Plane** :

* **Control Plane (autorité)** : valide l'identité côté serveur, compile les `AgentSpec`, évalue les politiques (`PAP` / `PDP` / `PEP`), applique la **SoD**, verrouille les artefacts via **CAS (`SHA-256`)** contre le **TOCTOU**, impose les budgets **FinOps** et écrit les preuves immuables **WORM**.
* **Data Plane (exécution non-autorité)** : exécute les graphes d'agents (`LangGraph` en V0/V1, adaptateur prévu pour `Microsoft Agent Framework`), interroge le RAG scopé et les outils via `MCP` durci, et produit des brouillons ou rapports sans jamais détenir de privilèges de publication directe sur `main`.

> Un modèle LLM n'est **jamais** une autorité de sécurité, d'approbation, de routage réseau ou de conformité.

---

## 2. Vue d'ensemble (Diagramme de Composants)

```mermaid
flowchart TB
    subgraph Surfaces["Surfaces Utilisateurs & IDE"]
        VSC["VS Code (déclencheur / mode Split-Plane Copilot)"]
        PORT_USER["Portail Utilisateur (React / TS / Vite)"]
        PORT_ADMIN["Portail Admin / HITL (React / TS / shadcn/ui)"]
    end

    subgraph CP["Control Plane (Python / FastAPI / uv)"]
        AUTH["OIDC / Entra ID Guard\n(tenant_id, team, role dérivés serveur)"]
        COMP["Compilateur AgentSpec & WorkflowSpec\n(Pydantic v2)"]
        PDP["PDP / PEP Engine\n(Default Deny, RBAC/ABAC, SoD)"]
        CAS["State & CAS Manager\n(PostgreSQL, SHA-256, STALE_DIGEST)"]
        FINOPS["FinOps Controller\n(Quotas, Hard-Stop, Fallback)"]
        WORM["WORM Audit Writer\n(Chaînage SHA-256 + Object Lock)"]
    end

    subgraph DP["Data Plane (Exécution bornée)"]
        ORCH["Orchestrateur LangGraph\n(pipeline / producer_reviewer / HITL)"]
        ROUTER["Routeur Modèles\n(Ollama local / Azure OpenAI)"]
        MCP_GW["Passerelle MCP & RAG\n(ACL scopées, PIIGuard, anti-SSRF)"]
        SANDBOX["Runner Sandbox CI/UAT\n(pytest, cargo test, clippy, Playwright)"]
        PUB["Git Publisher\n(branches agent/* uniquement)"]
    end

    subgraph INFRA["Socle Données, Identité & Observabilité"]
        PG[(PostgreSQL)]
        REDIS[(Redis)]
        MQ[(RabbitMQ / Broker)]
        S3[(S3 / Object Lock WORM)]
        OTEL["OTel Collector -> SIEM"]
        GIT["Forge Git (Branch Protection)"]
    end

    VSC --> AUTH
    PORT_USER --> AUTH
    PORT_ADMIN --> AUTH

    AUTH --> PDP
    COMP --> PDP
    PDP --> CAS
    PDP --> FINOPS
    CAS <--> PG
    FINOPS <--> REDIS
    CAS --> WORM
    WORM --> S3

    PDP --> MQ
    MQ --> ORCH
    ORCH --> ROUTER
    ORCH --> MCP_GW
    ORCH --> SANDBOX
    CAS --> PUB
    PUB --> GIT

    CP --> OTEL
    DP --> OTEL
```

## 3. Piliers d'Architecture

### 3.1 PEP / PDP / PAP

**PAP (Policy Administration Point)** : politiques déclaratives versionnées (schémas AgentSpec / WorkflowSpec, règles SoD, listes agent/*, plafonds FinOps).

**PDP (Policy Decision Point)** : évaluation déterministe côté serveur à partir du contexte authentifié (tenant_id, team, role, run_id, digest d'entrée).

**PEP (Policy Enforcement Point)** : middlewares FastAPI, gardes d'outils MCP et vérifications pré-publication retournant 403 (autorisation/SoD) ou 409 (conflit digest / STALE_DIGEST).

### 3.2 Intégrité CAS (SHA-256) & Anti-TOCTOU

Chaque artefact produit (func_spec, arch_adr, openapi, diff_patch, uat_report) est adressé par son empreinte SHA-256 et lié à base_commit_sha.

Une approbation HITL porte sur (run_id, artifact_sha256, base_commit_sha).

Toute modification du fichier, du diff ou de la branche de base après approbation invalide le jeton d'exécution (409 STALE_DIGEST) et impose un nouveau cycle.

### 3.3 Séparation des Tâches (SoD)

Règle invariante : approver_id != requester_id et approver_id != producer_actor_id lorsque requis par la politique.

Les rôles (product-owner, architect, rssi, tech-lead, qa-lead) proviennent exclusivement des claims vérifiés de l'IdP (Microsoft Entra ID).

### 3.4 Auditabilité WORM & Télémétrie OTel

Chaque événement critique (RUN_REQUESTED, DENY, HITL_APPROVED, ANTI_TOCTOU_MISMATCH, BRANCH_PUBLISHED, FINOPS_CUTOFF) est persisté dans un journal WORM hash-chaîné (prev_hash -> entry_hash) avec worm_seq monotone.

Les spans OpenTelemetry corrèlent trace_id, run_id, tenant_id et worm_entry_hash. Un job de réconciliation vérifie l'absence de trous entre le journal WORM et le SIEM.

### 3.5 FinOps & Routage Hybride

Le Control Plane calcule le budget restant par tenant_id / équipe dans Redis / PostgreSQL avant chaque appel modèle.

Priorité par défaut : inférence locale souveraine (Ollama) ; escalade cloud (Azure OpenAI) soumise au PDP, au masquage PIIGuard et aux plafonds journaliers. En cas de dépassement : coupure ou dégradation déterministe.

---

## 4. Patrons d'Orchestration & Chaîne de Livraison

**Lecture seule (pipeline)** : ex. agent-doc-qa, agent-bi-sql-ro (filtrage ACL, pas de mutation).

**Mutation gouvernée (producer_reviewer)** : ex. agent-dev-patch, agent-tech-arch (génération par Agent 1, critique par Agent 2 sur modèle/prompt distinct, validation humaine HITL).

**Chaîne bout-en-bout (WorkflowSpec)** : règles fonctionnelles (func_sha256) -> architecture (arch_sha256) -> dev & CI sur branche agent/* (code_sha256) -> UAT (uat_report_sha256), avec portes HITL chaînées.

---

## 5. Modes d'Exécution & Concurrence

Multi-utilisateurs sur un même dépôt : isolation par run_id, nommage de branche agent/<slice>-<run_id>-<short_sha>, verrouillage optimiste PostgreSQL et interdiction du force push sur les branches approuvées.

**Mode Split-Plane (Copilot-only)** : lorsque le client ne dispose que de GitHub Copilot sans endpoint API/GPU dédié, Copilot produit le brouillon côté poste (VS Code), puis le soumet au Control Plane pour calcul SHA-256, CI/SAST, SoD, publication agent/* et trace WORM.

---

## 6. Stack Technique Cible

| Couche | Technologies |
|---|---|
| Backend Control Plane | Python, FastAPI, Pydantic v2, gestion uv |
| Orchestration & Agents | LangGraph (adaptateur futur Microsoft Agent Framework), MCP |
| Persistance & Messagerie | PostgreSQL, Redis, RabbitMQ (ou broker managé), S3 + Object Lock (WORM) |
| Frontend | React, TypeScript, Vite, Tailwind CSS, shadcn/ui, gestion pnpm |
| Observabilité & Tests | OpenTelemetry, SIEM, pytest, Vitest, Playwright |

---

## 7. Limites & Hors-Périmètre

- Pas d'exécution autonome de décisions actuarielles, de tarification, d'indemnisation ou de paiements sans moteur déterministe externe.
- Pas de push direct sur main ni de contournement de la SoD via l'API ou l'UI.
- Pas de réutilisation serveur de jetons d'abonnement IDE utilisateurs comme fournisseur d'inférence multi-tenant.