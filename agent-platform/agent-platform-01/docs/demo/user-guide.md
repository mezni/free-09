# Guide utilisateur — Démonstration

## Préconditions
- Backend et worker démarrés.
- Extension VS Code compilée et lancée dans une fenêtre Extension Development Host.
- Compte de démonstration créé.
- Team, agent et intégration GitHub configurés.
- Repository GitHub de test accessible.
- Copilot SDK authentifié et fonctionnel selon la configuration locale.

## Parcours principal

1. Ouvrir VS Code dans la fenêtre Extension Development Host.
2. Ouvrir la vue **Agent Platform**.
3. Se connecter au backend local.
4. Sélectionner la team et l'agent **GitHub Issue Assistant**.
5. Saisir une tâche, par exemple :

   ```text
   Inspect the configured demo repository.
   Identify one reproducible issue from the source.
   Propose a concise GitHub issue with evidence.
   Do not create the issue until the approval workflow authorizes it.
   ```

6. Lancer l'exécution.
7. Observer le statut `queued`, puis `running`.
8. Lorsque `github.create_issue` est demandé, vérifier que l'exécution passe à `waiting_approval`.
9. Examiner le dépôt, le titre, le corps et les arguments affichés dans la demande.
10. Approuver ou rejeter.
11. En cas d'approbation, vérifier la création réelle de l'Issue sur le repository de démonstration.
12. Vérifier le résultat final dans VS Code.

## Démonstration négative
Lancer une action déclarée `deny` et montrer qu'aucun appel GitHub n'est envoyé.

## Conseils de présentation
- Utiliser un repository de test jetable.
- Préparer un cas reproductible et un bug réellement présent.
- Préparer une capture des statuts et de l'approbation.
- Ne pas dépendre d'un réseau instable pendant la présentation ; vérifier la connexion avant.
- Garder Swagger disponible pour diagnostiquer les appels API.
