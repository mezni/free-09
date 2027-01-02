# Séparation PAP / PDP / PEP (`pep-pdp-pap.md`)

| Métadonnée | Valeur |
| :--- | :--- |
| **Emplacement** | `docs/03-security-and-governance/pep-pdp-pap.md` |
| **Statut** | Référence V0 / V1 |
| **Propriétaire** | Sécurité / Plateforme |

---

## 1. Architecture des Politiques

| Composant | Rôle | Support technique |
| :--- | :--- | :--- |
| **PAP** (*Policy Administration Point*) | Stocke, versionne et valide les politiques déclaratives. | Fichiers `AgentSpec` / `WorkflowSpec` YAML validés par **`Pydantic v2`** en CI. |
| **PDP** (*Policy Decision Point*) | Évalue de façon déterministe une requête `(sujet, action, ressource, contexte)`. | Moteur Python pur (sans I/O non bornée ni appel LLM). |
| **PEP** (*Policy Enforcement Point*) | Intercepte chaque appel HTTP, outil `MCP` ou publication Git et applique la décision du `PDP`. | Middlewares **`FastAPI`**, proxy **`MCP`**, garde **`Git Publisher`**. |

---

## 2. Règles d'Évaluation du PDP

1. **Vérifier l'identité** : jeton valide + extraction serveur de `(user_id, tenant_id, team, roles)`.
2. **Vérifier le périmètre (`ABAC`)** : `resource.tenant_id == subject.tenant_id` et `resource.team in subject.allowed_teams`.
3. **Vérifier l'action & l'état** : transition autorisée dans la machine à états du `run_id`.
4. **Vérifier la `SoD`** : si action `HITL_APPROVE`, alors `approver_id != requester_id` et rôle présent dans `approver_roles`.
5. **Vérifier le budget `FinOps`** : quota équipe/tenant non dépassé avant appel modèle.
6. **Vérifier l'egress** : si fournisseur cloud (`Azure OpenAI`), exiger `require_pdp_egress_check: true` + `PIIGuard` actif.

**Sortie standardisée :** `Decision(effect="ALLOW" | "DENY", reason_code="...", policy_version="...")`.

---

## 3. Codes de Retour PEP

| Code HTTP | `reason_code` | Signification |
| :---: | :--- | :--- |
| `401` | `UNAUTHENTICATED` | Jeton absent, expiré ou signature invalide. |
| `403` | `TENANT_MISMATCH` | Tentative d'accès inter-tenant ou inter-équipe (`app` ↔ `BI`). |
| `403` | `SOD_VIOLATION` | Auto-approbation ou rôle non habilité pour cette porte `HITL`. |
| `403` | `EGRESS_DENIED` | Appel cloud ou outil externe bloqué par politique. |
| `409` | `STALE_DIGEST` | Digest `SHA-256` ou `base_commit_sha` modifié après approbation. |
| `429` | `FINOPS_BUDGET_EXCEEDED` | Plafond tokens/coût atteint pour le run ou l'équipe. |

