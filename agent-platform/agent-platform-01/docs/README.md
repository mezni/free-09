# Agent Platform — Documentation de la démo locale

**Version documentaire :** 0.1.0  
**Périmètre :** démonstrateur local, intégration GitHub, GitHub Copilot SDK et extension VS Code.

> Cette archive contient la documentation de conception et le guide de réalisation. Elle ne contient pas l'implémentation de la plateforme. Les phases P1 à P12 ont été spécifiées dans les échanges, mais leur code n'a pas été inspecté ni validé ici.

## Sommaire

1. [Présentation produit](product/overview.md)
2. [Fonctionnalités et parcours](product/features.md)
3. [Architecture globale](architecture/overview.md)
4. [C4 — Context, Containers, Components](architecture/c4.md)
5. [Diagrammes de séquence](architecture/sequences.md)
6. [Diagramme de classes](architecture/classes.md)
7. [Packages et structure du repository](architecture/packages.md)
8. [Modèle de données](architecture/data-model.md)
9. [Sécurité, politiques et approbations](security/security.md)
10. [Guide d'utilisation de la démo](demo/user-guide.md)
11. [Installation et lancement local](demo/setup.md)
12. [Tests et critères d'acceptation](quality/testing.md)
13. [Roadmap et prochaines étapes](roadmap/next-steps.md)
14. [Risques, décisions et points à confirmer](architecture/decisions.md)

## Vision en une phrase

Agent Platform est une plateforme locale de gestion et d'exécution d'agents IA : l'utilisateur sélectionne un agent depuis VS Code, le backend orchestre une exécution, un worker utilise le GitHub Copilot SDK et des outils GitHub, et le moteur de politiques impose une approbation humaine avant les actions sensibles.

## Parcours de démonstration cible

```text
VS Code → FastAPI → Execution Engine → Worker
       → GitHub Copilot SDK → GitHub tools → GitHub
       ← statut / résultat ←
```

## État documentaire

| Phase | Sujet | État dans cette archive |
|---|---|---|
| P1 | Foundations | Spécifiée |
| P2 | Backend Core | Spécifiée |
| P3 | Identity | Spécifiée, authentification à compléter |
| P4 | Teams | Spécifiée, autorisation à sécuriser |
| P5 | Agents | Spécifiée |
| P6 | GitHub Integration | Spécifiée |
| P7 | Execution Engine | Spécifiée, transport inter-processus à finaliser |
| P8 | GitHub Copilot SDK | Spécifiée, API à valider sur la version installée |
| P9 | Policies & Approvals | Spécifiée |
| P10 | VS Code Extension | Spécifiée |
| P11 | Tests & Security | Stratégie spécifiée |
| P12 | Local Demo & Packaging | Spécifiée |

**Aucun statut « implémenté » ou « testé » n'est présumé.** Le premier travail technique consiste à comparer cette documentation au dépôt réel.
