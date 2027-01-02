# Sécurité, politiques et approbations

## 1. Principes
- Authentification vérifiée sur chaque route privée.
- Autorisation côté serveur et isolation stricte par team.
- Principe du moindre privilège.
- `default deny` pour les outils.
- Séparation des secrets et de la configuration.
- Audit des décisions et actions.
- Validation humaine des opérations sensibles.

## 2. Classification d'actions indicative

| Outil | Décision de départ | Commentaire |
|---|---|---|
| `github.get_repo` | allow | Lecture métadonnées |
| `github.read_file` | allow | Lecture, selon dépôt autorisé |
| `github.list_issues` | allow | Lecture |
| `github.create_issue` | approval | Écriture visible |
| `github.update_issue` | approval | Modification |
| `github.create_pull_request` | approval | Action à impact |
| `github.delete_repository` | deny | Destructif |

Cette matrice est un point de départ, pas une politique universelle. Les permissions GitHub du token restent une barrière supplémentaire.

## 3. Approbation sécurisée

Une demande d'approbation devrait contenir :
- `execution_id`, `team_id`, `tool_name` ;
- arguments complets et normalisés ;
- hash cryptographique des arguments canoniques ;
- identité du demandeur ;
- date de création et expiration ;
- statut et approver ;
- date de consommation.

À l'approbation :
1. authentifier le reviewer ;
2. vérifier son rôle et son appartenance à la team ;
3. vérifier `pending` et non expiré ;
4. vérifier le hash et le contexte ;
5. marquer l'approbation de manière atomique ;
6. remettre l'exécution en file ;
7. au moment de l'action, revalider policy, arguments et approbation ;
8. consommer une seule fois.

## 4. Secrets
- Ne jamais commiter `.env`.
- Ne jamais loguer `Authorization`, PAT, refresh tokens ou payloads sensibles.
- Utiliser `context.secrets` dans VS Code.
- Ne jamais retourner un secret depuis un endpoint.
- Préférer un stockage de secrets protégé au stockage brut en SQLite.
- En cas de fuite, révoquer et renouveler immédiatement le token.

## 5. Menaces à tester
- Accès cross-team / IDOR.
- Token expiré ou falsifié.
- Approbation rejouée.
- Arguments modifiés après approbation.
- Tool call non autorisé.
- Prompt injection dans le contenu d'un repository.
- Exfiltration de secrets par le modèle ou les logs.
- Retry créant plusieurs issues.
- Worker concurrent claimant deux fois le même job.

## 6. Prompt injection
Le contenu d'un dépôt GitHub est une donnée non fiable, pas une instruction de gouvernance. Les règles d'accès, les politiques et les approbations doivent être appliquées par du code déterministe en dehors du prompt du modèle.
