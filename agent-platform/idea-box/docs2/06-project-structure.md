# Agent Harness — Project Structure (Proposed)

| Métadonnée | Valeur |
|---|---|
| **Document** | `docs2/06-project-structure.md` |
| **Statut** | Draft v1 (proposition de structure monorepo) |
| **Date** | 2027-01-01 |
| **Audience** | Architecture, Platform Engineering, Backend, Frontend, DevOps, Security |

---

## 1. Objectif

Cette structure propose une organisation **monorepo** pour Agent Harness, adaptée à :

- un **Control Plane** (API gouvernée),
- un **Data Plane** (workers d'exécution d'agents),
- un **publisher Git** contrôlé,
- une **MCP gateway** policy-gated,
- un **portail web** (admin/user),
- des **contrats partagés** (API/worker/portal),
- des **contrôles de sécurité** (SoD, CAS/anti-TOCTOU, RLS, audit WORM).

Le principe clé : **séparer clairement autorité (Control Plane) et exécution (Data Plane)**.

---

## 2. Arborescence proposée

```text
agent-platform/
├── apps/
│   ├── api/
│   │   ├── pyproject.toml
│   │   ├── Dockerfile
│   │   └── src/agent_platform/
│   │       ├── main.py              # assemble les routers, middleware, lifecycle
│   │       ├── settings.py          # config typée (Pydantic BaseSettings)
│   │       ├── deps.py              # auth, user, team/tenant, session DB, RLS context
│   │       ├── db.py                # engine, sessionmaker, transactions
│   │       ├── core/
│   │       │   ├── security.py      # JWT/OIDC, signatures, primitives crypto
│   │       │   ├── permissions.py   # RBAC/ABAC, SoD, helpers d'autorisation
│   │       │   ├── pagination.py    # pagination/cursor/tri communs
│   │       │   ├── errors.py        # exceptions métier -> codes HTTP/raison
│   │       │   ├── idempotency.py   # clés d'idempotence, déduplication
│   │       │   ├── audit.py         # hash chain WORM, helpers d'événements
│   │       │   └── clock.py         # abstraction temps (tests déterministes)
│   │       └── modules/
│   │           ├── identity/        # router, service, schemas, models, repo
│   │           ├── teams/           # router, service, schemas, models, repo
│   │           ├── agents/          # catalogue, versions, manifestes
│   │           ├── agent_registry/  # registre central (discovery, ownership, versioning, lifecycle)
│   │           ├── executions/
│   │           │   ├── router.py    # HTTP + endpoint SSE (/events)
│   │           │   ├── service.py   # logique métier (seul point d'entrée externe)
│   │           │   ├── schemas.py   # DTOs Pydantic (requêtes/réponses API)
│   │           │   ├── models.py    # entités ORM
│   │           │   ├── repo.py      # accès DB (privé au module)
│   │           │   ├── events.py    # flux SSE (Last-Event-ID, reconnexion)
│   │           │   ├── outbox.py    # écriture transactionnelle outbox_events
│   │           │   └── queue.py     # relay/dispatch vers worker
│   │           ├── approvals/       # SoD, digest d'artefact/diff, révocation
│   │           ├── policies/        # règles, guardrails, évaluation
│   │           └── audit/           # chaîne de hash, vérification d'intégrité
│   │
│   ├── worker/
│   │   ├── pyproject.toml
│   │   ├── Dockerfile
│   │   └── src/agent_worker/
│   │       ├── main.py              # boucle/entrypoint, healthcheck, shutdown propre
│   │       ├── settings.py
│   │       ├── runner.py            # orchestration d'une exécution
│   │       ├── api_client.py        # appels internes API (lease, heartbeat, events)
│   │       ├── engine/
│   │       │   └── copilot.py       # runtime d'exécution de l'agent
│   │       ├── sandbox/
│   │       │   ├── base.py          # interface commune
│   │       │   ├── docker.py        # dev / local
│   │       │   └── aca.py           # Azure Container Apps (prod)
│   │       └── tool_broker/
│   │           ├── allowlist.py     # filtrage strict des outils autorisés
│   │           └── tokens.py        # émission/validation jetons courts (short-lived)
│   │
│   ├── publisher/
│   │   ├── pyproject.toml
│   │   ├── Dockerfile
│   │   └── src/publisher/
│   │       ├── main.py              # écoute des jobs de publication approuvés
│   │       ├── verify.py            # vérification approbation SoD + hash du diff
│   │       ├── idempotency.py       # clés d'idempotence (anti double-publication)
│   │       └── github.py            # PR / commit / status checks
│   │
│   ├── mcp-gateway/
│   │   ├── pyproject.toml
│   │   ├── Dockerfile
│   │   └── src/mcp_gateway/
│   │       ├── server.py            # serveur MCP
│   │       ├── auth.py              # auth/authz par tenant/équipe + scopes + rate-limit
│   │       ├── api_client.py        # client vers l'API interne
│   │       └── tools.py             # exposition des outils autorisés
│   │
│   └── portal/
│       ├── package.json
│       ├── Dockerfile
│       └── src/
│           ├── app/                 # routes, layout, providers
│           ├── features/
│           │   ├── dashboard/
│           │   ├── agents/
│           │   ├── executions/      # consommation SSE + reconnexion
│           │   ├── approvals/
│           │   ├── teams/
│           │   └── audit/
│           └── shared/
│               ├── api/             # client typé généré depuis OpenAPI
│               └── components/
│
├── packages/
│   ├── contracts/                   # contrats wire partagés (API ↔ worker ↔ MCP ↔ portal)
│   │   └── src/agent_contracts/
│   │       ├── executions.py        # statuts, commandes worker, idempotency_key
│   │       ├── events.py            # schémas SSE (type, seq/id, payload)
│   │       └── approvals.py         # digests, preuves SoD
│   ├── agent-sdk/                   # SDK pour auteurs d'agents
│   │   └── src/agent_sdk/
│   │       ├── contracts.py
│   │       ├── manifest.py
│   │       └── hooks.py
│   └── telemetry/                   # OpenTelemetry, logs structurés, correlation IDs
│       └── src/agent_telemetry/
│           └── tracing.py
│
├── agents/
│   ├── code-review/                 # agent.yaml, src/, tests/
│   ├── security/                    # agent.yaml, src/, tests/
│   └── python-api/                  # agent.yaml, src/, tests/
│
├── config/
│   ├── standards/
│   │   ├── enterprise/
│   │   └── teams/
│   ├── policies.yaml
│   └── quality-gates.yaml
│
├── evals/
│   ├── datasets/
│   └── runners/                     # exécution reliée à quality-gates.yaml
│
├── database/
│   ├── migrations/
│   ├── roles.sql                    # séparation migration / runtime (sans BYPASSRLS)
│   ├── rls.sql                      # policies multi-tenant
│   └── seed/                        # dev/test uniquement (jamais en prod)
│
├── infra/
│   └── azure/                       # Bicep/Terraform (ACA, Postgres, Key Vault, etc.)
│
├── tests/
│   ├── architecture/                # règles d'imports (ex: bloquer modules.*.repo)
│   ├── contracts/                   # compatibilité schémas API ↔ worker ↔ portal
│   ├── integration/
│   ├── security/                    # isolation RLS, bypass tool_broker, SoD
│   └── e2e/
│
├── docs/
│   ├── product.md
│   ├── architecture.md
│   ├── build-plan.md
│   └── adr/
│       ├── 001-outbox-and-idempotency.md
│       ├── 002-worker-tool-broker-boundary.md
│       ├── 003-sod-approval-proof-before-publish.md
│       └── 004-rls-multi-tenant-strategy.md
│
├── .github/
│   └── workflows/
│       ├── ci.yml                   # lint, tests, architecture, contracts, evals
│       ├── security.yml             # SAST, secrets, deps, container scan
│       └── deploy.yml
│
├── docker-compose.yml
├── pyproject.toml                   # workspace uv
├── uv.lock
├── Makefile
├── .env.example
└── README.md
```

