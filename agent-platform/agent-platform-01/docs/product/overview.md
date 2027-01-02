# Présentation produit

## 1. Problème

Les équipes souhaitent utiliser des agents IA pour réaliser des tâches sur leurs dépôts GitHub, mais ont besoin d'un point de contrôle central pour :
- définir et versionner les agents ;
- connecter les outils autorisés ;
- suivre les exécutions ;
- appliquer des politiques ;
- demander une validation humaine avant une action sensible ;
- conserver un historique exploitable.

## 2. Proposition de valeur

Agent Platform fournit une couche d'orchestration et de gouvernance entre l'interface développeur, les agents IA et les systèmes externes.

La première démonstration cible GitHub comme intégration unique et VS Code comme interface utilisateur.

## 3. Utilisateurs et rôles

| Rôle | Responsabilités |
|---|---|
| Platform user | Se connecter, sélectionner un agent, lancer et suivre une exécution |
| Team owner/admin | Gérer les membres, agents, intégrations et politiques de la team |
| Approver | Examiner et approuver/rejeter une action en attente |
| Operator | Démarrer, arrêter et diagnostiquer les services locaux |

Les rôles exacts et leurs permissions doivent être définis dans une matrice d'autorisation avant une utilisation multi-utilisateur.

## 4. Objectifs du MVP

- Une API FastAPI locale.
- Une base SQLite.
- Un worker Python séparé.
- Des agents configurables et versionnés.
- Un connecteur GitHub.
- GitHub Copilot SDK dans le worker.
- Des politiques `allow`, `approval`, `deny`.
- Une approbation humaine.
- Une extension VS Code minimale.
- Une démonstration reproductible.

## 5. Hors périmètre initial

- Déploiement cloud et haute disponibilité.
- PostgreSQL, Redis et orchestration Kubernetes.
- Multi-région et haute disponibilité des workers.
- Marketplace d'agents.
- Support de plusieurs fournisseurs IA.
- Gestion complète des secrets d'entreprise.
- Intégrations SI multiples.
- Système avancé de facturation et quotas.

## 6. Indicateurs de réussite de la démo

1. L'utilisateur peut lancer un agent depuis VS Code.
2. L'exécution est persistée et visible.
3. Le worker récupère réellement le travail depuis un mécanisme partagé.
4. L'agent peut lire un dépôt GitHub de test.
5. Une action d'écriture est bloquée jusqu'à approbation.
6. L'approbation reprend l'exécution une seule fois.
7. Le résultat final et l'identifiant de l'Issue GitHub sont affichés.
