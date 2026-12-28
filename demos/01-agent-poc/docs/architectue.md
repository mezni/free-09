# Architecture Specification — POC Local (Docker) → Cible Azure

## 1. Vue d'ensemble du flux

```text
[VS Code]
   │  (.vscode/mcp.json)
   ▼
[mcp-gateway]  ──(Auth + outils: git_pr, bi_query)──▶  [control-plane (FastAPI)]
                                                          │
                         ┌────────────────────────────────┼───────────────────────────────┐
                         ▼                                ▼                               ▼
                   [guardrails.py]                   [audit.py]                      [adapters/]
            (Default Deny, PII, LIMIT SQL)    (Append-only JSONL / WORM)    (git_adapter / bi_adapter)
                                                                                          │
                                                                         ┌────────────────┴────────────────┐
                                                                         ▼                                 ▼
                                                              [git-bare / Runner isolé]           [db-bi (Postgres mock)]
                                                              (--network=none --read-only)            (Read-only SQL)
```

## 2. Correspondance Local (Docker) → Cible Azure

| Composant | Local (Docker Compose) | Cible Azure |
| :--- | :--- | :--- |
| **Gateway MCP** | `mcp-gateway` (Python / MCP) | Azure Container Apps (VNet privé) |
| **Control Plane** | `control-plane` (FastAPI / `uv`) | Azure Container Apps |
| **Identité & Auth** | Header mock / JWT local (`auth.py`) | Microsoft Entra ID + Managed Identity |
| **Secrets** | `.env` local (non commité) | Azure Key Vault |
| **Audit WORM** | PostgreSQL + fichier JSONL hashé | PostgreSQL Flexible + Azure Blob Storage (Immutable) |
| **Cible App** | Dépôt `git-bare` local | GitHub Enterprise |
| **Cible BI** | PostgreSQL / DuckDB (données mockées) | Azure SQL / Microsoft Fabric (read-only) |
| **Observabilité** | OpenTelemetry → console / Jaeger | OpenTelemetry → Azure Monitor |

## 3. Structure du dépôt

```text
agent-poc/
├── docker-compose.yml              # Orchestration locale
├── .env.example                    # Variables locales (remplacées par Key Vault sur Azure)
├── pyproject.toml                  # Dépendances workspace (uv)
├── apps/
│   ├── mcp-gateway/                # Serveur MCP exposé à VS Code
│   │   ├── Dockerfile
│   │   └── src/mcp_gateway/
│   │       ├── server.py           # Outils MCP (git_pr, bi_query)
│   │       └── client.py           # Appel HTTP authentifié vers control-plane
│   └── control-plane/              # API de gouvernance & exécution
│       ├── Dockerfile
│       └── src/agent_platform/
│           ├── main.py             # Endpoints /health, /runs, /mcp
│           ├── auth.py             # Validation JWT local / RBAC-ABAC
│           ├── guardrails.py       # Default Deny, LIMIT SQL, redaction PII
│           ├── audit.py            # Logs append-only + hash + trace_id
│           └── adapters/
│               ├── git_adapter.py  # Interface Git (local -> GitHub)
│               └── bi_adapter.py   # Interface BI (mock -> Azure SQL/Fabric)
├── worker/
│   └── isolated_pytest.py          # Runner de tests (--network=none --read-only)
├── config/
│   ├── agents/                     # AgentSpec (agent-dev.yaml, agent-bi.yaml)
│   └── guardrails/
│       └── runtime-rules.yaml      # Règles de blocage déterministes
├── infra/
│   ├── git-bare/                   # Dépôt Git local simulé
│   └── scripts/
│       └── demo_flow.sh            # Smoke test des 3 scénarios
├── tests/
│   └── test_poc_acceptance.py      # Tests d'acceptation (403, WORM, isolation)
└── .vscode/
    └── mcp.json                    # Déclaration du serveur MCP pour VS Code
```

## 4. Principes de sécurité (Non négociables)

* **Zero Trust & Least Privilege** : aucun secret stocké dans le prompt ou côté client. Les adapters obtiennent leurs accès via `.env` en local et via Managed Identity / Key Vault sur Azure.
* **Default Deny** : toute action ou requête non explicitement autorisée par `runtime-rules.yaml` est rejetée en `403`.
* **Isolation d'exécution** : le runner applicatif tourne en `--network=none --read-only`.
* **Traçabilité** : chaque appel (`ALLOW` ou `DENY`) génère une entrée append-only chaînée (hash) et un span OpenTelemetry avec `trace_id`.