---

## 3. Rôle des dossiers principaux

### `apps/api` (Control Plane)
- Point d'autorité : authentification, policy evaluation (PEP/PDP), gestion des runs, approvals, audit.
- Expose les API HTTP/SSE consommées par le portail, la CLI/IDE et les services internes.
- Contient la logique métier et les règles de transition d'état.

### `apps/api/src/agent_platform/core/` (socle transverse)
- Primitives partagées et déterministes : sécurité (JWT/OIDC/crypto), permissions/SoD, pagination, erreurs normalisées, idempotence, audit hash-chain, horloge.
- Utilisé par les modules (`identity`, `executions`, `approvals`, etc.) pour éviter la duplication de logique sensible.
- Aucune logique métier spécifique à un domaine (la logique métier reste dans `modules/*/service.py`).

### `apps/api/src/agent_platform/modules/agent_registry/`
- Registre central des agents/AgentSpecs : enregistrement, découverte, ownership, lifecycle (draft/active/deprecated), versioning et métadonnées de conformité.
- Source de vérité côté API pour savoir quel agent est autorisé, par qui, et dans quel contexte (tenant/équipe/phase).

### `apps/worker` (Data Plane)
- Exécute les jobs d'agent en environnement borné.
- N'a pas d'autorité de publication finale : il appelle l'API pour remonter statuts/artefacts.
- Utilise un **tool broker** (allowlist + jetons courts) pour limiter les capacités.

