# Agent Harness — Functionalities

| Métadonnée | Valeur |
|---|---|
| **Document** | `docs2/05-functionalities.md` |
| **Statut** | Draft v1 |
| **Date** | 2027-01-01 |
| **Audience** | Product, DSI, RSSI, Architecture, Engineering |

---

## 1. Vue d'ensemble

Ce document liste les fonctionnalités d'**Agent Harness**, organisées par domaine. Chaque fonctionnalité indique son objectif, son comportement attendu et la phase cible.

**Légende phase :** `V0` POC | `V1` Pilote production-ready | `V2` Échelle.

---

## 2. Matrice des fonctionnalités

### 2.1 Identité, accès et gouvernance

| ID | Fonctionnalité | Description | Phase |
|---|---|---|---|
| F-IAM-01 | Authentification OIDC | Authentifie les utilisateurs via OIDC (mock signé en V0, Microsoft Entra ID en V1). Valide signature, issuer, audience, expiration. | V0/V1 |
| F-IAM-02 | Contexte identité serveur | Dérive côté serveur `tenant_id`, `team`, `roles`, `subject` depuis les claims vérifiés. Ignore les valeurs d'identité fournies par le client. | V0 |
| F-IAM-03 | RBAC/ABAC | Évalue les permissions selon rôle (RBAC) et attributs (tenant, équipe, ressource, sensibilité, environnement) (ABAC). | V0/V1 |
| F-IAM-04 | Default Deny | Refuse toute action non explicitement autorisée par policy. | V0 |
| F-IAM-05 | Separation of Duties (SoD) | Bloque l'auto-approbation : `approver_id != requester_id` (et `!= producer` selon policy/gate). | V0 |
| F-IAM-06 | Gestion des rôles/groupes | Mappe les groupes Entra ID vers rôles plateforme (`requester`, `approver`, `architect`, `rssi`, `data_steward`, `admin`). | V1 |
| F-IAM-07 | Suppléance contrôlée | Permet un approbateur de secours habilité selon policy, sans désactiver SoD. | V1 |
| F-IAM-08 | mTLS service-to-service | Authentifie les services internes (Control Plane, worker, MCP, publisher) par certificats (SPIFFE/SPIRE possible). | V1 |
| F-IAM-09 | Session & audit d'accès | Journalise connexions, refus d'accès, changements de rôle/policy. | V0/V1 |

### 2.2 Gestion des AgentSpecs & policies (PAP)

| ID | Fonctionnalité | Description | Phase |
|---|---|---|---|
| F-SPEC-01 | Catalogue AgentSpec | Stocke les définitions d'agents versionnées (`AgentSpec` YAML) dans `specs/`. | V0 |
| F-SPEC-02 | Validation schéma AgentSpec | Valide la structure et les contraintes avec Pydantic v2 (champs requis, types, patterns autorisés). | V0 |
| F-SPEC-03 | Lint policy de spec | Rejette les specs dangereuses : push `main`, egress non allowlisté, SoD absente sur mutation, budget absent. | V0 |
| F-SPEC-04 | Versioning & hash de spec | Calcule `spec_sha256`, conserve la version, associe chaque run à une version immutable. | V0 |
| F-SPEC-05 | WorkflowSpec | Définit les workflows multi-étapes (`func -> arch -> dev -> UAT`) avec gates HITL et digests requis. | V1 |
| F-SPEC-06 | Catalogue gouverné | Workflow de publication d'une nouvelle spec (PR + validation CI + approbation owner/RSSI). | V1/V2 |
| F-SPEC-07 | Paramétrage par contexte | Paramètre une spec par `tenant_id`, `team`, ACL RAG, modèle, budget, sans dupliquer la logique. | V0 |

### 2.3 Exécution des runs (orchestration)

