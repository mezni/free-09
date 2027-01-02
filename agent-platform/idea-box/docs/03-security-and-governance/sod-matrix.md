# Matrice de Séparation des Tâches (`sod-matrix.md`)

| Métadonnée | Valeur |
| :--- | :--- |
| **Emplacement** | `docs/03-security-and-governance/sod-matrix.md` |
| **Statut** | Référence V0 / V1 (SOX / RSSI) |
| **Propriétaire** | RSSI / Gouvernance |

---

## 1. Rôle de la SoD dans Agent Harness

La séparation des tâches (**Separation of Duties**) empêche qu'une même personne ne puisse **demander, produire et approuver** un livrable critique. La vérification est exécutée côté serveur à partir des claims **`Microsoft Entra ID`**.

> **Règle invariante :** `approver_id != requester_id` (et `!= producer_actor_id` si un acteur humain soumet le brouillon en mode `Split-Plane` Copilot).

---

## 2. Matrice par Porte `HITL` & Rôle

| Rôle `Entra ID` | Lancer `doc-qa` / `bi-sql-ro` | Lancer `dev-patch` / `tech-arch` | **HITL 1** (`func_sha256`) | **HITL 2** (`arch_sha256`) | **HITL 3** (`code_sha256`) | **HITL 4** (`uat_report_sha256`) | Modifier `PAP` / `AgentSpec` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Développeur (`app`)** | Oui | Oui | Non | Non | Oui *(si `!= requester`)* | Non | PR uniquement |
| **Tech Lead (`app`)** | Oui | Oui | Non | Consultatif | **Oui** | Consultatif | Revue |
| **Product Owner / Métier** | Oui | Non | **Oui** | Non | Non | **Oui** | Non |
| **Architecte** | Oui | Oui | Non | **Oui** | Optionnel | Non | **Oui** (avec RSSI) |
| **Data Steward / Actuaire (`BI`)** | Oui (`BI`) | Non | **Oui** *(BI)* | Consultatif | Non | **Oui** *(BI)* | Non |
| **RSSI / SecOps** | Audit | Non | Non | **Oui** *(sensible)* | Non | **Oui** *(Go-Live)* | **Approbateur** |

---

## 3. Règles de Suppléance (absence d'un approbateur)

* **Interdiction absolue** de désactiver la `SoD` « temporairement » ou de partager un compte d'approbation.
* En cas d'absence, le `PAP` autorise un **rôle suppléant explicite** (ex. `tech-lead-backup` ou `architect-deputy` mappé dans `Entra ID`).
* Toute approbation par suppléance inscrit un attribut `approval_mode: "delegated_backup"` dans le journal **`WORM`**.

