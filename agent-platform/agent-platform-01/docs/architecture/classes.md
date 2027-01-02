# Diagramme de classes conceptuel

```mermaid
classDiagram
    class User {
      +int id
      +string email
      +string password_hash
      +bool is_active
    }
    class Team {
      +int id
      +string name
    }
    class TeamMember {
      +int id
      +int user_id
      +int team_id
      +TeamRole role
    }
    class Agent {
      +int id
      +int team_id
      +string name
      +bool is_active
    }
    class AgentVersion {
      +int id
      +int agent_id
      +int version
      +string instructions
      +string model
      +JSON allowed_tools
    }
    class Integration {
      +int id
      +int team_id
      +string provider
      +string secret_reference
    }
    class Execution {
      +int id
      +int team_id
      +int agent_id
      +int agent_version_id
      +ExecutionStatus status
      +string prompt
      +JSON config_snapshot
      +JSON result
    }
    class Policy {
      +int id
      +int team_id
      +string name
      +JSON rules
    }
    class Approval {
      +int id
      +int execution_id
      +string tool_name
      +JSON arguments
      +string arguments_hash
      +ApprovalStatus status
      +int requested_by
      +int reviewed_by
      +datetime expires_at
      +datetime consumed_at
    }

    User "1" --> "*" TeamMember
    Team "1" --> "*" TeamMember
    Team "1" --> "*" Agent
    Agent "1" --> "*" AgentVersion
    Team "1" --> "*" Integration
    Team "1" --> "*" Policy
    Agent "1" --> "*" Execution
    AgentVersion "1" --> "*" Execution
    Team "1" --> "*" Execution
    Execution "1" --> "*" Approval
    User "1" --> "*" Approval : requested_by/reviewed_by
```

## Règles de modélisation

- Les ressources multi-tenant portent un `team_id` ou sont accessibles via une relation contrôlée.
- `AgentVersion` est immuable après publication.
- `Execution` référence la version utilisée et stocke un snapshot.
- Les credentials sont stockés dans un gestionnaire de secrets ou dans un stockage local protégé ; le modèle ne stocke idéalement qu'une référence.
- `Approval` conserve les arguments exacts, un hash canonique, l'expiration et l'état de consommation.
- Ajouter `created_at`, `updated_at` et éventuellement `row_version` aux entités qui en ont besoin.
