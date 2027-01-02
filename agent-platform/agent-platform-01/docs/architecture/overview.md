# Architecture logique

## 1. Vue d'ensemble

```mermaid
flowchart TB
    VS[VS Code Extension]
    API[FastAPI Backend]
    DB[(SQLite)]
    POL[Policy Engine]
    EX[Execution Service]
    Q[(Execution table / shared queue)]
    W[Python Worker]
    SDK[GitHub Copilot SDK]
    GH[GitHub API / GitHub tools]
    AP[Approval Service]

    VS -->|HTTPS local / JSON| API
    API --> EX
    API --> AP
    API --> POL
    EX --> DB
    EX --> Q
    W -->|poll / claim| Q
    W --> SDK
    SDK --> GH
    W --> POL
    POL --> AP
    AP --> DB
    API --> DB
    W --> DB
```

## 2. Responsabilités

| Composant | Responsabilité | Ne doit pas |
|---|---|---|
| VS Code Extension | UX, commandes et affichage | Appeler directement GitHub pour exécuter l'agent |
| FastAPI | Authentification, validation, orchestration API | Exécuter les tâches longues dans les handlers |
| Execution Engine | Cycle de vie, claim, reprise et état | Dépendre d'une queue mémoire inaccessible au worker |
| SQLite | Persistance MVP | Être exposée directement à l'extension |
| Worker | Exécuter les jobs | Faire confiance aux arguments non validés |
| Copilot SDK | Conversation et orchestration agent | Recevoir des permissions globales implicites |
| GitHub connector/tools | Accès GitHub | Connaître les modèles SQLAlchemy |
| Policy Engine | Autoriser, bloquer ou demander approbation | Être contourné par un chemin alternatif |
| Approval Service | Validation humaine traçable | Autoriser le replay ou la modification d'action |

## 3. Frontières de processus

Le backend et le worker sont deux processus. Une `asyncio.Queue` créée dans le processus FastAPI n'est pas partagée avec un worker distinct.

Pour le MVP recommandé :
- le backend écrit une exécution `queued` dans SQLite ;
- le worker interroge périodiquement les exécutions disponibles ;
- le worker effectue un claim atomique avec un verrou logique / statut ;
- le worker met à jour le statut et le résultat ;
- les transitions sont validées en base.

Pour une version plus robuste, remplacer le polling SQLite par un broker durable. Ne pas prétendre qu'une queue en mémoire relie deux processus.

## 4. Flux d'exécution

1. L'extension appelle `POST /executions`.
2. L'API authentifie l'utilisateur et vérifie l'appartenance à la team.
3. Le service capture un snapshot de la version de l'agent.
4. L'exécution est persistée en `queued`.
5. Le worker claim l'exécution.
6. Le worker démarre une session Copilot avec des outils explicitement configurés.
7. Avant chaque outil, le Policy Engine évalue l'action.
8. `deny` bloque ; `approval` crée une demande et place l'exécution en attente ; `allow` autorise.
9. Après approbation, le worker reprend et revérifie l'action.
10. Le résultat est persisté et présenté dans VS Code.

## 5. États d'exécution

```mermaid
stateDiagram-v2
    [*] --> queued
    queued --> running
    running --> waiting_approval
    waiting_approval --> queued: approved / resume
    waiting_approval --> cancelled: rejected
    waiting_approval --> cancelled: expired
    running --> completed
    running --> failed
    queued --> cancelled
    completed --> [*]
    failed --> [*]
    cancelled --> [*]
```

Définir explicitement les transitions permises dans le service métier. Un statut ne doit pas être modifiable arbitrairement par une route.
