# Scénario et limites

## Scénario
1. alice.dev : Demander (ou depuis Copilot), Approuver (403), Modifier le patch.
2. bob.architect : ouvrir l'exécution, Approuver l'ancien digest (409), Approuver.
3. alice.dev : demander sur insurance-reporting (403).
4. Vérifier l'audit.

## Réel
API modulaire, traces SSE persistées (SQLite), séparation des tâches, digest,
isolation entre équipes dans l'API, audit chaîné, outils MCP.

## Simulé ou absent
Identités, agent, tests, publication. Pas d'Entra ID, PostgreSQL/RLS, sandbox,
Copilot SDK ni BI. La trace contient la demande transmise à l'outil MCP, pas le prompt d'origine.

## Portée des autres documents
product.md, architecture.md et build-plan.md décrivent la cible, pas ce code.

## Sécurité
Local uniquement : /demo/tokens donne toutes les identités.
