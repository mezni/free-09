# Agent Harness — Detailed Product View

| Métadonnée | Valeur |
|---|---|
| **Document** | `docs2/02-product-view.md` |
| **Statut** | Draft v1 |
| **Date** | 2027-01-01 |
| **Audience** | DSI, RSSI, Product, Architecture, Équipes `app` & `BI` |

---

## 1. Vision produit

**Agent Harness** est une plateforme de gouvernance d'exécution pour agents IA en entreprise régulée.  
Elle permet aux équipes d'utiliser des agents (code, documentation, BI, architecture, migration) **sans sacrifier la sécurité, la traçabilité ni la maîtrise des coûts**.

### Proposition de valeur

> Donner la vitesse des agents IA avec les garanties d'un Control Plane enterprise : identité vérifiée, politique déterministe, approbation humaine traçable, publication bornée, audit immuable.

### Promesse utilisateur

- Les **développeurs** obtiennent des propositions utiles (patchs, tests, docs) dans leurs outils.
- Les **architectes/PO** obtiennent des specs et ADR traçables.
- Les **analystes BI** obtiennent de l'aide SQL en lecture seule.
- Les **RSSI/DSI** obtiennent des contrôles enforceables et des preuves d'audit.

---

## 2. Problème produit

### Le problème

Les entreprises veulent adopter les agents IA, mais les solutions actuelles obligent à choisir entre :

- **Vitesse** (assistants/frameworks puissants, peu gouvernés), ou
- **Contrôle** (processus manuels lourds, perte de bénéfice IA).

### Symptômes observés

- POCs agents non industrialisés (pas de passage prod).
- Blocage RSSI sur les droits, les secrets, l'exfiltration de données, l'absence d'audit.
- Shadow IT : équipes qui branchent des outils IA sans politique commune.
- Revue humaine insuffisante : approbation sur un diff qui peut changer après coup (TOCTOU).
- Coûts LLM invisibles par équipe/projet.
- Inadéquation des outils code-only pour les besoins BI/architecture/compliance.

### Ce que le produit doit garantir

| Garantie | Description |
|---|---|
| **No authority to LLM** | Le LLM ne décide jamais des droits, de la publication, ni de la conformité. |
| **Default deny** | Toute action non explicitement autorisée est refusée. |
| **SoD** | Le demandeur ne peut pas approuver sa propre action sensible. |
| **Anti-TOCTOU** | L'approbation porte sur le digest SHA-256 exact de l'artefact. |
| **Scoped execution** | Accès limité au tenant/équipe/contexte autorisé. |
| **Bounded publication** | Publication uniquement sur branches `agent/*`, jamais `main`. |
| **Immutable evidence** | Événements critiques enregistrés en WORM hash-chaîné. |
| **FinOps control** | Budget par équipe/tenant, hard-stop ou fallback local. |

---

## 3. Personas et besoins

| Persona | Objectif | Frictions actuelles | Valeur Agent Harness |
|---|---|---|---|
| **Développeur app** | Corriger vite, écrire tests, comprendre code | Peur de casser, revue lente, outils non autorisés | Patch/test proposé + CI + PR gouvernée |
| **Tech Lead** | Garder qualité et maîtrise du repo | PR IA non fiables, risque merge | Revue agent + HITL SoD + digest exact |
| **Architecte** | Produire ADR/specs cohérentes | Dérive entre besoin/code/archi | Chaînage `func -> arch -> dev -> UAT` |
| **Analyste BI / Actuaire** | Explorer données en autonomie | Accès SQL risqué, PII, dépendance dev | SQL read-only assisté, PIIGuard, ACL |
| **RSSI / Compliance** | Prouver contrôle et conformité | Logs dispersés, pas de preuve forte | PEP/PDP, WORM, SIEM, politique versionnée |
| **DSI / FinOps** | Industrialiser IA avec ROI | Coûts opaques, solutions hétérogènes | Quotas, local-first, réutilisation existant |
| **Platform Engineer** | Opérer une plateforme sûre | Chaque équipe invente son agent | AgentSpec déclaratif, CI, patterns réutilisables |

---

## 4. Principes produit

1. **Sécurité déterministe avant intelligence** : la policy engine décide, pas le modèle.
2. **Complément, pas remplacement** : s'intègre à VS Code, GitHub, Copilot, Entra ID, Azure.
3. **Un livrable = une preuve** : 1 AgentSpec produit un artefact auditable (SHA-256).
4. **Human control at the right point** : HITL sur les actions sensibles, pas sur tout.
5. **Progressive rollout** : commencer en lecture seule, puis mutation gouvernée.
6. **Portabilité** : specs déclaratives, adaptateurs d'orchestration/modèles.
7. **Observabilité par défaut** : chaque run a un `run_id`, une trace, des décisions explicites.

---

## 5. Périmètre fonctionnel (modules)

### 5.1 Control Plane (autorité)

