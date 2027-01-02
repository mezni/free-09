# Modèle Zero Trust (`zero-trust-model.md`)

| Métadonnée | Valeur |
| :--- | :--- |
| **Emplacement** | `docs/03-security-and-governance/zero-trust-model.md` |
| **Statut** | Référence V0 / V1 |
| **Propriétaire** | RSSI / Architecture Sécurité |
| **Audience** | RSSI, DSI, Architectes, Développeurs |

---

## 1. Principe Directeur

**Agent Harness** applique un modèle **Zero Trust** strict : **aucun composant du Data Plane (LLM, orchestrateur `LangGraph`, outil `MCP`, runner CI) n'est une autorité de sécurité**. Toutes les décisions d'autorisation, d'isolation et d'intégrité sont exécutées de manière **déterministe** par le Control Plane (`FastAPI`).

---

## 2. Les 5 Invariants de Sécurité

| Invariant | Implémentation | Comportement en cas de violation |
| :--- | :--- | :--- |
| **1. Default Deny** | Toute action non explicitement autorisée par le `PDP` est refusée. | `403 FORBIDDEN` + événement `DENY` dans `WORM`. |
| **2. Isolation tenant dérivée serveur** | `tenant_id`, `team` (`app`/`BI`) et `roles` proviennent uniquement des claims `OIDC` / `Entra ID` vérifiés. Jamais du body JSON ni du prompt. | Rejet immédiat (`401`/`403`). |
| **3. Moindre privilège** | Chaque `AgentSpec` déclare une liste blanche stricte d'outils (`allowed_tools`) et de namespaces RAG. | Blocage au niveau du `PEP` et de la passerelle `MCP`. |
| **4. Séparation des tâches (`SoD`)** | L'approbateur d'une transition `HITL` doit être distinct du demandeur (`approver_id != requester_id`). | `403 SOD_VIOLATION` + trace `WORM`. |
| **5. Zéro mutation directe `main`** | Le `Git Publisher` n'écrit que sur `agent/<slice>-<run_id>-<short_sha>`. | Blocage `PEP` + *branch protection rules* côté forge Git. |

---

## 3. Identités & Frontières de Confiance

* **Utilisateurs (`Entra ID` / `OIDC`)** : jetons JWT validés (signature, `iss`, `aud`, `exp`). En V0 local, mode signé de test sans contournement de la logique de vérification.
* **Services inter-plans (`mTLS` / `SPIFFE` en V1)** : authentification mutuelle entre Control Plane, orchestrateur, passerelle `MCP`, runner sandbox et `Git Publisher`.
* **Secrets** : stockés dans un coffre managé, injectés au strict nécessaire en mémoire, **jamais** exposés aux prompts, aux logs `OpenTelemetry` ni au journal `WORM`.

