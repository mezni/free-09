# Fonctionnalités et exigences

## F-01 — Identité
- Enregistrer un utilisateur local.
- Authentifier l'utilisateur.
- Exposer l'identité courante à l'API.
- Ne jamais utiliser un identifiant utilisateur constant ou une identité simulée en dehors des tests.

**Critères d'acceptation :** accès anonyme refusé sur les routes privées ; mot de passe haché ; jeton validé et expiration contrôlée.

## F-02 — Teams et isolation
- Créer une team.
- Ajouter et retirer des membres.
- Attribuer des rôles.
- Isoler toutes les ressources par `team_id`.

**Critère :** un utilisateur d'une team ne peut ni lire ni modifier les ressources d'une autre team.

## F-03 — Agents
- Créer, consulter, modifier et désactiver un agent.
- Enregistrer les instructions, modèle et outils autorisés.
- Versionner la configuration.
- Capturer un snapshot immuable de configuration au démarrage d'une exécution.

## F-04 — Intégration GitHub
- Vérifier la connexion.
- Lire les métadonnées du dépôt.
- Lire des fichiers.
- Lister les issues.
- Créer une issue si le token et la politique l'autorisent.

Le PAT est un secret local de démonstration. Il ne doit pas être retourné par l'API ni apparaître dans les logs.

## F-05 — Exécutions
- Créer une exécution.
- Persister le prompt et le snapshot d'agent.
- Gérer les états : `queued`, `running`, `waiting_approval`, `completed`, `failed`, `cancelled`.
- Stocker le résultat et les erreurs sans secret.
- Permettre la consultation du statut.

## F-06 — Policies
- Évaluer chaque appel d'outil avant exécution.
- Décisions : `allow`, `approval`, `deny`.
- Appliquer `default deny`.
- Refuser les outils absents de la liste autorisée.
- Réévaluer la politique au moment où l'action est exécutée.

## F-07 — Approvals
- Créer une demande contenant l'exécution, l'outil, les arguments et le hash de l'action.
- Afficher les demandes en attente.
- Autoriser un approver habilité à approuver ou rejeter.
- Expirer les demandes selon une durée configurable.
- Consommer une approbation une seule fois.
- Vérifier que les arguments exécutés correspondent exactement aux arguments approuvés.

## F-08 — Extension VS Code
- Se connecter au backend.
- Afficher les agents.
- Lancer une exécution.
- Afficher les exécutions et leurs statuts.
- Afficher les approbations en attente.
- Approuver ou rejeter une demande.

Les tokens doivent être stockés avec `ExtensionContext.secrets`.

## F-09 — Exploitation locale
- Scripts setup/start/stop/check.
- Vérification de santé.
- Logs structurés et expurgés.
- Données de démonstration sans credentials.
- Documentation de dépannage.
