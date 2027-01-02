# Audit WORM & Corrélation SIEM (`worm-and-siem-mapping.md`)

| Métadonnée | Valeur |
| :--- | :--- |
| **Emplacement** | `docs/03-security-and-governance/worm-and-siem-mapping.md` |
| **Statut** | Référence V0 / V1 (SOX / SOC) |
| **Propriétaire** | SecOps / SRE |

---

## 1. Structure du Journal `WORM` Hash-Chaîné

Chaque événement critique est persisté en **append-only** (verrouillé côté infrastructure par `S3 Object Lock` en V1) avec une séquence monotone **`worm_seq`** par tenant et un chaînage cryptographique :

```text
entry_hash = SHA256(prev_hash || worm_seq || timestamp || tenant_id || event_type || payload_digest)
Événements obligatoires
event_type	Déclencheur	Criticité SIEM
RUN_REQUESTED	Ouverture d'un run par un utilisateur ou workflow	Info
DENY	Refus PEP / PDP (tenant, ACL, egress)	Medium / High
SOD_VIOLATION	Tentative d'auto-approbation ou rôle invalide	High
ANTI_TOCTOU_MISMATCH	Échec CAS (artifact_sha256 ou base_commit_sha)	Critical
HITL_APPROVED	Approbation humaine valide (SoD + SHA-256)	Info
BRANCH_PUBLISHED	Push contrôlé sur agent/*	Info
FINOPS_CUTOFF	Coupure budgétaire atteinte	Medium
2. Export OpenTelemetry & Corrélation

Chaque span/log émis vers l'OTel Collector (via mTLS en V1) inclut les attributs de corrélation suivants — sans payload sensible ni secret :

trace_id, span_id
harness.run_id, harness.tenant_id, harness.team
harness.worm_seq, harness.worm_entry_hash
harness.artifact_sha256, harness.decision
3. Réconciliation Continue WORM ↔ SIEM

Un job périodique (toutes les 5 minutes en V1) compare :

le dernier worm_seq écrit dans le stockage WORM ;
le dernier worm_seq indexé dans le SIEM ;
l'absence de trou de numérotation (gap) ou d'écart de prev_hash.

Toute anomalie déclenche une alerte SOC critique (WORM_SIEM_GAP).

---

### 7. `docs/03-security-and-governance/threat-model.md`

```markdown
# Analyse des Menaces — Modèle STRIDE (`threat-model.md`)

| Métadonnée | Valeur |
| :--- | :--- |
| **Emplacement** | `docs/03-security-and-governance/threat-model.md` |
| **Statut** | Référence V0 / V1 |
| **Propriétaire** | RSSI / Architecture Sécurité |

---

## 1. Analyse STRIDE & Mesures de Maîtrise

| Catégorie STRIDE | Menace type | Contre-mesure Agent Harness | Test de validation |
| :--- | :--- | :--- | :--- |
| **S** — *Spoofing* | Usurpation de `tenant_id` ou d'`approver_id` dans la requête HTTP ou le prompt. | Extraction exclusive depuis les claims `Entra ID` vérifiés côté serveur (`PEP`). | Test `pytest` avec header/body falsifié → `403`. |
| **T** — *Tampering* | Altération du patch ou de `main` après approbation humaine (*TOCTOU*). | Verrou **`CAS` (`SHA-256`)** liant `artifact_sha256` et `base_commit_sha`. | Test `pytest` modifiant 1 octet post-`HITL` → `409 STALE_DIGEST`. |
| **R** — *Repudiation* | Un utilisateur nie avoir demandé ou approuvé un changement. | Journal **`WORM`** hash-chaîné + `Object Lock` + corrélation `SIEM`. | Vérification cryptographique de la chaîne `prev_hash`. |
| **I** — *Information Disclosure* | Fuite RAG entre `app` et `BI`, ou envoi de PII vers le cloud. | Namespaces RAG + ACL stricts + **`PIIGuard`** *fail-closed* avant repli cloud. | Test cross-tenant RAG → `0` document retourné. |
| **D** — *Denial of Service* | Boucle infinie d'agents, saturation CI ou explosion de coûts LLM. | `max_retries` borné, quotas sandbox, hard-stop **`FinOps`**, DLQ (`RabbitMQ`). | Test dépassement budget → `429 FINOPS_BUDGET_EXCEEDED`. |
| **E** — *Elevation of Privilege* | Auto-approbation `SoD`, push direct sur `main` ou SSRF via outil `MCP`. | Règle `approver_id != requester_id`, branches `agent/*` + protection Git, proxy `MCP` anti-SSRF. | Tests adversariaux : auto-approbation (`403`), SSRF `169.254.169.254` bloqué. |

---

## 2. Prompt Injection & Risques Spécifiques LLM

* **Injection indirecte** (via un ticket, un document RAG ou un commentaire de code) : le LLM ne peut pas modifier les règles `PEP`/`PDP`, ni élargir `allowed_tools`, ni contourner la `SoD`.
* **Erreurs corrélées en revue** : le patron `producer_reviewer` utilise un **modèle ou prompt distinct** pour `Agent 2`, complété par des contrôles déterministes CI/SAST avant la porte humaine `HITL`.
* **Mode `Split-Plane` (`Copilot-only`)** : risque résiduel de fuite au niveau du prompt
