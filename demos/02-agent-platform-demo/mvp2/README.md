# Agent Platform : démo avec dépôt bare, connaissances, permissions et 2 agents

## Démarrer (Python 3.10+, Git 2.28+)
    python -m venv .venv
    source .venv/bin/activate        # Windows : .venv\Scripts\activate
    pip install -r requirements.txt
    python tests/smoke.py
    uvicorn app.main:app --host 127.0.0.1 --port 8000
Créer data/ s'il manque. Portail : http://127.0.0.1:8000

## VS Code
Ouvrir ce dossier, démarrer le serveur dans `.vscode/mcp.json` (Windows : `.venv/Scripts/python.exe`).

## Scénario
1. Agent dev-agent : « Ajoute le renouvellement d'un contrat dans renewal.py ».
2. Agent review-agent : « Revois exec-... ».
3. Portail, bob.architect : choisir l'exécution, lire le diff, approuver.
4. `git --git-dir=data/repos/insurance-contracts.git log --all --oneline`
5. Portail, root.admin : retirer dev-agent à app-team, puis redemander dans VS Code (refus).

Remise à zéro : arrêter l'API et supprimer data/.

## Limites
Identités de démonstration (/demo/tokens les donne toutes), local uniquement.
Les deux agents utilisent le même utilisateur : la revue IA est un avis, pas un contrôle indépendant,
et le serveur ne peut pas vérifier quel agent Copilot l'appelle. Dépôt bare local, pas GitHub.
La détection de secrets est un motif simple. Aucun code proposé n'est exécuté ni testé.
