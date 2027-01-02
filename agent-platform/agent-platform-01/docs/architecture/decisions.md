# Décisions d'architecture et points à confirmer

## ADR-001 — Monolithe modulaire FastAPI
**Décision :** commencer avec un backend FastAPI organisé par modules métier.  
**Raison :** simplicité de développement et de débogage pour une démo locale.  
**Conséquence :** conserver des frontières strictes pour permettre une extraction ultérieure.

## ADR-002 — SQLite pour le MVP
**Décision :** SQLite local.  
**Raison :** zéro service externe à installer.  
**Limites :** concurrence d'écriture, verrouillage et montée en charge limités. Utiliser des transactions courtes et un claim atomique du job.

## ADR-003 — Worker séparé
**Décision :** processus Python indépendant du backend.  
**Conséquence :** utiliser une file persistée/transport partagé. Une `asyncio.Queue` locale au backend ne communique pas avec le worker.

## ADR-004 — GitHub comme intégration initiale
**Décision :** GitHub API et/ou outils MCP explicitement branchés.  
**Conséquence :** définir précisément quel adaptateur le Copilot SDK utilise. La présence d'un connecteur HTTP dans le backend ne le rend pas automatiquement accessible au SDK.

## ADR-005 — GitHub Copilot SDK dans le worker
**Décision :** le worker héberge les sessions agent.  
**Conséquence :** vérifier la version installée, les signatures Python, les options de session et les mécanismes de permission dans la documentation officielle correspondante. Ne pas accorder automatiquement toutes les permissions.

## ADR-006 — Approval obligatoire pour les écritures
**Décision :** lecture autorisée selon allowlist ; écriture contrôlée ; opérations destructives refusées par défaut.  
**Conséquence :** les outils doivent passer par un garde-fou commun non contournable.

## Points à confirmer avant implémentation
1. Contrats exacts des endpoints et conventions d'erreur.
2. Authentification complète (JWT ou session) et stratégie de stockage des secrets.
3. Mécanisme de claim atomique des jobs SQLite.
4. API exacte du GitHub Copilot SDK Python de la version retenue.
5. Exposition des outils GitHub au SDK : MCP server, custom tools ou adaptateur.
6. Comportement de reprise après approbation.
7. Idempotence et gestion des retries.
8. Packaging/compatibilité des versions Python, Node et VS Code.
