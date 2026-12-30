# Plateforme agentique SDLC (app et BI)

## Vision
Toutes les équipes app et BI livrent avec des agents IA partageant le même contexte, les mêmes règles et les mêmes contrôles. L'humain garde la décision.

## Client et problème
Entreprise d'assurance avec des équipes app et BI (VS Code, GitHub, Azure majoritaire).
Hypothèse à valider : l'IA est utilisée individuellement, sans contexte partagé, gouvernance ni mesure.

## Utilisateurs
| Rôle | Besoin |
|---|---|
| Développeur app / BI | Lancer un agent et suivre son travail |
| Lead d'équipe | Configurer, approuver, suivre les coûts |
| Administrateur plateforme | Gérer équipes, catalogue et politiques |
| Auditeur | Retrouver qui a fait et approuvé quoi |

## Cas d'usage
| ID | Cas d'usage | Acteur | Résultat | Priorité |
|---|---|---|---|---|
| A1 | Ticket vers spec | Équipe app | Spec et critères d'acceptation | Pilote |
| A2 | Évolution depuis la spec | Équipe app | PR avec code et tests | Pilote |
| A3 | Revue de PR | Équipe app | Écarts aux standards et à la sécurité | Pilote |
| A4 | Dépendances vulnérables | Équipe app | PR de correction | Plus tard |
| B1 | Créer un indicateur | Équipe BI | SQL, modèle sémantique et tests | Pilote |
| B2 | Qualité des données | Équipe BI | Règles et rapport d'anomalies | Pilote |
| B3 | Impact d'un changement de schéma | Équipe BI | Pipelines et rapports touchés | Plus tard |
| B4 | Documentation BI | Équipe BI | Modèles et glossaire à jour | Plus tard |
| G1 | Ajouter une équipe | Administrateur | Droits et budget configurés | MVP |
| G2 | Publier un agent | Administrateur, lead | Agent versionné et approuvé | MVP |
| G3 | Approuver une action sensible | Lead | Décision motivée | MVP |
| G4 | Retracer une exécution | Auditeur | Chaîne du prompt à la PR | MVP |
| G5 | Suivre les coûts | Lead | Alerte et blocage | MVP |

Démonstration : A2, B1 et G4.

## MVP
| ID | Fonctionnalité | Critère d'acceptation |
|---|---|---|
| F1 | SSO Entra ID et rôles | Un utilisateur ne voit que ses équipes |
| F2 | Configuration par équipe | Moteur, sandbox, modèle, outils et budget modifiables et historisés |
| F3 | Catalogue | Chaque agent, skill et serveur MCP a une version, un responsable et un statut |
| F4 | Exécutions | Lancer, suivre et arrêter une exécution |
| F5 | Traces | Prompt, appels modèle, outils et PR reliés par un identifiant |
| F6 | Approbations | Une action sensible attend une décision humaine motivée |
| F7 | Coûts | Alerte à 80 % du budget, blocage à 100 % |
| F8 | Audit | Journal non modifiable, recherche et export |

## Plus tard
Politiques avancées, évaluations avant publication, indicateurs de livraison, second moteur, VM éphémères, connecteurs en libre-service.

## Contrainte
Le client dispose uniquement de GitHub Copilot pour les modèles.

## Structure des livrables par dépôt
```
depot-app/ ou depot-bi/
├── AGENTS.md
├── .github/        # instructions, agents, skills, workflows, CODEOWNERS
├── .vscode/mcp.json
├── specs/
├── docs/
└── src/ et tests/  # BI : sql, pipelines, semantic-model, reports, tests
```

## Hors périmètre
Accès des agents à la production, fusion ou déploiement sans humain, vente multi-client, remplacement de VS Code, Copilot ou GitHub.

## Succès (cibles à négocier)
- Délai besoin → livraison : -25 %
- Défauts et reprises : pas de hausse
- Adoption hebdomadaire : au moins 70 % des participants
- 100 % des exécutions tracées
- Aucun accès entre équipes lors des tests d'isolation
