# Agent Platform, MVP1 local

## Installer (Python 3.10+), depuis ce dossier
    python -m venv .venv
    source .venv/bin/activate        # Windows : .venv\Scripts\activate
    pip install -r requirements.txt

## Tester puis lancer
    python tests/smoke.py
    uvicorn agent_platform.main:app --app-dir apps/api/src --host 127.0.0.1 --port 8000
Portail : http://127.0.0.1:8000

## VS Code / Copilot
Ouvrir ce dossier, laisser l'API tourner, démarrer le serveur depuis `.vscode/mcp.json`.
Sous Windows, remplacer la commande par `${workspaceFolder}/.venv/Scripts/python.exe`.
En mode agent : « Utilise invoke_agent sur insurance-contracts pour ajouter le renouvellement ».

## Démo
Voir docs/demo.md. Remise à zéro : arrêter l'API et supprimer data/demo.db.
