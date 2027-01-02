# Produit — Agent Harness (`product.md`)

| Metadata | Value |
| :--- | :--- |
| **Location** | `docs/01-vision-and-product/product.md` |
| **Status** | Prêt pour revue DSI / RSSI / Conformité |
| **Cible métier** | Compagnie d'assurance (cadre réglementaire à confirmer avec la conformité : **Loi 25**, **LPRPDE**, attentes du **BSIF** ou de l'**AMF**, et `SOX` uniquement si applicable) |
| **Cible cloud unique** | Microsoft Azure (`Entra ID`, `Key Vault`, `Service Bus`, `Immutable Blob`) |

---

## 1. Problématique client

Les équipes de développement souhaitent utiliser des agents IA pour accélérer les corrections, les tests et la livraison logicielle. Sans cadre centralisé, cet usage expose l'organisation à quatre risques :

1. **Contournement des contrôles de changement :** du code généré peut atteindre la production sans validation humaine indépendante ni preuve que les tests correspondent au diff approuvé.
2. **Fuite de données sensibles :** des informations confidentielles ou personnelles peuvent transiter vers des modèles ou des outils externes sans filtrage ni traçabilité.
3. **Dérive des permissions et des coûts :** un agent peut exécuter des actions hors périmètre ou consommer des budgets modèles de façon incontrôlée.
4. **Incapacité d'audit :** en cas de demande de la conformité ou du RSSI, l'équipe ne peut pas relier de façon fiable le ticket d'origine, l'exécution, les tests, l'approbation et la pull request.

---

## 2. Proposition de valeur

**Agent Harness** est un **plan de contrôle Zero-Trust** pour agents IA d'entreprise. Il encadre l'exécution et la publication de changements sans laisser le modèle décider de ses propres droits :

* **Gouvernance déterministe hors du modèle :** identité dérivée côté serveur (`Entra ID`), *Default Deny*, séparation des tâches (`SoD`), verrouillage anti-TOCTOU (`bundle_sha256`).
* **Moteur de modèles remplaçable :** **`Copilot SDK`** par défaut. `Ollama` et `Azure OpenAI` ne sont activés que sur autorisation explicite du client. **Zéro repli automatique** lorsque le budget est atteint (`BUDGET_EXCEEDED`).
* **Frontière assumée en mode `VS Code` :** le code généré dans l'IDE échappe au masquage pré-IDE. La protection de la branche `main` bloque l'écriture directe, **mais ne suffit pas à elle seule** : un contrôle obligatoire (*required status check*) sur la Pull Request doit vérifier qu'une **approbation valide émise par Agent Harness** couvre exactement le commit soumis.
* **Intégrité des résultats de tests :** un environnement qui exécute du code non fiable ne doit jamais signer son propre rapport. L'orchestrateur hors de portée du code exécuté (contrôle de la plateforme) récupère la sortie brute du sandbox et **enregistre / signe l'attestation de test**.

*(Le découpage détaillé des services, flux et paquets partagés est documenté dans `docs/02-architecture/system-architecture.md`.)*

---

## 3. Personas & cas d'usage

| Persona | Usage principal | Phase |
| :--- | :--- | :---: |
| **Développeur (`app`)** | Soumet une demande liée à un `ticket_ref`, suit le run, reçoit une PR GitHub vérifiée sur `agent/*`. | **Tranche 1** |
| **Approbateur / Tech Lead** | Contrôle le diff et l'attestation de tests (`bundle_sha256`), approuve ou refuse (`SoD : approver != requester`). | **Tranche 1** |
| **RSSI / Audit / Conformité** | Consulte la chaîne de preuve et les refus `403`/`409` en Tranche 1 ; vérifie l'intégrité **`WORM`** dès la **Phase 2**. | **Tranche 1 → Phase 2** |
| **Admin Plateforme / SRE** | Active/désactive un agent (*kill switch*), gère les équipes, les politiques, la rétention et les alertes. | **Tranche 1 → V2** |
| **Analyste `BI`** | Requêtes SQL en lecture seule, modèles Power BI / Fabric, qualité des données. | **V2** |

---

## 4. Critères de succès de la Tranche 1

