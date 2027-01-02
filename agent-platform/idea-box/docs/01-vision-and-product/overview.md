# Agent Harness — Vue d'Ensemble (`overview.md`)

| Métadonnée | Valeur |
| :--- | :--- |
| **Emplacement** | `docs/01-vision-and-product/overview.md` |
| **Statut** | Référence V0 / V1 |
| **Propriétaire** | Produit / Architecture |
| **Audience** | DSI, RSSI, Architectes, Tech Leads, Équipes `app` & `BI` |

---

## 1. Qu'est-ce qu'Agent Harness ?

**Agent Harness** est un **Control Plane Zero Trust** conçu pour encadrer, auditer et gouverner l'exécution d'agents IA au sein d'un système d'information d'entreprise (secteur **assurance**, périmètres `app`, `BI` et `architecture`).

Plutôt que de laisser chaque équipe déployer des agents autonomes disposant d'accès directs au code, aux bases de données ou aux API, Agent Harness impose une **séparation stricte entre deux plans** :

* **Le Control Plane (Autorité déterministe)** : authentifie les utilisateurs côté serveur (`Entra ID` / `OIDC`), compile les définitions déclaratives (`AgentSpec` / `WorkflowSpec`), applique les politiques d'accès (`PAP` / `PDP` / `PEP`), garantit la séparation des tâches (**SoD**), verrouille les livrables par empreinte cryptographique (**CAS `SHA-256` / anti-TOCTOU**), contrôle les budgets **FinOps** et produit une preuve immuable (**WORM**).
* **Le Data Plane (Exécution non-autorité)** : exécute les workflows IA (`LangGraph`, `MCP`), interroge le RAG scopé et les modèles (`Ollama` local / `Azure OpenAI` ou mode `Split-Plane` avec GitHub Copilot) et génère des propositions isolées dans des branches dédiées (`agent/*`).

> **Principe directeur :** un modèle IA (LLM) peut *proposer*, *analyser* ou *critiquer*, mais il n'est **jamais** une autorité de sécurité, d'approbation ou de publication.

---

## 2. Le Problème Résolu

L'industrialisation des agents IA en environnement réglementé (`SOX`, données clients/santé, actuariat) échoue rarement sur la qualité intrinsèque du modèle, mais sur **4 risques structurels** :

| Risque | Conséquence sans Control Plane | Réponse d'Agent Harness |
| :--- | :--- | :--- |
| **Dérive d'autorité & *Shadow IT*** | Agents sur-privilégiés, écritures directes sur `main` ou accès inter-équipes | `Default Deny`, isolation `tenant_id`/`team` dérivée côté serveur, branches `agent/*` uniquement |
| **Altération post-revue (*TOCTOU*)** | Le diff ou la spec approuvés humainement changent avant publication | Approbation liée à `(run_id, artifact_sha256, base_commit_sha)` → `409 STALE_DIGEST` si écart |
| **Auto-approbation & perte de contrôle** | Un même utilisateur déclenche et valide un changement critique | **SoD** stricte côté serveur (`approver_id != requester_id`) et rôles issus de `Entra ID` |
| **Opacité d'audit & dérive FinOps** | Logs incomplets pour le RSSI/SOC et escalade incontrôlée vers le cloud | Journal **WORM** hash-chaîné + réconciliation `OpenTelemetry`/SIEM + plafonds budgétaires bloquants |

---

## 3. Fonctionnement en 5 Étapes

1. **Déclenchement authentifié** : un utilisateur (via `VS Code` ou le portail `React`) ou un workflow lance une exécution sur un **`AgentSpec`** versionné.
2. **Contrôle amont (`PEP`/`PDP` + `FinOps`)** : le Control Plane vérifie l'identité, les ACL (`app` vs `BI`), les digests requis en entrée et le budget disponible.
3. **Exécution bornée (`Data Plane`)** : l'agent génère un artefact (règle métier, ADR, patch, requête SQL lecture seule ou scénario UAT) dans un environnement sandboxé ; pour les mutations, un second rôle (`producer_reviewer`) effectue une revue critique.
4. **Porte d'approbation humaine (`HITL` + `SoD` + `SHA-256`)** : un approbateur habilité distinct du demandeur examine le livrable figé par son empreinte `SHA-256`.
5. **Publication contrôlée & preuve** : le `Git Publisher` pousse uniquement sur `agent/<slice>-<run_id>-<short_sha>` (jamais sur `main`) et écrit l'événement chaîné dans le stockage **WORM** corrélé au **SIEM**.

---

## 4. Périmètres Cibles (Assurance)

* **Ingénierie & Modernisation (`app`)** : génération de règles fonctionnelles, architecture technique (`ADR` / `OpenAPI` / `SQL`), correctifs et tests (`agent-dev-patch`), migration progressive de briques legacy (`PHP`/`Python` → `Rust`/`React`, *Strangler Fig*).
* **Data, BI & Actuariat (`BI`)** : requêtes analytiques **lecture seule**, documentation sémantique des KPI et triage d'anomalies de données, sous masquage `PIIGuard` strict.
* **Gouvernance & Conformité** : audit des fichiers `AgentSpec`, traçabilité complète de la chaîne `func_sha256` → `arch_sha256` → `code_sha256` → `uat_report_sha256`.

---

## 5. Adaptabilité à l'Existant

* **Multi-fournisseurs / Souverain** : inférence locale par défaut (`Ollama`) avec repli cloud (`Azure OpenAI`) conditionné par le `PDP`.
* **Mode `Split-Plane` (*Copilot-only*)** : si l'organisation ne dispose que de **GitHub Copilot**, Copilot génère la proposition dans `VS Code` et Agent Harness agit comme sas de gouvernance (`SHA-256`, CI/SAST, `SoD`, branche `agent/*`, `WORM`, SIEM).
* **Indépendance d'orchestration** : `LangGraph` est utilisé comme adaptateur initial ; l'ajout futur de `Microsoft Agent Framework` ou d'autres moteurs n'impacte pas les règles de sécurité du Control Plane.

---

## 6. Hors-Périmètre Explicite

* Décisions autonomes de tarification, souscription, indemnisation ou paiement (réservées aux moteurs déterministes).
* Push direct sur `main` ou exécution de code non validé en production.
* Réutilisation côté serveur de jetons d'abonnement IDE utilisateurs comme backend d'inférence multi-tenant.

---

## 7. Pour Aller Plus Loin

* Architecture détaillée : `docs/02-architecture/system-architecture.md`
* Sécurité, `SoD` & anti-TOCTOU : `docs/03-security-and-governance/`
* Spécifications déclaratives & pipeline E2E : `docs/04-specs-and-workflows/`
* Trajectoire de livraison : `docs/01-vision-and-product/roadmap-v0-v1-v2.md`