# Diagrammes de séquence

## S1 — Lancement d'une exécution

```mermaid
sequenceDiagram
    actor User
    participant VS as VS Code
    participant API as FastAPI
    participant Auth as Auth/Team Service
    participant Exec as Execution Service
    participant DB as SQLite
    participant Worker

    User->>VS: Sélectionne agent et saisit prompt
    VS->>API: POST /executions
    API->>Auth: Authentifier + vérifier team
    Auth-->>API: Identité et membership valides
    API->>Exec: create_execution()
    Exec->>DB: Lire version agent + enregistrer snapshot
    Exec->>DB: Insérer execution queued
    DB-->>Exec: execution_id
    Exec-->>API: Execution DTO
    API-->>VS: 201 Created
    Worker->>DB: Poll + claim execution
    DB-->>Worker: Job claimé
    Worker->>Worker: Exécuter l'agent
```

## S2 — Action nécessitant approbation

```mermaid
sequenceDiagram
    participant W as Worker
    participant P as Policy Engine
    participant A as Approval Service
    participant DB as SQLite
    actor U as Approver
    participant API as FastAPI
    participant GH as GitHub

    W->>P: evaluate(tool, args, context)
    P-->>W: approval_required
    W->>A: create approval request
    A->>DB: Persist action + args + hash + expiry
    A->>DB: Execution = waiting_approval
    W-->>W: Stoppe le traitement courant / libère le worker
    U->>API: Consulte les approbations
    API->>DB: Lire demande
    DB-->>API: Demande pending
    API-->>U: Détails de l'action
    U->>API: POST approve
    API->>A: approve(id, reviewer)
    A->>DB: Vérifier rôle, statut, expiration, hash
    A->>DB: Marquer approved
    A->>DB: Remettre execution queued
    W->>DB: Reclaim execution
    W->>P: Revalider policy et hash
    P-->>W: allow (approval valide)
    W->>GH: Exécuter l'action approuvée
    GH-->>W: Résultat
    W->>DB: Enregistrer résultat / completed
```

## S3 — Action refusée

```mermaid
sequenceDiagram
    participant W as Worker
    participant P as Policy Engine
    participant DB as SQLite
    participant GH as GitHub

    W->>P: evaluate(github.delete_repository)
    P-->>W: deny
    W->>DB: Enregistrer action refusée
    W->>DB: Marquer exécution failed ou blocked
    Note over W,GH: Aucun appel GitHub n'est effectué
```

## S4 — Échec d'un outil GitHub

```mermaid
sequenceDiagram
    participant W as Worker
    participant Tool as GitHub Tool Adapter
    participant GH as GitHub API
    participant DB as SQLite

    W->>Tool: execute(tool, validated_args)
    Tool->>GH: HTTP request
    GH-->>Tool: 4xx / 5xx / timeout
    Tool-->>W: Erreur normalisée et expurgée
    W->>DB: Enregistrer code d'erreur non sensible
    W->>DB: Marquer execution failed ou retryable
```

## Invariants
- Une approbation ne doit pas exécuter directement l'action depuis l'API.
- L'approbation est liée à une action précise, à ses arguments et à son contexte.
- L'action est revalidée avant exécution.
- Les appels d'outils doivent être idempotents ou protégés contre les doublons lorsque possible.
