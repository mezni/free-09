# Packages et structure du repository

## Structure cible

```text
agent-platform/
├── backend/
│   ├── pyproject.toml
│   ├── uv.lock
│   ├── src/api/
│   │   ├── main.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── database.py
│   │   │   ├── security.py
│   │   │   ├── logging.py
│   │   │   └── exceptions.py
│   │   ├── shared/
│   │   │   ├── dependencies.py
│   │   │   └── schemas/
│   │   └── modules/
│   │       ├── identity/
│   │       ├── teams/
│   │       ├── agents/
│   │       ├── integrations/
│   │       │   └── connectors/github.py
│   │       ├── executions/
│   │       ├── approvals/
│   │       └── policies/
│   └── tests/
│       ├── unit/
│       ├── integration/
│       ├── security/
│       ├── architecture/
│       └── e2e/
├── worker/
│   ├── pyproject.toml
│   └── src/worker/
│       ├── main.py
│       ├── consumer.py
│       ├── executor.py
│       ├── storage.py
│       └── agents/copilot_agent.py
├── mcp-gateway/
│   ├── pyproject.toml
│   └── src/mcp_gateway/
│       ├── main.py
│       ├── registry.py
│       ├── permissions.py
│       └── servers/
├── vscode-extension/
│   ├── package.json
│   ├── tsconfig.json
│   └── src/
│       ├── extension.ts
│       ├── api/
│       ├── commands/
│       └── views/
├── scripts/
├── docs/
├── .env.example
├── .gitignore
└── README.md
```

## Packages Python recommandés

### Backend
- `fastapi`
- `uvicorn`
- `sqlalchemy`
- `aiosqlite`
- `pydantic-settings`
- `httpx`
- `pwdlib[argon2]` ou une bibliothèque de hachage maintenue
- `alembic` dès que le schéma doit évoluer de façon reproductible
- `pytest`, `pytest-asyncio`, `httpx` pour les tests
- `ruff` pour lint/format

### Worker
- `github-copilot-sdk`
- `sqlalchemy` / driver SQLite si le worker lit la file persistée
- `httpx` si des appels HTTP directs sont nécessaires
- `pytest`, `pytest-asyncio`, `ruff`

### VS Code Extension
- `typescript`
- `@types/node`
- `@types/vscode`
- `@vscode/vsce`
- un framework de test compatible VS Code (Mocha ou Vitest selon le montage choisi)

## Règles de dépendance

```text
router → service → repository → database
worker → application services / ports → adapters
github connector → HTTP client (pas de dépendance aux modèles ORM)
vscode extension → API HTTP (pas d'accès direct à SQLite)
```

- Éviter les imports circulaires entre modules.
- Définir les contrats inter-modules via services ou interfaces.
- Le worker ne doit pas importer les routers FastAPI.
- Le MCP Gateway reste optionnel tant que son intégration n'est pas opérationnelle.
