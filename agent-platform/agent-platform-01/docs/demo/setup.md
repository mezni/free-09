# Installation et lancement local

## Prérequis
- Python 3.11+ (à confirmer selon la version du SDK retenue).
- `uv`.
- Node.js et npm.
- VS Code.
- Accès GitHub et authentification Copilot SDK.
- Git.

## Variables d'environnement

Créer `.env` depuis `.env.example`. Exemple indicatif :

```dotenv
APP_ENV=local
API_HOST=127.0.0.1
API_PORT=8000
DATABASE_URL=sqlite+aiosqlite:///./data/agent_platform.db
GITHUB_TOKEN=
GITHUB_API_URL=https://api.github.com
COPILOT_MODEL=auto
```

Ne pas commiter le fichier `.env`.

## Installation des dépendances

```bash
cd backend && uv sync
cd ../worker && uv sync
cd ../mcp-gateway && uv sync
cd ../vscode-extension && npm install && npm run compile
```

Les commandes supposent que chaque package possède un `pyproject.toml` ou `package.json` valide.

## Démarrage
Dans des terminaux séparés, pendant le développement :

```bash
# Terminal 1
cd backend
uv run uvicorn api.main:app --reload --host 127.0.0.1 --port 8000
```

```bash
# Terminal 2
cd worker
uv run python -m worker.main
```

Lancer le MCP Gateway uniquement si le worker et le Copilot SDK sont réellement configurés pour l'utiliser.

## Vérifications
- `GET http://127.0.0.1:8000/health`
- `http://127.0.0.1:8000/docs`
- Vérifier les logs backend et worker.
- Vérifier que le worker claim un job créé par l'API.

## Extension VS Code
```bash
cd vscode-extension
npm install
npm run compile
```
Ouvrir le dossier dans VS Code puis appuyer sur `F5` pour lancer l'Extension Development Host.

## Arrêt
Arrêter les processus avec `Ctrl+C`. Les scripts PID proposés dans les échanges sont des squelettes ; vérifier les PID, enfants et arrêts gracieux avant de les utiliser en démonstration.

## Dépannage

| Symptôme | Vérification |
|---|---|
| API inaccessible | Port, processus, `/health` |
| Worker ne prend pas le job | DB partagée, statut `queued`, logique de polling/claim |
| SDK ne démarre pas | Version Python, installation, authentification et logs expurgés |
| Outil GitHub absent | Vérifier qu'il est explicitement exposé au SDK |
| 401/403 GitHub | Token, scopes et accès au repository |
| Approbation ne reprend pas | Transition atomique vers `queued`, worker polling |
| Extension ne compile pas | `tsconfig`, versions Node/TypeScript, types VS Code |
