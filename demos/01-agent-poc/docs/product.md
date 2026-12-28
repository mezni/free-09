# Product Specification — POC Gouvernance & Agents (VS Code + GitHub)

## 1. Vision & Contexte

Les équipes de développement **Applicatif** et **BI** utilisent **VS Code** et **GitHub**. L'objectif de ce POC est de démontrer qu'il est possible d'automatiser une partie de leurs workflows via des agents IA tout en garantissant un niveau strict de **sécurité, conformité et auditabilité**, avec un déploiement initial **local sur Docker** prêt à être promu sur **Azure**.

## 2. Utilisateurs cibles

* **Développeurs Applicatifs (`agent-dev`)** : création de tests unitaires, correctifs simples et ouverture de Pull Requests.
* **Équipes BI / Data (`agent-bi`)** : assistance sur des requêtes SQL / dbt en lecture seule.
* **Équipes Sécurité / DSI / RSSI** : validation des garde-fous, blocage des actions sensibles et auditabilité complète.

## 3. Périmètre du POC

### Inclus (In Scope)

* **Point d'entrée unifié** : serveur MCP local branché dans VS Code via `.vscode/mcp.json`.
* **Cas d'usage App** : génération de test/fix exécuté dans un runner isolé (`--network=none --read-only`), livraison par branche et PR uniquement (pas de push direct sur `main`).
* **Cas d'usage BI** : exécution SQL en lecture seule via proxy MCP, `LIMIT` imposé automatiquement, blocage des DDL/écritures (`DELETE`, `DROP`, `UPDATE`) et masquage des PII.
* **Gouvernance & Preuve** : *Default Deny*, journalisation immuable (WORM simulé en local), et validation humaine (HITL) pour toute action hors périmètre.

### Exclus (Out of Scope)

* Connexion directe aux bases de données de production.
* Modification autonome de code en production sans revue humaine.
* Intégration complète avec l'annuaire d'entreprise lors de la phase locale (mock JWT utilisé en attendant Entra ID).

## 4. Scénarios de démonstration

1. **Nominal App** : appel depuis VS Code → exécution `pytest` isolée → PR créée sur le dépôt.
2. **Nominal BI** : requête SQL read-only via MCP → résultat borné (`LIMIT`) retourné et tracé.
3. **Blocage Sécurité (`403`)** : tentative d'action interdite (`DROP TABLE`, écriture DB, push direct ou fuite de secret) → rejetée avant exécution et consignée dans le journal d'audit.

## 5. Critères de succès

* **0 secret** exposé côté client ou dans les logs.
* **100 %** des actions sensibles bloquées avant exécution et tracées avec un `trace_id`.
* Workflow nominal (App ou BI) validé bout-en-bout en **moins de 15 minutes**.
* Transition vers **Azure** réalisable par simple changement d'adapters et de variables d'environnement.
