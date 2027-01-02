# Agent Harness — Feuille de Route V0 / V1 / V2 (`roadmap-v0-v1-v2.md`)

| Métadonnée | Valeur |
| :--- | :--- |
| **Emplacement** | `docs/01-vision-and-product/roadmap-v0-v1-v2.md` |
| **Statut** | Référence V0 / V1 / V2 |
| **Propriétaire** | Produit / Architecture / DSI |
| **Audience** | DSI, RSSI, Architectes, Tech Leads, Équipes `app` & `BI` |

---

## 1. Principe de Progression

**Agent Harness** est déployé par **tranches verticales (*vertical slices*)** afin de prouver la gouvernance Zero Trust avant d'élargir le catalogue d'agents ou l'infrastructure distribuée. Chaque phase se conclut par une revue formelle **Go / No-Go** conjointe **DSI / RSSI**.

| Phase | Horizon | Objectif principal | Déploiement cible | Agents actifs |
| :--- | :--- | :--- | :--- | :--- |
| **V0 — POC** | 4 semaines | Prouver le socle Control Plane (`PEP/PDP`, `SoD`, `SHA-256`, `WORM`) | Local / Single-VM (`uv`, `pnpm`, `Ollama`) | **2 `AgentSpec`** (`agent-doc-qa`, `agent-dev-patch`) |
| **V1 — Pilote** | 6–8 semaines | Durcir pour la production sur un périmètre contrôlé (`app` + `BI`) | `Azure` / VNet privé (ou Souverain) | **6 `AgentSpec`** (cycle E2E + `BI` lecture seule) |
| **V2 — Échelle** | 3–6 mois | Industrialiser multi-équipes et modernisation legacy | Multi-tenant HA + DRP | **10–14 `AgentSpec`** (catalogue complet) |

---

## 2. Phase V0 — POC (4 semaines)

### 2.1 Objectif
Valider de bout en bout qu'un agent IA peut **lire** et **proposer des modifications de code** sans jamais détenir d'autorité de sécurité ni contourner la séparation des tâches (**SoD**).

### 2.2 Jalons & Livrables

| Semaine | Jalon | Livrables concrets |
| :--- | :--- | :--- |
| **S1** | Socle Control Plane | Auth locale signée (mock claims `Entra ID`), compilateur `AgentSpec` (`Pydantic v2`), moteur `PEP/PDP` (`Default Deny`), base `PostgreSQL` (`run_id`, `SoD`, `CAS` `SHA-256`). |
| **S2** | Lecture seule & Observabilité | `agent-doc-qa` (`pipeline`), RAG scopé (`app` / `BI`), routage `Ollama` local, journal `WORM` hash-chaîné (`prev_hash` / `entry_hash`), traces `OpenTelemetry`. |
| **S3** | Mutation gouvernée | `agent-dev-patch` (`producer_reviewer`), déclencheur `VS Code` (ou flux `Split-Plane` **Copilot-only**), portail `React` minimal pour revue diff + approbation `HITL`. |
| **S4** | Recette & Démo client | Publication exclusive sur branche `agent/<slice>-<run_id>-<short_sha>`, tests adversariaux `pytest` (cross-tenant, auto-approbation, `TOCTOU`), support de démo DSI/RSSI (15 min). |

### 2.3 Critères Go / No-Go (V0 → V1)
* **Go obligatoire (100 % verts) :**
  * `0` fuite inter-tenant / inter-équipe dans le RAG (`app` vs `BI`).
  * `0` auto-approbation possible (`approver_id == requester_id` → `403`).
  * `0` publication après modification du diff ou de `base_commit_sha` (`409 STALE_DIGEST`).
  * `0` push direct sur `main` depuis le Data Plane.
  * Chaîne `WORM` vérifiable de `RUN_REQUESTED` à `BRANCH_PUBLISHED`.
* **No-Go immédiat :** présence d'un secret en clair dans les logs/spans, contournement possible du `PEP`, ou dépendance non maîtrisée à un jeton IDE utilisateur côté serveur.

---

## 3. Phase V1 — Pilote Production (6 à 8 semaines)

### 3.1 Objectif
Rendre la plateforme **production-ready** sur **1 équipe `app` + 1 équipe `BI`**, avec identité d'entreprise réelle, stockage `WORM` immuable, réconciliation **SIEM** et plafonds **FinOps** bloquants.

### 3.2 Jalons & Livrables

