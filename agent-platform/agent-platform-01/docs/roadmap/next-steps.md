# Prochaines étapes

## Étape 0 — Audit du dépôt réel
Avant de coder davantage :
- comparer les fichiers réels à l'architecture cible ;
- identifier les modules réellement présents ;
- exécuter les tests existants ;
- relever les TODO, mocks, placeholders et endpoints incomplets ;
- produire une matrice `exigence → fichier → test → statut`.

## Priorité P0 — Bloquants d'intégration
1. Remplacer toute identité simulée (`user_id = 1`) par une authentification vérifiée.
2. Corriger l'isolation tenant sur toutes les routes et services.
3. Choisir et implémenter le transport backend-worker partagé.
4. Définir le contrat d'exécution et la machine à états.
5. Vérifier les signatures et capacités de la version installée du GitHub Copilot SDK Python.
6. Brancher explicitement les outils GitHub au SDK (MCP ou custom tools).
7. Imposer le Policy Engine sur tous les chemins d'appel d'outil.
8. Implémenter approbation atomique, expiration, hash et anti-replay.

## Priorité P1 — Parcours vertical
1. Health check.
2. Authentification.
3. Seed d'une team, d'un agent et d'une intégration de test.
4. Création d'exécution.
5. Worker claim.
6. Appel Copilot SDK.
7. Lecture GitHub.
8. Demande d'approbation.
9. Création d'Issue après approbation.
10. Affichage du résultat.

## Priorité P2 — UX et robustesse
- Tree views VS Code reliées aux vrais endpoints.
- Polling ou SSE/WebSocket pour les statuts.
- Annulation d'exécution.
- Logs corrélés par `execution_id`.
- Retries bornés et idempotence.
- Gestion des expirations et workers arrêtés.
- Scripts setup/start/stop/check robustes.

## Priorité P3 — Durcissement
- Alembic.
- Stockage de secrets protégé.
- Audit log.
- Rate limiting.
- Tests de charge et concurrence.
- Packaging extension `.vsix`.
- Documentation de configuration SI client.

## Définition de Done de la démo
La démo est prête lorsque le scénario GitHub Issue Assistant fonctionne de bout en bout depuis VS Code, avec un vrai appel GitHub après approbation, sans placeholder d'identité, sans queue mémoire inter-processus et avec les tests de sécurité critiques passants.
