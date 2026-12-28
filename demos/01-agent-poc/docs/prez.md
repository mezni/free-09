---
marp: true
paginate: true
theme: default
header: "Agent Harness — POC Gouverné (Docker → Azure)"
footer: "Confidentiel • Présentation Client (DSI / RSSI)"
---

# Agent Harness
## Automatisation IA gouvernée pour équipes **App** & **BI**

- **Point d'entrée unique** : VS Code (MCP)
- **Sécurité par défaut** : *Default Deny*, zéro droit implicite
- **Traçabilité** : Audit **WORM** chaîné SHA-256
- **Trajectoire** : POC local Docker → Migration fluide vers **Azure**

---

## 1. Le besoin & le constat

- Les équipes **App** veulent accélérer les correctifs, tests et PR sans exposer `main` ni les secrets.
- Les équipes **BI** veulent interroger les données en langage naturel sans risque d'écriture (`DROP`, `DELETE`) ni fuite de **PII**.
- **Problème** : donner un accès direct aux agents LLM contourne la gouvernance existante.

> **Principe directeur** : l'agent n'est **jamais** une autorité de sécurité. Les contrôles sont déterministes et appliqués **hors du modèle**.

---

## 2. Architecture du POC

VS Code (.vscode/mcp.json)
│
▼
mcp-gateway (:8080)       ← Exposition stricte des outils (git_pr, bi_query)
│
▼
control-plane (:8000)      ← Auth, Default Deny, Guardrails, Anti-TOCTOU, Audit WORM
│           │
▼           ▼
git-bare    db-bi (PostgreSQL read-only)

- **Isolation d'exécution** : `worker/isolated_pytest.py` (`--network=none --read-only`)
- **Séparation des rôles** : `agent-dev` (App, PR uniquement) ≠ `agent-bi` (BI, lecture seule)

---

## 3. Garde-fous sécurité & conformité (RSSI)

| Risque | Contrôle déterministe | Résultat |
| :--- | :--- | :--- |
| Accès non authentifié | *Default Deny* (`resolve_principal`) | **`401 Unauthorized`** |
| Action hors rôle / branche `main` | RBAC / ABAC strict par outil | **`403 Forbidden`** |
| Injection SQL destructive | Blocage `DROP/DELETE/UPDATE/INSERT` + `LIMIT` forcé | **`403 Forbidden`** |
| Fuite de secrets / PII | Scan regex + masquage `email/ssn/phone` | **`403`** / `***REDACTED***` |
| Modification après validation (TOCTOU) | Vérification `X-Approval-Digest` SHA-256 | **`409 Conflict`** |
| Altération des logs | Journal append-only chaîné (`prev_hash` → `entry_hash`) | Preuve d'intégrité |

---

## 4. Scénario de démo live (5 minutes)

Exécutable en une commande via `./infra/scripts/demo_flow.sh` :

1. **Nominal BI (`200 OK`)** : `SELECT id, email, revenue FROM sales`
   → `LIMIT 100` injecté automatiquement + `email` masqué (`***REDACTED***`).
2. **Nominal App (`200 OK`)** : création de PR sur `feat/add-unit-test` (aucun push direct sur `main`).
3. **Blocage sécurité (`403 Forbidden`)** : tentative de `DROP TABLE users` stoppée avant la base.
4. **Contrôle d'intégrité** : lecture de la chaîne `audit.jsonl` (chaque `ALLOW` et `DENY` est horodaté et chaîné par `trace_id`).

---

## 5. Trajectoire de migration : Local → Azure

Le cœur métier (`guardrails.py`, `audit.py`, contrat MCP) reste **inchangé**. Seuls les adaptateurs basculent via `ENVIRONMENT=azure` :

| Brique | POC local (`ENVIRONMENT=local`) | Cible Azure (`ENVIRONMENT=azure`) |
| :--- | :--- | :--- |
| **Identité / IAM** | Headers mockés (`X-Agent-Role`) | **Microsoft Entra ID** (OIDC + RBAC/ABAC) |
| **Secrets** | `.env` local | **Azure Key Vault** + Managed Identity |
| **Hébergement** | Docker Compose | **Azure Container Apps** (TLS interne) |
| **Audit WORM** | `audit.jsonl` (SHA-256) | **Azure Blob Storage** (immutabilité WORM) |
| **CI/CD** | GitHub Actions (`ruff`, `pytest`, build) | Déploiement staging + smoke tests identiques |

---

## 6. Prochaines étapes proposées

1. **Validation POC** : revue conjointe DSI/RSSI avec `tests/test_poc_acceptance.py` et `demo_flow.sh`.
2. **Raccordement pilote Azure** : brancher `EntraIdAuthVerifier`, `KeyVaultSecretProvider` et `AzureBlobWormSink` dans `adapters.py`.
3. **Généralisation** : onboarding progressif de nouveaux outils MCP via specs déclara