| ID | Fonctionnalité | Description | Phase |
|---|---|---|---|
| F-RUN-01 | Création de run | Crée un run avec `run_id`, spec, requester, contexte, état initial `REQUESTED`. | V0 |
| F-RUN-02 | Machine d'état run | Gère les transitions : `REQUESTED -> POLICY_CHECKED -> QUEUED -> RUNNING -> ARTIFACT_READY -> PENDING_APPROVAL/READY_TO_PUBLISH -> PUBLISHED` (+ `DENIED/REJECTED/FAILED/STALE_DIGEST`). | V0 |
| F-RUN-03 | Idempotence | Empêche les doublons sur création, approbation, publication via idempotency keys. | V1 |
| F-RUN-04 | Dispatch asynchrone | Enfile les jobs d'exécution via RabbitMQ/broker; workers Data Plane consomment. | V1 (simple queue V0) |
| F-RUN-05 | Isolation de run | Isole workspace, contexte, artefacts et logs par `run_id`. | V0 |
| F-RUN-06 | Reprise contrôlée | Reprend ou rejoue un run selon policy (sans contourner les gates). | V1 |
| F-RUN-07 | Concurrence multi-utilisateurs | Supporte plusieurs runs parallèles sur le même repo avec branches distinctes. | V0 |
| F-RUN-08 | Timeout & quotas d'exécution | Limite durée, taille contexte, nombre d'outils, nombre d'itérations agent. | V0/V1 |

### 2.4 RAG & contexte

| ID | Fonctionnalité | Description | Phase |
|---|---|---|---|
| F-RAG-01 | Indexation documentaire | Indexe docs/sources autorisées (markdown, ADR, API specs, dictionnaire KPI). | V0 |
| F-RAG-02 | Recherche scopée | Filtre les résultats par `tenant_id`, `team`, `required_acl`, classification. | V0 |
| F-RAG-03 | Citations sources | Retourne les sources utilisées (fichier, version, extrait) avec la réponse. | V0 |
| F-RAG-04 | Contexte de run | Assemble le contexte autorisé (spec, demande, docs, diff, résultats CI) sans sur-exposition. | V0 |
| F-RAG-05 | Rédaction de données sensibles | Masque/retire PII et secrets du contexte avant appel modèle externe. | V1 |
| F-RAG-06 | Namespaces BI/app | Sépare les espaces de connaissance `app` et `BI` (et par tenant). | V0 |

### 2.5 Outils & MCP Gateway

| ID | Fonctionnalité | Description | Phase |
|---|---|---|---|
| F-MCP-01 | MCP Gateway policy-gated | Expose les outils MCP derrière PEP/PDP (allowlist par spec/rôle/équipe). | V0/V1 |
| F-MCP-02 | Outil lecture repo | Lit fichiers/commits autorisés dans un workspace isolé. | V0 |
| F-MCP-03 | Outil exécution tests | Lance tests/lint/SAST en sandbox (pytest, vitest, ruff, etc.). | V0 |
| F-MCP-04 | Outil SQL read-only | Exécute SQL `SELECT` sur compte read-only avec timeout/row limit/allowlist tables. | V1 |
| F-MCP-05 | Outil publication Git | Crée branche/push via publisher contrôlé (jamais outil LLM direct). | V0 |
| F-MCP-06 | Anti-SSRF / egress control | Bloque appels réseau non autorisés, IP privées/metadata, domaines hors allowlist. | V1 |
| F-MCP-07 | Journalisation des tool calls | Trace chaque appel outil (input metadata, décision, résultat, durée, reason_code). | V0 |
| F-MCP-08 | Quotas outils | Limite le nombre d'appels outils par run/spec. | V1 |

### 2.6 Modèles & routage

| ID | Fonctionnalité | Description | Phase |
|---|---|---|---|
| F-LLM-01 | Router multi-modèle | Route les requêtes vers Ollama local ou Azure OpenAI selon policy/spec. | V0/V1 |
| F-LLM-02 | Local-first | Utilise Ollama local par défaut pour réduire coût et exposition data. | V0 |
| F-LLM-03 | Escalade cloud policy-gated | Autorise Azure OpenAI seulement si policy, budget et PIIGuard le permettent. | V1 |
| F-LLM-04 | Budgets tokens/coût | Estime/vérifie budget avant appel; enregistre consommation réelle après appel. | V1 |
| F-LLM-05 | Hard-stop FinOps | Bloque les appels au-delà du quota (ou bascule en mode dégradé autorisé). | V1 |
| F-LLM-06 | Fallback déterministe | Bascule vers modèle local/policy-defined fallback sur erreur/quota. | V1 |
| F-LLM-07 | Traçabilité modèle | Enregistre modèle, version, paramètres, latence, tokens (sans données sensibles). | V0/V1 |

### 2.7 Revue, approbation HITL & intégrité