| Période | Jalon | Livrables concrets |
| :--- | :--- | :--- |
| **S1–S2** | Identité & Sécurité SI | Fédération **`Microsoft Entra ID`** (`OIDC` + groupes `requester`, `architect`, `rssi`, `data-steward`), `mTLS` / `SPIFFE` inter-services, coffre de secrets managé. |
| **S3–S4** | Durcissement Exécution & Preuves | Sandboxing CI/tests (réseau coupé par défaut, quotas CPU/RAM), garde `MCP` anti-SSRF + `PIIGuard` avant tout repli `Azure OpenAI`, stockage `S3` / `Object Lock` (`WORM`), job de réconciliation `worm_seq` ↔ SIEM. |
| **S5–S6** | Cycle E2E & Périmètre BI | Déploiement de `agent-func-specs`, `agent-tech-arch`, `agent-uat-runner` (chaînage `func_sha256` → `arch_sha256` → `code_sha256` → `uat_report_sha256`) et `agent-bi-sql-ro` (compte `read-only`). |
| **S7–S8** | Résilience, FinOps & Pilote | Plafonds budgétaires bloquants (`Redis`/`PostgreSQL`), gestion des DLQ (`RabbitMQ`), tests `Vitest` + `Playwright`, runbooks d'incident (`anti-TOCTOU`, trou `WORM`, DRP). |

### 3.3 Critères Go / No-Go (V1 → V2)
* **Sécurité & Conformité :** validation RSSI sur la matrice `SoD` (incluant la suppléance), `0` vulnérabilité critique/haute ouverte, réconciliation `WORM` ↔ SIEM sans trou sur 30 jours glissants.
* **Fiabilité & FinOps :** tests de charge multi-utilisateurs concurrents réussis sur un même dépôt (`run_id` isolés), `0` dépassement budgétaire `FinOps` non bloqué, procédure de restauration (`RPO`/`RTO`) testée.
* **Adoption :** taux de passage CI/tests satisfaisant sur `agent-dev-patch` et validation métier sur les requêtes lecture seule `agent-bi-sql-ro`.

---

## 4. Phase V2 — Passage à l'Échelle (3 à 6 mois)

### 4.1 Objectif
Généraliser **Agent Harness** à l'ensemble du département informatique d'assurance en conservant un catalogue maîtrisé de **10 à 14 `AgentSpec`** (paramétrés par namespace/ACL plutôt que dupliqués par produit).

### 4.2 Jalons & Livrables
* **Catalogue complet (10–14 `AgentSpec`) :** ajout de `agent-remediation` (CVE/SAST), `agent-semantic-docs` (`BI`), `agent-audit-pack` (exports preuves `SOX` depuis `WORM`).
* **Modernisation Legacy (*Strangler Fig*) :** déploiement de `agent-legacy-extractor` et `agent-migration-port` pour migrer tranche par tranche les applications legacy (`PHP` / `Python`) vers `Rust` / `React`.
* **Interopérabilité d'orchestration :** ajout de l'adaptateur **`Microsoft Agent Framework`** aux côtés de `LangGraph`, sans modifier le Control Plane ni les politiques `PAP/PDP`.
* **Gouvernance fédérée (`PAP` en CI) :** comité de validation pour tout nouvel `AgentSpec` (propriétaire nommé, livrable auditable, tests adversariaux obligatoires).

### 4.3 Critères de Succès V2
* **Couverture :** adoption sur plusieurs domaines métiers (*Auto*, *IARD*, *Vie*) via le même socle `AgentSpec`.
* **Auditabilité continue :** génération automatisée des dossiers d'audit internes/réglementaires en moins d'une heure à partir des exports `WORM`.
* **Maîtrise des coûts :** ratio d'exécution locale (`Ollama` / souverain) optimisé et coût par cycle E2E stable et prévisible.

---

## 5. Matrice Synthétique des Portes Go / No-Go

| Domaine de contrôle | V0 (POC) | V1 (Pilote) | V2 (Échelle) |
| :--- | :--- | :--- | :--- |
| **Identité (`Entra ID` / `mTLS`)** | Claims locaux signés | `Entra ID` + `mTLS`/`SPIFFE` | Multi-tenant fédéré |
| **Intégrité (`SoD` + `SHA-256`)** | Tests unitaires/adversariaux | Concurrence multi-users + suppléance | Chaînage E2E généralisé |
| **Audit (`WORM` + SIEM)** | Chaîne `prev_hash` locale | `Object Lock` + réconciliation SIEM | Exports `SOX` automatisés |
| **FinOps** | Comptage & plafonds basiques | Hard-stop par équipe + DLQ | Pilotage coût par cycle E2E |
| **Mode `Copilot-only`** | Supporté (`Split-Plane`) | Supporté + contrôles GitHub Enterprise | Transition libre vers routeur hybride |