| Module | Rôle | Sorties |
|---|---|---|
| **Identity Guard** | Valide OIDC/Entra ID, dérive `tenant_id/team/roles` | Contexte d'identité serveur |
| **AgentSpec Compiler (PAP)** | Valide YAML AgentSpec/WorkflowSpec | Spec compilée/versionnée ou rejet |
| **Policy Engine (PDP)** | Évalue action/sujet/ressource/contexte | `ALLOW` / `DENY` + raison |
| **Policy Enforcement (PEP)** | Applique les décisions sur API/MCP/Git | 403/409/429 ou exécution autorisée |
| **CAS & Run State** | Verrouille artefacts/digests, gère états run | `PENDING`, `APPROVED_CAS`, `STALE_DIGEST`, `PUBLISHED` |
| **SoD Engine** | Bloque auto-approbation/rôles incompatibles | Décision SoD traçable |
| **FinOps Controller** | Mesure et limite tokens/coûts | Allow, fallback local, hard-stop |
| **WORM Audit Writer** | Journalise événements critiques hash-chaînés | Entrée WORM + `worm_seq` |
| **Publisher** | Publie uniquement vers `agent/*` après contrôles | Branche/PR gouvernée |
| **Observability/OTel** | Corrèle traces, métriques, logs | Trace `run_id` ↔ `worm_entry_hash` |

### 5.2 Data Plane (exécution bornée)

| Module | Rôle | Sorties |
|---|---|---|
| **Orchestrator Adapter** | Exécute graphes (LangGraph) | État d'exécution borné |
| **RAG Scoped Retriever** | Récupère docs par ACL tenant/équipe | Contexte autorisé/cité |
| **MCP Gateway** | Expose outils autorisés (repo, tests, DB RO) | Appels outils policy-gated |
| **Model Router** | Choisit Ollama local / Azure OpenAI | Réponse modèle selon policy |
| **PIIGuard** | Masque/détecte PII avant egress cloud | Payload autorisé ou bloqué |
| **Sandbox Runner** | Exécute tests/linters/SAST en isolation | Résultats CI |
| **Agent Roles** | Producer/Reviewer/QA selon AgentSpec | Artefact + revue |

### 5.3 Interfaces

| Interface | Utilisateur | Fonctions |
|---|---|---|
| **VS Code extension/command** | Dev / Architecte | Lancer run, soumettre diff Split-Plane, voir statut |
| **Portail User (React)** | Dev / BI / PO | Demande, suivi run, résultats sourcés |
| **Portail Admin/HITL (React)** | Tech Lead / RSSI / Architecte | Revue diff, digest SHA-256, approve/reject, DENY/FinOps |
| **API FastAPI** | Systèmes/CI | Soumission runs, callbacks CI, publication, audit export |

---

## 6. Catalogue produit (AgentSpecs)

| AgentSpec | Domaine | Pattern | Mutation | Phase | Valeur |
|---|---|---|---:|:---:|---|
| `agent-doc-qa` | app/BI docs | pipeline | Non | V0 | Réponse sourcée, onboarding |
| `agent-dev-patch` | app code | producer_reviewer | Oui (`agent/*`) | V0 | Bugfix/tests gouvernés |
| `agent-func-specs` | métier/archi | producer_reviewer | Oui (spec) | V1 | Règles/Gherkin traçables |
| `agent-tech-arch` | architecture | producer_reviewer | Oui (spec/ADR) | V1 | ADR/OpenAPI/SQL alignés |
| `agent-uat-runner` | QA/UAT | pipeline + runner | Non (rapport) | V1 | Scénarios UAT dérivés |
| `agent-bi-sql-ro` | BI | pipeline (read-only) | Non | V1 | SQL analytique sûr |
| `agent-remediation` | sécurité/app | producer_reviewer | Oui (`agent/*`) | V2 | CVE/SAST patch |
| `agent-semantic-docs` | BI | pipeline | Oui (doc) | V2 | Dictionnaire KPI |
| `agent-audit-pack` | compliance | pipeline | Non | V2 | Dossier d'audit |
| `agent-legacy-extractor` | legacy | producer_reviewer | Oui (spec) | V2 | Cartographie métier |
| `agent-migration-port` | legacy | producer_reviewer | Oui (`agent/*`) | V2 | Migration Strangler Fig |

---

## 7. Parcours utilisateur clés

### 7.1 Dev — bugfix gouverné (`agent-dev-patch`)

1. Dev déclenche un run depuis VS Code.
2. PEP/PDP vérifie identité, rôle, budget, périmètre repo.
3. Agent 1 propose patch + tests dans un workspace isolé.
4. Sandbox exécute tests/lint/SAST.
5. Agent 2 revoit le diff (modèle/prompt distinct).
6. Tech Lead approuve dans le portail (SoD + SHA-256).
7. Publisher crée `agent/<slice>-<run_id>-<short_sha>`.
8. WORM/SIEM enregistrent la preuve.

**Résultat :** PR accélérée, publiable, auditable.

