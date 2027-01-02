# Agent Harness — Detailed Architecture

| Métadonnée | Valeur |
|---|---|
| **Document** | `docs2/04-architecture.md` |
| **Statut** | Draft v1 (cible V0/V1, extensible V2) |
| **Date** | 2027-01-01 |
| **Audience** | Architectes, Platform Engineering, RSSI, DSI, Tech Leads |

---

## 1. Objectifs d'architecture

Agent Harness fournit un **Control Plane Zero Trust** pour exécuter des agents IA dans un SI régulé (assurance) sans leur déléguer l'autorité.

### Objectifs

- **Séparation d'autorité** : le Control Plane décide, le Data Plane exécute.
- **Default deny** : aucune action sensible sans policy explicite.
- **Traçabilité forte** : chaque décision/action critique produit une preuve.
- **Intégrité des livrables** : approbations liées à un digest SHA-256 (anti-TOCTOU).
- **Isolation** : tenant/équipe/contexte/réseau strictement bornés.
- **Portabilité** : orchestration/modèles remplaçables (LangGraph aujourd'hui).
- **Adoption progressive** : V0 local, V1 pilote enterprise, V2 scale.

### Non-objectifs

- Le LLM n'est pas un décideur d'accès, d'approbation ou de publication.
- Pas d'écriture directe sur `main`.
- Pas d'exécution d'actions métier irréversibles (paiement, indemnisation) sans système déterministe dédié.
- Pas d'usage de tokens IDE utilisateur comme identité backend multi-tenant.

---

## 2. Principes d'architecture

| Principe | Implémentation |
|---|---|
| **Control Plane / Data Plane split** | Services séparés, interfaces explicites, pas d'accès direct Data Plane -> Git main / secrets / prod |
| **Policy-as-code** | `AgentSpec` / `WorkflowSpec` YAML validés par schéma (Pydantic v2) |
| **Server-side identity** | `tenant_id`, `team`, `roles` dérivés des claims OIDC vérifiés |
| **SoD** | `approver_id != requester_id` (+ règles de rôle par gate) |
| **CAS anti-TOCTOU** | Approbation liée à `(run_id, artifact_sha256, base_commit_sha)` |
| **WORM audit** | Journal append-only hash-chaîné (`prev_hash`, `entry_hash`, `worm_seq`) |
| **Least privilege** | Outils MCP allowlistés, DB read-only pour BI, sandbox sans réseau par défaut |
| **FinOps by design** | Budget vérifié avant appel modèle, fallback local/hard-stop |
| **Observable by default** | OTel traces/logs/métriques corrélées à `run_id` et WORM |

---

## 3. Vue composants (logique)

```mermaid
flowchart TB
    subgraph Clients["Clients / Interfaces"]
        VSC["VS Code Extension\n(run trigger + Split-Plane submit)"]
        PU["Portail User (React)\napp / BI / PO"]
        PA["Portail Admin HITL (React)\nTech Lead / Architecte / RSSI"]
        CI["CI / Webhooks"]
    end

    subgraph CP["Control Plane (FastAPI - Authority)"]
        APIGW["API Gateway / BFF"]
        AUTH["Identity Guard\nOIDC / Entra ID claims"]
        PAP["PAP / Spec Compiler\nAgentSpec + WorkflowSpec\nPydantic v2"]
        PEP["PEP Enforcement\nAPI + MCP + Git publish"]
        PDP["PDP Policy Engine\nRBAC/ABAC/SoD/FinOps rules"]
        RUN["Run Orchestrator Service\nstate machine + idempotency"]
        CAS["CAS Store\nartifact digests + approvals"]
        FIN["FinOps Controller\nquotas/budgets/rates"]
        WORMW["WORM Writer\nhash chain + append-only"]
        PUB["Git Publisher\nagent/* only"]
        AUD["Audit/Export Service"]
    end

    subgraph DP["Data Plane (Bounded Execution)"]
        ORCH["Orchestrator Adapter\nLangGraph (V0/V1)"]
        RAG["Scoped RAG Retriever\nACL tenant/team"]
        ROUTER["Model Router\nOllama local / Azure OpenAI"]
        PIIG["PIIGuard\nmask/detect/redact"]
        MCP["MCP Gateway\nallowlisted tools"]
        SBX["Sandbox Runner\npytest/vitest/sast/linters"]
        GITR["Repo Workspace\nisolated clone/worktree"]
    end

    subgraph Data["Data & Infrastructure"]
        PG[(PostgreSQL\nruns, policies, CAS, audit index)]
        REDIS[(Redis\nquotas, locks, rate limits)]
        MQ[(RabbitMQ\nasync jobs/events)]
        OBJ[(Object Storage WORM\nObject Lock / append-only)]
        VEC[(Vector Index / Doc Store\nscoped namespaces)]
        SIEM[(SIEM / Log Platform)]
        OTel[(OTel Collector)]
        IDP[(Entra ID / OIDC)]
        GIT[(GitHub / Azure DevOps)]
        LLM1[(Ollama local)]
        LLM2[(Azure OpenAI)]
    end

    VSC --> APIGW
    PU --> APIGW
    PA --> APIGW
    CI --> APIGW

    APIGW --> AUTH --> PEP
    PEP <--> PDP
    PEP --> PAP
    PEP --> RUN
    RUN --> CAS
    RUN --> FIN
    RUN --> WORMW
    RUN --> MQ
    RUN --> PUB

    MQ --> ORCH
    ORCH --> RAG
    ORCH --> ROUTER
    ROUTER --> PIIG
    PIIG --> LLM1
    PIIG --> LLM2
    ORCH --> MCP
    MCP --> SBX
    MCP --> GITR
    ORCH --> GITR

    PDP --> PG
    RUN --> PG
    CAS --> PG
    FIN --> REDIS
    WORMW --> PG
    WORMW --> OBJ
    RAG --> VEC
    PUB --> GIT
    AUTH --> IDP

    APIGW --> OTel
    CP --> OTel
    DP --> OTel
    OTel --> SIEM
    WORMW --> SIEM
    AUD --> PG
    AUD --> OBJ
```

---

## 4. Composants détaillés

### 4.1 Control Plane

#### API Gateway / BFF
- Point d'entrée unique (REST/JSON, SSE/WebSocket optionnel pour statut).
- Authentification obligatoire, rate limiting, validation schéma d'entrée.
- Aucun champ d'identité sensible pris depuis le client (le serveur dérive).

#### Identity Guard
- Valide JWT OIDC (signature, issuer, audience, expiration, nonce selon flux).
- Extrait claims normalisés : `subject`, `tenant_id`, `teams`, `roles`, `email`.
- V0 : mock OIDC signé local. V1 : Entra ID.

#### PAP / AgentSpec Compiler
- Charge et valide `AgentSpec` / `WorkflowSpec` (YAML -> Pydantic).
- Refuse les specs non conformes : pas de SoD quand requis, egress non allowlisté, push main, budgets absents, etc.
- Versionne les specs (hash + version).

#### PEP (Policy Enforcement Point)
- Intercepte actions : création run, appel outil MCP, approbation HITL, publish, export audit.
- Construit un contexte de décision et interroge le PDP.
- Applique la décision : `ALLOW`, `DENY`, `CHALLENGE` (optionnel), `STALE_DIGEST`.

#### PDP (Policy Decision Point)
- Moteur déterministe (règles versionnées) combinant RBAC + ABAC.
- Entrées : identité, action, ressource, état run, digests, budget, environnement.
- Sorties : décision + code raison (`SOD_VIOLATION`, `TENANT_MISMATCH`, `FINOPS_BUDGET_EXCEEDED`, etc.).

#### Run Orchestrator Service
- Gère le cycle de vie d'un run (state machine).
- Idempotence sur création/soumission/approbation/publication.
- Émet commandes asynchrones au Data Plane via broker.

#### CAS Store
- Stocke empreintes des artefacts et métadonnées (`artifact_sha256`, `base_commit_sha`, `spec_version`).
- Vérifie la correspondance exacte avant approbation/publication.
- Supporte verrouillage transactionnel (optimiste/pessimiste selon opération).

#### FinOps Controller
- Compteurs par tenant/équipe/run/modèle.
- Contrôles pré-appel (budget restant) et post-appel (consommation réelle).
- Actions : autoriser, dégrader vers local, hard-stop.

#### WORM Writer
- Écrit les événements critiques en append-only.
- Chaîne cryptographique : `entry_hash = SHA256(prev_hash + payload_canonical)`.
- Maintient `worm_seq` monotone et exporte pour SIEM.

#### Git Publisher
- Clone/worktree isolé côté contrôle.
- Crée branche `agent/<slice>-<run_id>-<short_sha>`.
- Vérifie CAS + approbation + CI status avant push.
- Interdit `main` et force-push.

### 4.2 Data Plane

#### Orchestrator Adapter (LangGraph)
- Exécute les patterns autorisés : `pipeline`, `producer_reviewer`, `evaluator_optimizer`.
- Ne possède pas de credentials de publication Git main.
- Remontée d'état/artefacts via API Control Plane.

#### Scoped RAG Retriever
- Index/logique de recherche partitionnés par `tenant_id/team`.
- Filtrage ACL document au moment de la requête (pas seulement à l'indexation).
- Retourne citations/sources pour réponse traçable.

#### MCP Gateway
- Proxy d'outils (repo read, test runner, DB read-only, docs).
- Allowlist de tools par AgentSpec.
- Anti-SSRF, quotas, timeout, audit de chaque appel.

#### Model Router
- Route selon policy : Ollama local (défaut), Azure OpenAI (si autorisé).
- Applique limites tokens/latence/coût.
- Journalise métadonnées modèle (pas de secrets).

#### PIIGuard
- Détection/masquage PII (patterns + règles).
- Mode fail-closed pour escalade cloud.
- Politique configurable par type de donnée/équipe.

#### Sandbox Runner
- Environnement isolé (conteneur/job) pour tests/linters/SAST.
- Pas de réseau par défaut; accès explicitement déclaré.
- CPU/RAM/temps bornés.

---

## 5. Modèle de données (simplifié)

```mermaid
erDiagram
    RUNS ||--o{ RUN_EVENTS : has
    RUNS ||--o{ APPROVALS : has
    RUNS ||--o{ ARTIFACTS : produces
    RUNS ||--o{ TOOL_CALLS : executes
    RUNS ||--o{ WORM_EVENTS : audits
    ARTIFACTS ||--o{ APPROVALS : approved_by
    AGENT_SPECS ||--o{ RUNS : instantiates

    RUNS {
        uuid run_id PK
        string tenant_id
        string team
        string agent_spec_id
        string agent_spec_version
        string requester_subject
        string status
        string base_commit_sha
        string branch_name
        datetime created_at
        datetime updated_at
    }

    ARTIFACTS {
        uuid artifact_id PK
        uuid run_id FK
        string type
        string sha256
        string storage_uri
        string created_by
        datetime created_at
    }

    APPROVALS {
        uuid approval_id PK
        uuid run_id FK
        uuid artifact_id FK
        string gate
        string approver_subject
        string decision
        string reason
        datetime decided_at
    }

    WORM_EVENTS {
        uuid worm_event_id PK
        uuid run_id FK
        bigint worm_seq
        string event_type
        string prev_hash
        string entry_hash
        json payload
        datetime created_at
    }

    TOOL_CALLS {
        uuid tool_call_id PK
        uuid run_id FK
        string tool_name
        string decision
        string reason_code
        datetime created_at
    }

    AGENT_SPECS {
        string agent_spec_id PK
        string version
        string sha256
        json spec
        datetime published_at
    }
```

---

## 6. Machine d'état d'un run

```mermaid
stateDiagram-v2
    [*] --> REQUESTED
    REQUESTED --> POLICY_CHECKED
    POLICY_CHECKED --> DENIED : PEP/PDP deny
    POLICY_CHECKED --> QUEUED : allowed
    QUEUED --> RUNNING
    RUNNING --> ARTIFACT_READY
    RUNNING --> FAILED : execution error
    ARTIFACT_READY --> PENDING_APPROVAL : HITL required
    ARTIFACT_READY --> READY_TO_PUBLISH : no HITL + policy allows
    PENDING_APPROVAL --> APPROVED_CAS : SoD + digest OK
    PENDING_APPROVAL --> REJECTED : human reject
    PENDING_APPROVAL --> STALE_DIGEST : artifact/base changed
    APPROVED_CAS --> READY_TO_PUBLISH
    READY_TO_PUBLISH --> PUBLISHED : CAS recheck + push agent/*
    READY_TO_PUBLISH --> STALE_DIGEST : CAS recheck failed
    DENIED --> [*]
    REJECTED --> [*]
    FAILED --> [*]
    STALE_DIGEST --> [*]
    PUBLISHED --> [*]
```

**Règle clé :** la transition vers `PUBLISHED` refait une vérification CAS, même après `APPROVED_CAS`.

---

## 7. Flux détaillés

### 7.1 Flux A — Run standard (agent-dev-patch)

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Développeur (VS Code)
    participant CP as Control Plane (PEP/PDP/Run)
    participant DP as Data Plane (LangGraph/MCP)
    participant CI as Sandbox CI
    participant HITL as Approbateur (Tech Lead)
    participant Git as Git Publisher
    participant W as WORM/SIEM

    Dev->>CP: Submit run (agent-dev-patch, repo, intent)
    CP->>CP: Auth OIDC + derive tenant/team/roles
    CP->>CP: PDP check (allow? budget? scope?)
    CP->>W: RUN_REQUESTED
    CP->>DP: Dispatch job (run_id, scoped context)
    DP->>DP: Agent 1 produces patch+tests
    DP->>CI: Run tests/lint/SAST
    CI-->>DP: Results
    DP->>DP: Agent 2 reviews
    DP->>CP: Submit artifacts + metadata
    CP->>CP: Compute artifact_sha256 + store CAS
    CP->>W: ARTIFACT_READY
    CP-->>HITL: Approval request (diff + digest)
    HITL->>CP: Approve (run_id, artifact_sha256)
    CP->>CP: SoD check + CAS check
    CP->>W: HITL_APPROVED
    CP->>Git: Publish branch agent/<slice>-<run_id>-<short_sha>
    Git-->>CP: Branch ref
    CP->>W: BRANCH_PUBLISHED
    CP-->>Dev: Status + branch link
```

### 7.2 Flux B — Anti-TOCTOU (refus de publication)

1. Le run produit un artefact `A` avec `sha256 = H(A)`.
2. Le Tech Lead approuve `H(A)` pour `run_id` et `base_commit_sha`.
3. Avant publication, un changement survient (nouveau diff, rebase, modification manuelle) => `H(A')`.
4. Le Publisher refait le calcul et compare au CAS approuvé.
5. Mismatch => statut `STALE_DIGEST`, code `409`, aucun push.
6. WORM enregistre `TOCTOU_BLOCKED` avec les deux digests (ou référence sécurisée).

### 7.3 Flux C — SQL read-only BI (`agent-bi-sql-ro`)

1. Analyste BI envoie une question.
2. PEP/PDP valide rôle `team:bi`, dataset autorisé, budget.
3. RAG scoped récupère le dictionnaire KPI/metadata autorisé.
4. Agent génère SQL.
5. MCP SQL tool valide : `SELECT` only, allowlist tables, limites.
6. Exécution via compte DB read-only.
7. PIIGuard masque les colonnes sensibles avant retour/export.
8. WORM/OTel journalisent la requête (métadonnées, pas données sensibles brutes).

### 7.4 Flux D — Split-Plane Copilot

1. Copilot propose un diff en local.
2. Extension VS Code envoie le diff au Control Plane (pas à Git).
3. Control Plane exécute les mêmes contrôles que UC-02.
4. Seul Agent Harness peut publier sur `agent/*`.

---

## 8. Sécurité (contrôles d'implémentation)

### 8.1 Identité & accès
- OIDC/JWT validation stricte (issuer/audience/exp).
- RBAC par rôle + ABAC par tenant/équipe/ressource/sensibilité.
- Service-to-service mTLS en V1 (SPIFFE/SPIRE possible).
- Secrets dans vault; rotation; jamais en logs.

### 8.2 SoD
- Règle globale : `approver != requester`.
- Règle optionnelle : `approver != producer`.
- Groupes séparés (requester/approver/admin).
- Vérification côté serveur uniquement.

### 8.3 Intégrité
- SHA-256 sur artefacts et specs.
- Revalidation CAS à l'approbation et à la publication.
- Idempotency keys pour éviter doubles publications.

### 8.4 Réseau & exécution
- Sandbox sans egress par défaut.
- MCP gateway allowlist + DNS/IP filtering anti-SSRF (bloque metadata IPs/ranges privés selon policy).
- Timeouts, taille max payload, quotas CPU/RAM.

### 8.5 Données & PII
- Classification des sources (public interne, sensible, PII).
- PIIGuard fail-closed avant cloud.
- Chiffrement en transit (TLS) et au repos.
- Rétention et purge selon policy.

### 8.6 Audit
- WORM append-only + hash chain.
- `worm_seq` monotone, réconciliation SIEM.
- Corrélation `trace_id`, `run_id`, `artifact_sha256`, `worm_event_id`.

---

## 9. Observabilité & audit

| Signal | Outil | Exemple |
|---|---|---|
| Traces | OpenTelemetry | latence run, étape graph, tool call |
| Metrics | OTel/Prometheus | taux deny, temps HITL, coût/run, taux stale digest |
| Logs structurés | JSON logs | reason_code, run_id, tenant_id, actor |
| Audit immuable | WORM + SIEM | HITL_APPROVED, BRANCH_PUBLISHED, TOCTOU_BLOCKED |

**Règles d'observabilité :**
- Pas de PII/secrets dans les spans/logs.
- Tous les refus ont un `reason_code` exploitable.
- Un export audit peut reconstruire le parcours d'un run.

---

## 10. Déploiement

### 10.1 V0 (POC local / single VM)

```mermaid
flowchart LR
    Dev[VS Code / Browser] --> API[FastAPI Control Plane]
    API --> PG[(PostgreSQL)]
    API --> REDIS[(Redis)]
    API --> MQ[(RabbitMQ)]
    MQ --> DP[Data Plane Worker\nLangGraph]
    DP --> OLLAMA[(Ollama local)]
    DP --> SBX[Sandbox Runner]
    API --> GIT[(Git local/remote test)]
    API --> WORM[(Local WORM log store)]
    API --> OTel[OTel Collector]
```

**Caractéristiques :** mock OIDC, pas de cloud requis, WORM local hash-chaîné, Ollama par défaut.

### 10.2 V1 (pilote enterprise Azure / privé)

- Entra ID (OIDC) + RBAC groupes.
- Control Plane/Data Plane séparés (pods/VMs distinctes).
- PostgreSQL managé, Redis, RabbitMQ.
- Object storage avec Object Lock (WORM).
- OTel Collector -> SIEM.
- mTLS inter-services, secrets vault.
- Azure OpenAI optionnel, policy-gated, PIIGuard fail-closed.

### 10.3 V2 (scale)

- Multi-tenant HA, DRP testé.
- Partitionnement index RAG par tenant/équipe.
- Adaptateur Microsoft Agent Framework.
- Catalogue AgentSpecs gouverné (10-14).

---

## 11. CI/CD et qualité

| Couche | Contrôles |
|---|---|
| **Specs** | Validation schema AgentSpec/WorkflowSpec, policy lint |
| **Backend** | `pytest` unit/integration, tests adversariaux (SoD, TOCTOU, tenant isolation, SSRF) |
| **Frontend** | `vitest`, `playwright` parcours HITL |
| **Sécurité** | SAST, dependency scan, secret scan |
| **Release** | image signing/provenance (V1+), migration DB contrôlée |
| **Runtime** | smoke tests, vérification WORM chain, SIEM reconciliation |

---

## 12. Décisions d'architecture (résumé ADR)

| Décision | Choix | Justification |
|---|---|---|
| Autorité | Control Plane déterministe | Éviter l'autorité implicite du LLM |
| Orchestration V0 | LangGraph | Mature pour graphes/HITL/checkpoints |
| API backend | FastAPI + Pydantic v2 | Typage, validation, vitesse d'implémentation |
| UI | React + TS + Vite + shadcn/ui | Portails admin/user rapides et maintenables |
| Audit | WORM hash-chaîné | Preuve immuable et vérifiable |
| Publication | Git publisher dédié `agent/*` | Contrôle centralisé, pas de push direct |
| Modèles | Ollama local first | Souveraineté/coût; cloud en option |
| Policy | RBAC+ABAC + default deny | Granularité SI entreprise |

---

## 13. Limites et évolutions

**Limites V0 :** mock OIDC, WORM local, sandbox simplifiée, un seul orchestrateur.  
**Évolutions V1 :** Entra ID, mTLS, Object Lock, SIEM reconciliation, FinOps durci.  
**Évolutions V2 :** multi-tenant HA, MAF adapter, catalogue 10-14 AgentSpecs, audit pack automatisé.
