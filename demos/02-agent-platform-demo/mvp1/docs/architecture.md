# Architecture

## Principes
1. Une entreprise = un tenant, chaque équipe = un espace isolé.
2. Moteur et sandbox remplaçables derrière des interfaces.
3. Lecture seule par défaut, aucun accès production.
4. Les contrôles sont appliqués par le code et les droits, pas par les prompts.

## Vue d'ensemble
```mermaid
flowchart TD
  U[Utilisateur] --> W[Web React]
  W --> A[API FastAPI : plan de contrôle]
  A --> DB[(PostgreSQL)]
  A --> Q[Service Bus]
  Q --> K[Worker : moteur d'exécution]
  K --> M[GitHub Copilot]
  K --> S[Sandbox isolé]
  K --> G[Passerelle MCP : droits et politiques]
  G --> X[GitHub, base de dev, BI, documentation]
  A --> O[Application Insights]
  K --> O
```

## Composants
| Composant | Choix MVP | Rôle |
|---|---|---|
| Web | React | Portail |
| API | FastAPI | Équipes, catalogue, approbations, audit |
| File | Azure Service Bus | Exécutions asynchrones |
| Moteur | GitHub Copilot SDK | Exécution des agents et accès aux modèles |
| Identité Copilot | Jeton de GitHub App | Usage facturé à l'organisation |
| Sandbox | Azure Container Apps dynamic sessions | Code isolé et temporaire |
| Données | PostgreSQL | Configuration, état, audit |
| Secrets | Key Vault, identités managées | Aucun secret dans le code ni le sandbox |
| Observabilité | OpenTelemetry, Application Insights | Traces, coûts |

## Environnement local et Azure
| Besoin | Local | Azure |
|---|---|---|
| Application | Docker Compose | Container Apps |
| Modèles | Copilot, compte développeur (connexion requise) | Copilot, GitHub App |
| Sandbox | Conteneur jetable | Dynamic sessions |
| Base | PostgreSQL | Azure Database for PostgreSQL |
| File | Émulateur Service Bus | Service Bus |
| Identité | Faux login | Entra ID |
| Secrets | `.env` non versionné | Key Vault |
| Traces | Jaeger | Application Insights |

## Cas d'usage et composants
| Cas | Composants principaux |
|---|---|
| A1-A3 | Moteur, sandbox, MCP GitHub |
| B1-B2 | Moteur, sandbox, MCP base et BI |
| G1-G5 | API, PostgreSQL, traces |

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

## Interfaces
```python
class ExecutionEngine(Protocol):
    async def start(self, run: RunSpec) -> str: ...
    async def resume(self, run_id: str, decision: Approval) -> None: ...
    async def cancel(self, run_id: str) -> None: ...

class Sandbox(Protocol):
    async def create(self, team_id: str, run_id: str) -> str: ...
    async def execute(self, session_id: str, command: str) -> Result: ...
    async def destroy(self, session_id: str) -> None: ...
```

## Modèle de données
Team, Membership, TeamConfig, CatalogItem, Run, RunEvent, Approval, CostEntry, AuditEvent.
Chaque donnée d'équipe porte un `team_id`.

## Cycle d'une exécution
`queued → running → waiting_approval → running → succeeded | failed | cancelled`

## Isolation
- Filtrage par `team_id` dans l'API et row-level security PostgreSQL
- Secrets, quotas et droits séparés par équipe
- Un sandbox par exécution, détruit à la fin, réseau sortant restreint

## Sécurité et traces
- Contenu des sources (tickets, documents) traité comme non fiable (injection de prompt)
- Approbation liée à l'action exacte ; toute modification l'invalide
- Capture des prompts désactivée tant que masquage, accès et rétention ne sont pas validés

## À confirmer
Région et résidence des données, modèles autorisés, réseau privé, plateforme BI, politique MCP.
Copilot Business ou Enterprise et la politique d'usage serveur.
La compatibilité des `*.agent.md` avec le SDK est à tester.
LangGraph reste une option derrière `ExecutionEngine`, pour un besoin avéré.
L'approbation et la reprise durable sont à valider avec le SDK.