| ID | Fonctionnalité | Description | Phase |
|---|---|---|---|
| F-HITL-01 | File d'approbation | Affiche les runs en attente avec diff, résumé, risques, CI, digest. | V0 |
| F-HITL-02 | Approbation/rejet | Permet à un approbateur habilité d'approuver ou rejeter avec motif. | V0 |
| F-HITL-03 | Calcul digest SHA-256 | Calcule hash des artefacts (diff/spec/rapport) et l'associe au run. | V0 |
| F-HITL-04 | Vérification CAS anti-TOCTOU | Revalide le digest à l'approbation et avant publication; refuse en `409 STALE_DIGEST` si mismatch. | V0 |
| F-HITL-05 | Liaison base commit | Lie l'approbation à `base_commit_sha` pour détecter un changement de base. | V0 |
| F-HITL-06 | Gates HITL multiples | Supporte HITL 1-4 (func/arch/dev/UAT) selon WorkflowSpec. | V1 |
| F-HITL-07 | Commentaires de revue | Permet de laisser des commentaires/motifs structurés de rejet. | V1 |
| F-HITL-08 | Délégation/suppléance | Autorise un approbateur de secours selon policy, avec trace. | V1 |

### 2.8 Publication Git & CI

| ID | Fonctionnalité | Description | Phase |
|---|---|---|---|
| F-GIT-01 | Création branche agent | Crée une branche `agent/<slice>-<run_id>-<short_sha>`. | V0 |
| F-GIT-02 | Push borné | Autorise le push uniquement vers `agent/*`; interdit `main` et force-push. | V0 |
| F-GIT-03 | Vérification pré-publication | Vérifie approbation, SoD, CAS, statut CI avant push. | V0 |
| F-GIT-04 | PR/MR assistée | Prépare métadonnées de PR (titre, description, digest, run_id, résultats CI). | V1 |
| F-GIT-05 | Gestion conflit/base stale | Détecte base changée; marque le run `STALE_DIGEST` et demande rebase/re-run. | V0 |
| F-GIT-06 | Support GitHub/Azure DevOps | Abstraction publisher pour forges supportées. | V1/V2 |

### 2.9 Audit, preuve & conformité

| ID | Fonctionnalité | Description | Phase |
|---|---|---|---|
| F-AUD-01 | Journal WORM append-only | Enregistre les événements critiques en stockage append-only. | V0 (local) |
| F-AUD-02 | Hash chain | Chaîne les événements (`prev_hash`, `entry_hash`) pour détecter altération. | V0 |
| F-AUD-03 | Séquence monotone | Attribue `worm_seq` monotone pour détecter trous/duplications. | V0/V1 |
| F-AUD-04 | Réconciliation SIEM | Envoie/compare les événements WORM avec SIEM; alerte sur gap. | V1 |
| F-AUD-05 | Export dossier d'audit | Génère un pack d'audit par run/période (JSON/MD/PDF). | V2 |
| F-AUD-06 | Reconstruction de run | Permet de reconstruire la chaîne demande → policy → artefact → approbation → publication. | V0/V1 |
| F-AUD-07 | Rétention & legal hold | Applique les durées de rétention et verrouillage légal (Object Lock). | V1 |

### 2.10 Observabilité & opérations

| ID | Fonctionnalité | Description | Phase |
|---|---|---|---|
| F-OBS-01 | Traces OpenTelemetry | Trace les runs, étapes, tool calls, appels modèle, décisions policy. | V0 |
| F-OBS-02 | Corrélation IDs | Corrèle `trace_id`, `run_id`, `tenant_id`, `artifact_sha256`, `worm_event_id`. | V0/V1 |
| F-OBS-03 | Métriques | Expose taux de refus, latence, coût, taux CI verte, stale digest, taux publication. | V1 |
| F-OBS-04 | Logs structurés | Logs JSON avec `reason_code`, sans secrets/PII. | V0 |
| F-OBS-05 | Alerting | Alerte sur gap WORM/SIEM, budget dépassé, échec sandbox, tentatives bypass. | V1 |
| F-OBS-06 | Dashboard FinOps | Vue coûts/tokens par tenant/équipe/run/spec/modèle. | V1 |
| F-OBS-07 | Runbooks | Procédures incident (TOCTOU, WORM gap, fallback modèle, révocation accès). | V1 |

### 2.11 Portails & expérience utilisateur

