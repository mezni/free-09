# Agent Harness — Catalogue des Cas d'Usage (`use-cases.md`)

| Métadonnée | Valeur |
| :--- | :--- |
| **Emplacement** | `docs/01-vision-and-product/use-cases.md` |
| **Statut** | Référence V0 / V1 / V2 |
| **Propriétaire** | Produit / Architecture |
| **Secteur cible** | Assurance (`app`, `BI`, `architecture`, `DSI / RSSI`) |

---

## 1. Principe de Conception

Dans une compagnie d'assurance, **Agent Harness** ne multiplie pas les agents par produit ou par branche (*Auto*, *IARD*, *Vie*). Il expose un **catalogue compact d'`AgentSpec` réutilisables**, paramétrés par `tenant_id`, `team`, `ACL` RAG et budgets `FinOps`.

> **Règle d'or :** *1 `AgentSpec` = 1 livrable auditable figé par une empreinte `SHA-256`.*

---

## 2. Vue Synthétique du Catalogue Cible

| Domaine | `AgentSpec` | Patron | Mutation | Validation HITL / SoD | Phase |
| :--- | :--- | :--- | :---: | :--- | :---: |
| **Ingénierie (`app`)** | `agent-doc-qa` | `pipeline` | Non | Aucune (lecture seule) | **V0** |
| **Ingénierie (`app`)** | `agent-dev-patch` | `producer_reviewer` | Oui (`agent/*`) | Tech Lead (`SoD` + `SHA-256`) | **V0** |
| **Architecture** | `agent-func-specs` | `producer_reviewer` | Oui (spec) | PO / Métier (`func_sha256`) | **V1** |
| **Architecture** | `agent-tech-arch` | `producer_reviewer` | Oui (ADR/API) | Architecte / RSSI (`arch_sha256`) | **V1** |
| **Ingénierie (`app`)** | `agent-uat-runner` | `pipeline` + runner | Non (rapport) | Métier + QA (`uat_report_sha256`) | **V1** |
| **Data & BI (`BI`)** | `agent-bi-sql-ro` | `evaluator_optimizer` | Non (`read-only`) | Data Steward si KPI sensible | **V1** |
| **Data & BI (`BI`)** | `agent-semantic-docs` | `pipeline` | Oui (doc) | Data Steward | **V2** |
| **Sécurité / Ops** | `agent-remediation` | `producer_reviewer` | Oui (`agent/*`) | SecOps / Tech Lead | **V2** |
| **Sécurité / Ops** | `agent-audit-pack` | `pipeline` | Non (export) | RSSI / Auditeur | **V2** |
| **Modernisation Legacy** | `agent-legacy-extractor` | `producer_reviewer` | Oui (spec) | PO + Architecte | **V2** |
| **Modernisation Legacy** | `agent-migration-port` | `producer_reviewer` | Oui (`agent/*`) | Architecte + Tech Lead | **V2** |

---

## 3. Détail par Domaine

### 3.1 Ingénierie & Core (`app`)

#### `agent-doc-qa` — Assistant documentaire scopé (V0)
* **Problème résolu :** accès rapide aux conventions d'architecture, API internes, procédures de déploiement et standards RSSI sans fuite inter-équipes.
* **Entrées / Sources :** RAG filtré par `tenant_id` + `team` (`app` ou `BI`) + `required_acl`.
* **Sorties :** réponse sourcée avec citations obligatoires des documents et versions (`rules_version`).
* **Garde-fous :** lecture seule, `Ollama` local par défaut, aucun appel réseau externe.

#### `agent-dev-patch` — Correctifs & tests sur branche isolée (V0)
* **Problème résolu :** accélérer la correction de bugs et l'ajout de tests unitaires tout en empêchant tout push direct sur `main` ou toute auto-approbation.
* **Déclenchement :** `VS Code` (ou mode **Split-Plane** avec GitHub Copilot) / portail utilisateur.
* **Exécution (`producer_reviewer`) :**
  1. `Agent 1` propose le patch + tests (`pytest`, `Vitest`, `cargo test`).
  2. Le runner sandbox exécute les tests, linters et SAST.
  3. `Agent 2` (modèle distinct) relit le diff et la couverture.
* **Garde-fous :** branche dédiée `agent/<slice>-<run_id>-<short_sha>`, approbation **SoD** (`approver_id != requester_id`) liée à `(artifact_sha256, base_commit_sha)`, journal **WORM**.

