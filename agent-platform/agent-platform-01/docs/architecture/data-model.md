# Modèle de données

## Tables principales

| Table | Champs essentiels | Remarques |
|---|---|---|
| `users` | id, email, password_hash, is_active | Identité |
| `teams` | id, name, created_at | Tenant |
| `team_members` | id, team_id, user_id, role | Contrainte unique team/user |
| `agents` | id, team_id, name, is_active | Définition logique |
| `agent_versions` | id, agent_id, version, instructions, model, allowed_tools | Version immuable |
| `integrations` | id, team_id, provider, secret_reference | Pas de secret en clair |
| `policies` | id, team_id, name, rules, version | Règles de gouvernance |
| `executions` | id, team_id, agent_id, agent_version_id, status, prompt, config_snapshot, result | Historique |
| `approvals` | id, execution_id, tool_name, arguments, arguments_hash, status, reviewer, expires_at | Approbation exacte |
| `audit_events` | id, team_id, actor_id, event_type, resource_id, metadata, created_at | Audit expurgé |

## Contraintes recommandées

- `users.email` unique.
- `team_members(team_id, user_id)` unique.
- `agent_versions(agent_id, version)` unique.
- Vérifier la cohérence `team_id` entre agent, execution et policy.
- `approvals.arguments_hash` calculé sur une sérialisation canonique des arguments.
- Une seule consommation d'approbation.
- Index sur `executions(status, created_at)` et `approvals(status, expires_at)`.

## États

### Execution
`queued`, `running`, `waiting_approval`, `completed`, `failed`, `cancelled`.

### Approval
`pending`, `approved`, `rejected`, `expired`, `consumed`.

Les transitions doivent être faites dans des transactions avec contrôle du statut courant.
