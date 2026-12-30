# Plan de construction

Hypothèse : 3 à 4 développeurs, un DevOps à temps partiel, un référent sécurité. Durées indicatives, à réestimer après le cadrage.

Ce plan concerne la plateforme. Le pilote Copilot de 10 semaines peut avancer en parallèle s'il a ses propres ressources.

| Phase | Semaines | Livrables | Terminé quand |
|---|---|---|---|
| 0. Cadrage | 1-2 | Cas d'usage, mesures de départ, revue sécurité | Périmètre et accès approuvés |
| 1. Socle | 3-5 | Infra, CI/CD, SSO, rôles, équipes | Deux équipes isolées et testées |
| 2. Exécution | 6-9 | Worker, Copilot SDK, sandbox, traces | Un agent produit une PR depuis le portail |
| 3. Contrôle | 10-12 | MCP, approbations, budgets, audit | Action sensible bloquée sans approbation |
| 4. Catalogue et UI | 13-14 | Catalogue, tableau de bord, coûts | Parcours complet sans intervention technique |
| 5. Validation | 15-16 | Tests de sécurité, pilote app et BI | Décision d'extension |

## Cas d'usage par phase
| Phase | Cas d'usage | Preuve |
|---|---|---|
| 1. Socle | G1 | Deux équipes isolées |
| 2. Exécution | A2, G4 (première version) | PR tracée depuis le prompt |
| 3. Contrôle | B1, G3, G5 | Indicateur livré, approbation et budget appliqués |
| 4. Catalogue et UI | G2, A1, A3 | Agents publiés et utilisés |
| 5. Validation | B2, G4 complet | Audit de bout en bout |

## Structure des fichiers
```
agent-platform/
├── apps/
│   ├── web/src/features/   # dashboard, runs, approvals, catalog, teams, costs, audit
│   ├── api/app/            # modules, auth, tenancy, db
│   └── worker/
├── packages/
│   ├── core/               # interfaces et types
│   ├── engines/copilot_sdk/
│   ├── sandboxes/          # docker (local), aca_sessions (Azure)
│   ├── policies/
│   └── telemetry/
├── catalog/                # agents, skills, mcp
├── config/teams/           # un YAML par équipe
├── infra/                  # Bicep ou Terraform
├── local/                  # docker-compose.yml, données synthétiques, MCP factices
├── evals/
├── tests/                  # dont isolation entre équipes
├── docs/                   # product.md, architecture.md, build-plan.md
└── .github/workflows/
```

### Ordre de création
| Phase | Dossiers |
|---|---|
| 1 | `apps/web`, `apps/api`, `packages/core`, `infra`, `local` |
| 2 | `apps/worker`, `engines`, `sandboxes`, `telemetry` |
| 3 | `policies`, `config/teams` |
| 4 | `catalog` |
| 5 | `evals`, compléments de `tests` |

## Avant la phase 2
Prototype court du Copilot SDK : authentification, agents personnalisés, approbations, traces.

## Définition de terminé
- Tests automatisés au vert, dont l'isolation entre équipes
- Actions tracées et auditées
- Aucun secret dans le code
- Documentation à jour

## Risques
| Risque | Réponse |
|---|---|
| Périmètre trop large | Un moteur, un sandbox, deux équipes |
| Accès au SI tardifs | Demandes dès la semaine 1, données synthétiques |
| Validation sécurité tardive | Référent impliqué dès le cadrage |
| Coûts et quotas Copilot | Budgets et limites par exécution |