### 7.2 BI — requête read-only (`agent-bi-sql-ro`)

1. Analyste BI pose une question métier.
2. PEP/PDP vérifie équipe BI et droits dataset.
3. RAG récupère dictionnaire KPI autorisé.
4. Agent génère SQL read-only.
5. Policy/DB role bloque toute écriture; limites rows/timeout appliquées.
6. Résultat + SQL + sources retournés.

**Résultat :** autonomie BI sans risque d'écriture ni fuite inter-équipe.

### 7.3 Architecture — E2E (`func -> arch -> dev -> UAT`)

1. PO valide `func_sha256` (HITL 1).
2. Architecte génère/revoit ADR/API/SQL liés au `func_sha256` (HITL 2).
3. Dev produit code/tests sur `agent/*` (HITL 3).
4. UAT runner exécute scénarios et produit `uat_report_sha256` (HITL 4).

**Résultat :** traçabilité complète du besoin à la preuve de test.

### 7.4 Copilot-only (Split-Plane)

1. Dev utilise Copilot dans VS Code pour générer un diff.
2. Le diff est soumis à Agent Harness (pas de push direct).
3. Harness calcule SHA-256, lance CI/SAST, applique SoD/HITL.
4. Publication sur `agent/*` + preuve WORM.

**Résultat :** Copilot conservé, gouvernance ajoutée.

---

## 8. Modèle de gouvernance produit

### Contrôles automatiques

- AuthN/AuthZ serveur (OIDC/Entra ID).
- PEP/PDP default deny.
- Validation AgentSpec schema.
- Scan secrets/PII/SSRF policy.
- FinOps quotas.
- CI/SAST/tests.

### Contrôles humains (HITL)

| Gate | Porteur | Déclencheur | Preuve |
|---|---|---|---|
| HITL 1 | PO/Métier | Spec fonctionnelle | `func_sha256` |
| HITL 2 | Architecte/RSSI | ADR/contrat technique | `arch_sha256` |
| HITL 3 | Tech Lead | Diff/code prêt à publier | `artifact_sha256 + base_commit_sha` |
| HITL 4 | QA/Métier/RSSI | Rapport UAT | `uat_report_sha256` |

### Politique SoD

- `approver_id != requester_id`
- approbateur habilité pour le gate
- décision liée au digest exact
- toute modification => `STALE_DIGEST`

---

## 9. Packaging et options de déploiement

| Option | Cible | Description |
|---|---|---|
| **Local POC** | V0 | Docker compose / VM, Ollama, Postgres, Redis, mock OIDC |
| **Pilote Azure privé** | V1 | VNet, Entra ID, S3/Object Lock équivalent, SIEM, mTLS |
| **Souverain / on-prem** | V1+ | Ollama/local models, stockage interne, SIEM interne |
| **Hybride** | V1+ | Local par défaut, escalade Azure OpenAI policy-gated |

### Intégrations

- **Identité** : Microsoft Entra ID (OIDC), groupes/rôles.
- **Code** : GitHub/Azure DevOps (branches protégées, PR).
- **IDE** : VS Code, GitHub Copilot (Split-Plane).
- **Models** : Ollama, Azure OpenAI (extensible).
- **Observabilité** : OpenTelemetry, SIEM.
- **Secrets** : vault managé (Azure Key Vault / équivalent).

---

## 10. KPI produit

| Catégorie | KPI | Cible indicative |
|---|---|---|
| Sécurité | Actions sensibles bloquées sans policy valide | 100% |
| Sécurité | Auto-approbations SoD | 0 |
| Intégrité | Publications avec digest modifié | 0 |
| Audit | Runs reconstruits avec preuve WORM | 100% critiques |
| Delivery | Temps demande → PR gouvernée | -30% à -60% vs manuel |
| Qualité | PR agent avec CI verte au 1er passage | >70% (V1) |
| BI | Requêtes BI read-only servies sans incident | 100% |
| FinOps | Dépassements budget non bloqués | 0 |
| Adoption | Runs/semaine par équipe pilote | croissance continue |

---

## 11. Contraintes et limites assumées

- Le produit ne remplace pas les moteurs métier déterministes (actuariat/tarification/paiement).
- L'efficacité dépend de la qualité des specs, ACL RAG et CI.
- HITL mal dimensionné peut ralentir le flux (d'où gates ciblées).
- L'intégration Entra ID/SIEM/Git peut demander un effort d'initialisation.
- Les modèles peuvent halluciner : d'où reviewer agent + CI + HITL.

---

## 12. Roadmap produit (synthèse)

| Phase | Valeur livrée | Risque retiré |
|---|---|---|
| **V0** | Doc QA + Dev Patch gouvernés | Faisabilité gouvernance (SoD/CAS/WORM) |
| **V1** | E2E + BI RO + identité entreprise | Industrialisation pilote régulé |
| **V2** | Catalogue complet + legacy + audit pack | Passage à l'échelle SI assurance |
