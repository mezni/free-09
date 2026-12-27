Enterprise Agent Platform — Baseline
Objectif
Démontrer la chaîne GitHub Copilot (VS Code) → MCP stdio → Platform API (FastAPI) → politique → standards YAML → agent Python indépendant → audit SQLite.

Cette démo est locale et synchrone. Elle n'utilise ni LLM externe, ni Azure, ni PostgreSQL. Les contrôles sont volontairement simples. Ce n'est pas un scanner de sécurité de production.
Prérequis
- Python 3.12 ou 3.13.
- uv installé et accessible depuis le terminal.
- VS Code avec GitHub Copilot Chat et accès au mode Agent / outils MCP, pour le parcours Copilot.
- Connexion Internet pour installer les dépendances Python et utiliser Copilot.
Vérifier les installations :
python --version
uv --version
Structure
agent-platform/
├── apps/
│   ├── platform-api/
│   │   ├── agents.json
│   │   ├── api.py
│   │   └── service.py
│   └── mcp-gateway/
│       └── mcp_server.py
├── agents/
│   └── code-review/
│       ├── agent.yaml
│       └── review.py
├── config/
│   └── standards/
│       └── enterprise/
│           └── rules.yaml
├── samples/
├── tests/
├── demo_cli.py
├── pyproject.toml
├── uv.lock              # généré au premier uv sync
└── README.md
Installation
Depuis la racine du dépôt :
uv sync
uv sync crée l'environnement virtuel .venv si nécessaire, installe les dépendances déclarées dans pyproject.toml et utilise uv.lock pour obtenir des versions reproductibles.

Pour régénérer le lockfile après une modification volontaire des dépendances :
uv lock
uv sync
Tests automatisés
Depuis la racine du dépôt :
uv run python -m unittest discover -s tests -v
Étape 1 : démarrer la Platform API
Dans un premier terminal, depuis la racine du dépôt :
uv run uvicorn api:app --app-dir apps/platform-api --host 127.0.0.1 --port 8000
Ouvrir http://127.0.0.1:8000/docs pour voir l'API interactive. Vérifier GET /health puis GET /agents.

Laisser ce terminal ouvert : le MCP Gateway et le CLI appellent cette API.
Étape 2 : exécuter sans Copilot
Dans un deuxième terminal, depuis la racine du dépôt :
uv run python demo_cli.py
Résultat attendu : SEC-001 et QUAL-001 pour sample_bad.py, aucun finding pour sample_fixed.py. Les deux exécutions sont conservées dans demo.db.
Étape 3 : connecter GitHub Copilot à MCP
Créer le dossier .vscode et le fichier .vscode/mcp.json à la racine du dossier agent-platform ouvert dans VS Code :
agent-platform/
└── .vscode/
    └── mcp.json
Utiliser uv pour lancer le serveur MCP dans l'environnement du projet. Cela évite de référencer directement le Python situé dans .venv.

Exemple macOS / Linux (remplacer les deux chemins par les chemins absolus de votre machine) :
{
  "servers": {
    "enterprise-agents": {
      "type": "stdio",
      "command": "uv",
      "args": [
        "run",
        "--project",
        "/CHEMIN/ABSOLU/agent-platform",
        "python",
        "/CHEMIN/ABSOLU/agent-platform/apps/mcp-gateway/mcp_server.py"
      ],
      "env": {
        "PLATFORM_API": "http://127.0.0.1:8000"
      }
    }
  }
}
Sous Windows, utiliser le chemin absolu vers uv.exe dans command si uv n'est pas accessible dans le PATH, et adapter les chemins du projet, par exemple C:\\chemin\\agent-platform. Le chemin de l'exécutable uv peut être obtenu avec where uv dans PowerShell ou which uv sous macOS/Linux.

Après avoir enregistré mcp.json :
1. Démarrer la Platform API (étape 1).
2. Dans VS Code, ouvrir la palette de commandes et exécuter MCP: List Servers ou l'action équivalente proposée par votre version de VS Code.
3. Démarrer ou redémarrer enterprise-agents si VS Code le demande.
4. Ouvrir Copilot Chat en mode Agent et vérifier que les outils MCP sont disponibles.
Dans Copilot Chat :
1. « Liste les agents d'entreprise disponibles avec l'outil list_agents. »
2. Ouvrir samples/sample_bad.py, puis demander une revue via invoke_agent en transmettant le contenu du fichier.
3. Vérifier les findings SEC-001 et QUAL-001, ainsi que l'executionId.
4. Ouvrir samples/sample_fixed.py et refaire la revue : aucun finding attendu.
5. Demander get_execution avec l'identifiant reçu pour vérifier la traçabilité.
Important : le MCP reçoit le texte du code fourni par Copilot. Il n'accède pas directement au disque ni à GitHub. Ne transmettre que du code de démonstration non confidentiel.
Étape 4 : démontrer la gouvernance
- apps/platform-api/agents.json définit l'agent publié et sa permission source.read.
- Le service n'accepte que l'utilisateur fictif demo-developer (ce n'est pas une vraie authentification).
- config/standards/enterprise/rules.yaml est lu à chaque exécution.
- Désactiver uniquement QUAL-001 (enabled: false) et relancer uv run python demo_cli.py : le finding TODO disparaît sans modifier le code de l'agent.
- Essayer de désactiver SEC-001 : la plateforme refuse l'exécution car cette règle est obligatoire. Remettre enabled: true ensuite.
Configuration et données locales
- PLATFORM_API : URL de la Platform API utilisée par le MCP Gateway. Valeur par défaut : http://127.0.0.1:8000.
- DEMO_DB : chemin facultatif de la base SQLite. Par défaut, demo.db est créé à la racine du dépôt.
- .venv/ : environnement Python local créé et géré par uv.
- uv.lock : versions résolues des dépendances ; à versionner avec le projet.
Limites et suite
Ce prototype n'est pas prêt pour une utilisation multi-équipes : pas d'OAuth/OIDC, pas de vraie identité déléguée, pas d'isolation forte, pas de contrôle d'accès GitHub, pas de queue/outbox, pas de portail, pas de gestion de secrets. Les sous-processus ne doivent exécuter que des agents de confiance et préapprouvés.