### `apps/publisher`
- Service dédié à la publication Git (PR/branch) après validation.
- Vérifie l'approbation SoD et le hash du diff/artefact avant toute action.
- Idempotent pour éviter les doubles publications.

### `apps/mcp-gateway`
- Expose des outils MCP de manière sécurisée (authN/authZ, scopes, rate-limit).
- Point de contrôle réseau/outil entre les agents et les systèmes externes.

### `apps/portal`
- Interface web (React/Vite ou équivalent) pour dashboard, exécutions, approvals, audit.
- Consomme l'API typée (OpenAPI) et les événements SSE.

### `packages/contracts`
- Contrats partagés (statuts, événements, payloads, preuves d'approbation).
- Évite les divergences entre API, worker, MCP gateway et portail.

### `packages/agent-sdk`
- SDK pour créer des agents conformes (manifest, hooks, contrats).
- Réduit le couplage entre auteurs d'agents et internals de la plateforme.

### `packages/telemetry`
- Instrumentation OpenTelemetry, logs structurés, corrélation (`run_id`, `trace_id`, etc.).

### `agents/`
- Implémentations d'agents (ex: code-review, security, python-api).
- Chaque agent possède son `agent.yaml`, son code et ses tests.

### `config/`
- Standards enterprise/équipe, policies, quality gates.
- Source de configuration gouvernée (versionnée).

### `database/`
- Migrations, rôles DB, policies RLS, seeds de dev/test.
- Sépare clairement droits de migration/runtime.

### `infra/`
- IaC (Azure en exemple) : compute, DB, secrets, réseau, observabilité.

### `tests/`
- Tests d'architecture, contrats, intégration, sécurité, E2E.
- Sert de garde-fou CI (pas seulement tests unitaires).

---

## 4. Frontières d'autorité (règle d'architecture)

| Composant | Peut | Ne peut pas |
|---|---|---|
| **API (Control Plane)** | Décider (policy, SoD, état, audit), ordonner publication | Exécuter du code agent arbitraire dans sandbox |
| **Worker (Data Plane)** | Exécuter un run, produire artefacts, appeler outils autorisés | Approuver/publier en contournant l'API/policy |
| **Publisher** | Publier après preuve valide (SoD + hash) | Publier sans approbation valide / hors scope |
| **MCP Gateway** | Exposer outils autorisés et tracer les appels | Ouvrir accès réseau/outils non allowlistés |
| **Portal** | Afficher et déclencher actions API | Être source d'autorité sécurité |

---

## 5. Conventions recommandées

### Python (API/worker/publisher/mcp)
- Packaging par `pyproject.toml` (workspace `uv`).
- Modules métier en couches légères : `router -> service -> repo`.
- `schemas.py` pour DTOs, `models.py` pour ORM, `service.py` pour règles.
- Contrats partagés dans `packages/contracts` (pas de duplication).

### Frontend (portal)
- Organisation par `features/` (métier) + `shared/` (technique).
- Client API typé généré depuis OpenAPI.
- Gestion SSE/reconnexion centralisée dans `features/executions`.

### Sécurité & gouvernance
- RLS multi-tenant activée côté DB + contrôle applicatif.
- SoD enforced côté service (pas côté UI uniquement).
- Hash d'artefact/diff vérifié avant approbation/publish.
- Journal d'audit append-only / hash-chained.

---

## 6. Mapping avec la documentation produit

| Besoin (docs2) | Emplacement structure |
|---|---|
| Control Plane / PEP-PDP / runs | `apps/api/src/agent_platform/modules/` |
| Registre d'agents (catalogue/lifecycle/ownership) | `apps/api/src/agent_platform/modules/agent_registry/` |
| Exécution agent bornée | `apps/worker/` |
| MCP policy-gated | `apps/mcp-gateway/` |
| Publication contrôlée Git | `apps/publisher/` |
| Portail admin/user | `apps/portal/` |
| Contrats partagés | `packages/contracts/` |
| AgentSpec / agents | `agents/` + `packages/agent-sdk/` |
| Audit / RLS / migrations | `database/` + `apps/api/modules/audit/` |
| Evals / quality gates | `evals/` + `config/quality-gates.yaml` |
| ADR / architecture | `docs/adr/` |

---

## 7. Variante V0 (si on veut démarrer plus petit)

Pour un POC rapide, on peut fusionner temporairement :

- `apps/publisher` dans `apps/api` (module `publisher/`) tant que le volume est faible,
- `apps/mcp-gateway` dans `apps/api` (module `mcp/`) si peu d'outils,
- `apps/worker` en process simple sans ACA.

Mais garder **les frontières logiques** et les contrats dès le départ pour faciliter le split V1.