| Indicateur | Mesure de départ (*baseline*) | Cible Tranche 1 |
| :--- | :--- | :--- |
| **Chaîne de preuve complète** (`ticket_ref` → `run_id` → tests → `bundle_sha256` → `PR`) | À relever sur l'échantillon de tickets `app` avant démarrage | **100 %** des PR générées par la plateforme |
| **Contournement `SoD` / `TOCTOU` / branche `main`** | Tests manuels ou absents | **0 %** de réussite sur les tests de sécurité (`403`/`409`/rejet check PR) |
| **Délai médian ticket → PR prête à revoir** | Médiane actuelle de l'équipe `app` (mesurée en S1) | Réduction mesurable à fixer après la baseline S1 |
| **Arrêt d'urgence (*kill switch*)** | Non applicable | Désactivation effective d'un agent en **< 1 minute** sans redéploiement |

---

## 5. Prérequis avant démarrage (Jour 1)

* **Licences et accès `GitHub` :** licences **GitHub Copilot** actives, organisation/dépôt pilote désigné, droits de création d'une **GitHub App** et de configuration des règles de protection de branche (`main` + check obligatoire sur PR).
* **Identité :** accès administrateur/projet à **Microsoft Entra ID** pour l'enregistrement d'application `OIDC` et les groupes de l'équipe `app`.
* **Infrastructure Azure :** abonnement Azure disponible (région cible confirmée pour la résidence des données) avec **`Azure Key Vault`** provisionné.
* **Politique `MCP` & conformité :** validation initiale de la liste blanche d'outils/domaines autorisés, confirmation du cadre réglementaire applicable (**Loi 25**, **LPRPDE**, **BSIF**, **AMF**, ou `SOX`) et jeu de **données synthétiques** prêt.

---

## 6. Phasage produit & promesse client

### Phase 0 — Spike technique `Copilot SDK` (Semaine 1)
* Validation : authentification, interception des appels d'outils, filtrage sur **requête modèle + arguments outils + retours d'outils**, traces.
* Critère de sortie : décision **Go / No-Go** sur l'architecture et le calendrier.

### Phase 1 — Tranche 1 (6 à 8 semaines après le spike : **semaines 2 à 7, jusqu'à 9**)
* **Périmètre :** **1 équipe (`app`)**, **1 agent (`agent-dev-patch`)**, **données synthétiques uniquement**.
* **Flux complet :** Demande (`ticket_ref`) → exécution `Copilot SDK` → tests isolés dans le **`sandbox`** (attestation signée hors du code exécuté) → approbation **`HITL`** + **`SoD`** + **`bundle_sha256`** → **PR GitHub** sur `agent/*` avec check obligatoire sur la PR.
* **Socle sécurité inclus :** `Entra ID` (avec fixture cross-tenant en test), **protection de `main` + contrôle obligatoire d'approbation sur PR**, **GitHub App + `Key Vault`** (jetons courts), **arrêt d'urgence simple** de l'agent, **audit simple** et trace de bout en bout.

### Phase 2 — Pré-production (Avant tout Go-Live)
* **2e équipe (`BI`)**, gestion des équipes (`Entra ID`), rétention et résidence des données.
* **Cycle d'approbation complet :** notifications, expiration (`TTL`), annulation, motif de refus.
* **Audit immuable (`WORM`)** sur **`Azure Blob Storage` immuable** (écrivain unique dans le `control-plane`).
* **Registre d'agents** & **évaluations bloquantes (`evals/`)** + plafond simple de coût (`BUDGET_EXCEEDED`, zéro repli auto).

### Phase 3 — V2 (Industrialisation)
* `LangGraph` et workflows enchaînés (`func` → `arch` → `dev` → `UAT`).
* **`FinOps`** multi-équipes, `Playwright` dans le sandbox, **HA multi-AZ** et **PRA/DRP** complet.
* Parcours **BI** avancé, connecteurs `Jira` / `Azure Boards` / `SharePoint`, `SPIFFE` / `mTLS`, réconciliation `SIEM`.
* Politiques dans le portail (historique/simulation), retour utilisateur vers `evals/` et KPIs de valeur.

### Phase 4 — V3 (Échelle)
* Adaptateurs d'orchestration additionnels (ex. `Microsoft Agent Framework`).
* Industrialisation multi-domaines et optimisation continue du catalogue.

---

## 7. Hors périmètre explicite (Non-objectifs)

* Aucun repli automatique vers un modèle non autorisé ou payant en cas de dépassement budgétaire.
* Aucun déploiement `single-vm` en production chez un assureur.
* Aucune exécution de commandes ou de tests d'agent sur le `worker`.
* Aucune auto-signature du rapport de tests par le code exécuté dans le `sandbox`.
* Aucune garantie de masquage PII sur les échanges effectués directement dans `VS Code` Copilot avant soumission à la plateforme.

