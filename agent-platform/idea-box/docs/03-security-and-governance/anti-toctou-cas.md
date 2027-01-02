# Verrouillage Anti-TOCTOU & CAS `SHA-256` (`anti-toctou-cas.md`)

| Métadonnée | Valeur |
| :--- | :--- |
| **Emplacement** | `docs/03-security-and-governance/anti-toctou-cas.md` |
| **Statut** | Référence V0 / V1 |
| **Propriétaire** | Architecture / Sécurité |

---

## 1. Le Risque TOCTOU (*Time-of-Check to Time-of-Use*)

Entre le moment où un humain approuve un artefact (**Check**) et le moment où le système le publie ou l'envoie à l'étape suivante (**Use**), le contenu peut être altéré :
* modification silencieuse du diff dans l'espace de travail ;
* nouveau commit poussé sur `main` par un autre développeur ;
* modification des règles métier (`func_specs`) après validation de l'architecture.

---

## 2. Mécanisme CAS (*Compare-And-Swap*)

Toute approbation **`HITL`** enregistre dans `PostgreSQL` un tuple immuable :

```json
{
  "run_id": "run-2026-0412",
  "tenant_id": "ins-fr-01",
  "stage": "HITL_3_CODE",
  "artifact_sha256": "9f2a4c...",
  "base_commit_sha": "a1b2c3d4",
  "approver_id": "bob@company.com",
  "approved_at": "2026-12-31T20:00:00Z"
}

Avant toute publication sur agent/<slice>-<run_id>-<short_sha> (ou démarrage de l'étape suivante), le Git Publisher / PEP recalcule :

current_artifact_sha256 == approved.artifact_sha256
current_base_commit_sha == approved.base_commit_sha

Si l'une des deux conditions échoue (transaction PostgreSQL avec verrou optimiste), la transition est refusée (409 STALE_DIGEST).

3. Machine à États
stateDiagram-v2
    [*] --> DRAFT_READY
    DRAFT_READY --> PENDING_HITL: Calcul artifact_sha256 + base_commit_sha
    PENDING_HITL --> APPROVED_CAS: HITL_APPROVE (SoD OK)
    PENDING_HITL --> REJECTED: HITL_REJECT
    APPROVED_CAS --> PUBLISHED: CAS OK (digests identiques)
    APPROVED_CAS --> STALE_DIGEST: Mismatch SHA-256 ou base_commit_sha (409)
    STALE_DIGEST --> DRAFT_READY: Rebase / nouveau run_id requis
4. Chaînage E2E des Preuves
agent-tech-arch exige func_sha256 à l'état APPROVED_CAS.
agent-dev-patch exige arch_sha256 à l'état APPROVED_CAS.
agent-uat-runner exige func_sha256 et code_sha256.

Toute modification en amont invalide automatiquement les étapes avales (DIGEST_MISMATCH_BLOCKED tracé dans WORM).



---

### 5. `docs/03-security-and-governance/pii-and-mcp-guardrails.md`

```markdown
# Garde-fous PII, RAG & Passerelle MCP (`pii-and-mcp-guardrails.md`)

| Métadonnée | Valeur |
| :--- | :--- |
| **Emplacement** | `docs/03-security-and-governance/pii-and-mcp-guardrails.md` |
| **Statut** | Référence V0 / V1 |
| **Propriétaire** | Sécurité / Data (`BI`) |

---

## 1. Protection des Données Personnelles (`PIIGuard`)

En contexte **assurance** (données clients, santé, contrats, sinistres), le module **`PIIGuard`** s'exécute **avant tout appel vers un modèle cloud** (`mode: "redact_before_cloud"`) :

* Détection et masquage déterministes (regex + NER local) : numéros de police, IBAN, NIR/SSN, emails, téléphones, noms/adresses identifiés.
* **Politique par défaut :** si le `PIIGuard` échoue ou dépasse son timeout, l'escalade cloud est **bloquée** (`fail-closed`), et le run reste sur `Ollama` local ou s'arrête.
* **Mode `BI` (`agent-bi-sql-ro`)** : exécution via un compte SQL strictement **`read-only`**, limitation du nombre de lignes retournées et timeout court.

---

## 2. Isolation RAG & Cache Scopé

* **Namespaces obligatoires :** `tenant:{tenant_id}:team:{team}:{domain}` (ex. `tenant:ins-01:team:bi:kpi`).
* **Filtrage ACL à l'ingestion et à la requête :** un document sans tag `required_acl` correspondant au sujet authentifié est invisible.
* **Clé de cache scopée :** `cache_key = hash(tenant_id, team, rules_version, repo_ref, normalized_query)`. Aucun partage de cache inter-tenant ni entre `app` et `BI`.

---

## 3. Durcissement de la Passerelle `MCP` (Anti-SSRF)

* **Liste blanche explicite d'outils et de domaines** déclarée dans l'`AgentSpec`.
* **Blocage réseau anti-SSRF** : rejet des adresses IP privées (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`), loopback (`127.0.0.1`), link-local et endpoints de métadonnées cloud (`169.254.169.254`).
* **Limites d'exécution** : quotas CPU/RAM/durée, troncature des réponses volumineuses et journalisation de chaque invocation dans `WORM`.