| ID | Fonctionnalité | Description | Phase |
|---|---|---|---|
| F-UI-01 | Portail User | Lancer un run, voir statut, consulter résultats/citations. | V0 |
| F-UI-02 | Portail Admin/HITL | Revoir diff, SHA-256, CI, historique, approbation/rejet. | V0 |
| F-UI-03 | Vue détail run | Timeline des étapes, décisions policy, artefacts, liens branche/PR. | V0/V1 |
| F-UI-04 | Vue refus explicites | Affiche les DENY avec `reason_code` actionnable. | V0 |
| F-UI-05 | Gestion AgentSpecs (lecture) | Liste les specs disponibles, version, owner, phase, pattern. | V1 |
| F-UI-06 | Dashboard audit/FinOps | Vues RSSI/DSI sur preuves, coûts, volumes, incidents. | V1/V2 |
| F-UI-07 | Contrôles d'accès UI | Masque/autorise les actions selon rôle (RBAC UI + enforcement API). | V0 |

### 2.12 Intégrations développeur

| ID | Fonctionnalité | Description | Phase |
|---|---|---|---|
| F-IDE-01 | Commande VS Code "Run Agent" | Lance `agent-doc-qa` / `agent-dev-patch` depuis VS Code. | V0 |
| F-IDE-02 | Soumission Split-Plane | Envoie un diff Copilot/local au Control Plane pour gouvernance. | V0 |
| F-IDE-03 | Statut run dans IDE | Affiche statut, lien portail, lien branche/PR. | V1 |
| F-IDE-04 | Auth IDE | Utilise flux OIDC/device flow compatible entreprise. | V1 |
| F-IDE-05 | Intégration CI | Déclenche checks CI sur artefacts/runs et remonte statuts. | V0/V1 |

### 2.13 Administration plateforme

| ID | Fonctionnalité | Description | Phase |
|---|---|---|---|
| F-ADM-01 | Gestion des policies | Versionne et déploie les règles PDP/PAP. | V1 |
| F-ADM-02 | Gestion des budgets | Configure quotas par tenant/équipe/spec/modèle. | V1 |
| F-ADM-03 | Gestion des connecteurs | Configure repos, modèles, SIEM, stockage, broker. | V1 |
| F-ADM-04 | Gestion des namespaces RAG | Configure sources, ACL, rafraîchissement d'index. | V1 |
| F-ADM-05 | Feature flags / rollout | Active progressivement les specs et capacités par équipe. | V1 |
| F-ADM-06 | Backup/restore | Sauvegarde/restauration Postgres/Redis/index/WORM metadata. | V1 |

---

## 3. Fonctionnalités par priorité (MVP -> scale)

### V0 — MVP gouverné (must-have)
- F-IAM-01/02/03/04/05
- F-SPEC-01/02/03/04/07
- F-RUN-01/02/05/07/08
- F-RAG-01/02/03/04/06
- F-MCP-01/02/03/05/07
- F-LLM-01/02/07
- F-HITL-01/02/03/04/05
- F-GIT-01/02/03/05
- F-AUD-01/02/06
- F-OBS-01/04
- F-UI-01/02/03/04/07
- F-IDE-01/02

### V1 — Pilote production-ready
- F-IAM-06/07/08/09
- F-SPEC-05/06
- F-RUN-03/04/06
- F-RAG-05
- F-MCP-04/06/08
- F-LLM-03/04/05/06
- F-HITL-06/07/08
- F-GIT-04/06
- F-AUD-03/04/07
- F-OBS-02/03/05/06/07
- F-UI-05/06
- F-IDE-03/04/05
- F-ADM-01/02/03/04/05/06

### V2 — Scale & industrialisation
- F-SPEC-06 (gouvernance étendue)
- F-AUD-05
- Catalogue AgentSpecs additionnels (remediation, semantic-docs, audit-pack, legacy extraction/migration)
- HA/DRP multi-tenant, exports compliance avancés, portabilité orchestrateur.

---

## 4. Critères d'acceptation transverses

Une fonctionnalité est considérée livrée si :

- **Sécurité** : policy default-deny appliquée, test négatif présent.
- **Traçabilité** : événement OTel et/ou WORM selon criticité.
- **Intégrité** : artefact critique hashé SHA-256 si applicable.
- **Isolation** : tenant/équipe/run respectés.
- **UX** : statut/action compréhensible (dont reason_code en cas de refus).
- **Test** : test automatisé (unit/intégration/E2E selon niveau). 

---

## 5. Hors périmètre fonctionnel explicite

- Auto-merge sur `main` sans contrôle humain/policy.
- Actions métier irréversibles autonomes (paiement, indemnisation, décision finale actuarielle).
- Exécution d'outils non allowlistés.
- Accès données hors ACL tenant/équipe.
- Contournement SoD ou CAS pour "urgence" non gouvernée.
