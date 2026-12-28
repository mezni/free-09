# Agent Harness — POC Docker → Azure (App & BI)

POC local d'automatisation gouvernée pour équipes **App** (`agent-dev`) et **BI** (`agent-bi`) via **VS Code (MCP)**, avec approche **Default Deny**, masquage PII, anti-TOCTOU (`409`), audit WORM chaîné SHA-256 et adaptateurs prêts pour la promotion Azure.

## Prérequis
- Docker & Docker Compose
- Python 3.11+ & `uv`
- VS Code (support MCP via `.vscode/mcp.json`)

## Démarrage rapide
```bash
cp .env.example .env
uv sync --dev
docker compose up -d --build

Vérification de santé :

Control Plane : http://localhost:8000/health
MCP Gateway : http://localhost:8080/health (GET /mcp/tools → git_pr, bi_query)
Tests & validation
# Lint + tests d'acceptance (Default Deny, 403 SQL/secret, 409 anti-TOCTOU, chaîne WORM)
uv run ruff check .
uv run pytest -q tests/test_poc_acceptance.py

# Runner pytest isolé (--network=none --read-only)
uv run python worker/isolated_pytest.py --repo . --target tests
Démo & réinitialisation
# Joue les scénarios nominaux (BI read-only + PII, App PR-only) et le blocage 403
./infra/scripts/demo_flow.sh

# Remet à zéro les volumes (audit WORM, db-bi mock, git-bare) et relance la stack
./infra/scripts/reset_demo.sh
Promotion Azure

Basculer ENVIRONMENT=azure et fournir les variables correspondantes (AZURE_ENTRA_TENANT_ID, AZURE_ENTRA_AUDIENCE, AZURE_KEYVAULT_URL, AZURE_BLOB_ACCOUNT_URL, AZURE_BLOB_AUDIT_CONTAINER). Les contrats d'adaptateurs se trouvent dans apps/control-plane/src/agent_platform/adapters.py et factory.py.