#### `agent-remediation` — Remédiation CVE / SAST (V2)
* **Problème résolu :** traiter le backlog de vulnérabilités de dépendances et alertes statiques.
* **Sorties :** PR de mise à jour ciblée sur `agent/*` + rapport d'impact tests.
* **Garde-fous :** interdiction d'abaisser un seuil de sécurité dans la CI ; validation SecOps/Tech Lead obligatoire.

---

### 3.2 Architecture & Cycle E2E (`func → arch → dev → UAT`)

#### `agent-func-specs` — Extraction & formalisation des règles métier (V1)
* **Problème résolu :** réduire les ambiguïtés avant le développement (règles d'éligibilité, plafonds, franchises, cas limites).
* **Sorties :** règles structurées + scénarios **Gherkin** prêts pour l'UAT.
* **Garde-fous :** porte **HITL 1** (PO / Métier) figeant **`func_sha256`**.

#### `agent-tech-arch` — Conception technique traçable (V1)
* **Problème résolu :** produire rapidement une architecture alignée sur les standards DSI/RSSI à partir de règles métier figées.
* **Sorties :** `ADR` Markdown, contrat `OpenAPI`, schéma `SQL` et rapport d'audit traçabilité/sécurité.
* **Garde-fous :** refuse de démarrer si `func_sha256` ne correspond plus (`409 DIGEST_MISMATCH_BLOCKED`) ; porte **HITL 2** (Architecte / RSSI) figeant **`arch_sha256`**.

#### `agent-uat-runner` — Préparation & synthèse de recette (V1)
* **Problème résolu :** dériver automatiquement les scénarios de test UAT depuis le Gherkin validé à l'étape 1.
* **Exécution :** génération des scénarios par l'agent ; exécution déterministe par `Playwright` / `pytest`.
* **Garde-fous :** rapport figé par **`uat_report_sha256`** et Go/No-Go **HITL 4**.

---

### 3.3 Data, BI & Actuariat (`BI`)

#### `agent-bi-sql-ro` — Requêtes analytiques lecture seule (V1)
* **Problème résolu :** permettre aux analystes `BI` et actuaires d'explorer les données sinistres/contrats sans dépendance constante aux développeurs SQL.
* **Garde-fous :**
  * Compte base de données strictement **`read-only`** (timeout, limite de lignes).
  * `PIIGuard` activé avant tout éventuel repli cloud.
  * Isolation de namespace RAG `tenant:{tenant_id}:team:bi`.

#### `agent-semantic-docs` — Documentation KPI & dictionnaire de données (V2)
* **Problème résolu :** maintenir à jour les définitions métier des indicateurs et détecter les incohérences de schéma.
* **Sorties :** fiches KPI et diff de dictionnaire soumis à revue `Data Steward`.

---

### 3.4 Sécurité, Conformité & Modernisation Legacy

#### `agent-audit-pack` — Préparation de dossiers d'audit SOX / RSSI (V2)
* **Problème résolu :** réduire le temps de collecte de preuves lors des audits internes ou réglementaires.
* **Sorties :** synthèse corrélant `run_id`, décisions `SoD`, empreintes `SHA-256` et entrées **`WORM`** vérifiées.
* **Garde-fous :** lecture seule sur les exports d'audit ; aucune capacité d'altération.

#### `agent-legacy-extractor` & `agent-migration-port` — Modernisation *Strangler Fig* (V2)
* **Problème résolu :** migrer progressivement des applications legacy (`PHP` / `Python`) vers la stack cible (`Rust` / `React`) sans réécriture *big-bang*.
* **Fonctionnement :**
  1. `agent-legacy-extractor` cartographie les règles métier existantes et produit des tests de caractérisation.
  2. `agent-migration-port` réimplémente tranche par tranche derrière un proxy *Strangler Fig* sur branche `agent/*`.
* **Garde-fous :** parité stricte des contrats API/données avant toute bascule humaine.

---

## 4. Cas d'Usage Explicitement Hors-Périmètre

Les opérations suivantes **ne doivent jamais** être déléguées à un agent autonome dans une compagnie d'assurance :

* **Tarification, souscription automatique, indemnisation sinistre ou paiement** sans moteur actuariel/métier déterminé.
* **Décision d'autorisation d'accès, approbation `SoD` ou écriture directe sur `main` / en production.**
* **Envoi de données clients/santé non anonymisées vers un modèle cloud** sans autorisation `PDP` explicite et masquage `PIIGuard`.