# Agent Harness — Detailed Use Cases

| Métadonnée | Valeur |
|---|---|
| **Document** | `docs2/03-use-cases.md` |
| **Statut** | Draft v1 |
| **Date** | 2027-01-01 |
| **Audience** | DSI, RSSI, Product, Architectes, Équipes `app` & `BI` |

---

## 1. Convention de lecture

Chaque cas d'usage est décrit avec :
- **Problème** : douleur métier/technique.
- **Acteurs** : persona déclencheur et validateurs.
- **Déclencheur** : événement d'entrée.
- **Flux** : séquence Control Plane / Data Plane.
- **Contrôles** : garde-fous sécurité/gouvernance.
- **Artefacts** : sorties auditées.
- **KPI** : mesure de succès.

> Convention : publication uniquement sur `agent/<slice>-<run_id>-<short_sha>`. Toute approbation sensible est liée à un digest SHA-256 et à la SoD.

---

## 2. Vue synthétique

| ID | Use case | Domaine | AgentSpec | Phase | Mutation | Valeur principale |
|---|---|---|---|:---:|:---:|---|
| UC-01 | Assistant documentaire scopé | app/BI | `agent-doc-qa` | V0 | Non | Réponses sourcées sans fuite |
| UC-02 | Bugfix + tests gouvernés | app | `agent-dev-patch` | V0 | Oui | PR rapide et contrôlée |
| UC-03 | Soumission Copilot Split-Plane | app | `agent-dev-patch` | V0 | Oui | Garder Copilot, ajouter contrôle |
| UC-04 | Spec fonctionnelle traçable | architecture | `agent-func-specs` | V1 | Oui (spec) | Réduire ambiguïté métier |
| UC-05 | ADR/contrat technique aligné | architecture | `agent-tech-arch` | V1 | Oui (spec) | Cohérence func→arch |
| UC-06 | UAT dérivé et exécutable | QA/métier | `agent-uat-runner` | V1 | Non (rapport) | Preuve de conformité |
| UC-07 | SQL analytique read-only | BI | `agent-bi-sql-ro` | V1 | Non | Autonomie BI sécurisée |
| UC-08 | Remédiation CVE/SAST | sécurité/app | `agent-remediation` | V2 | Oui | Réduction backlog vulnérabilités |
| UC-09 | Dossier d'audit SOX/RSSI | compliance | `agent-audit-pack` | V2 | Non | Audit rapide et prouvable |
| UC-10 | Documentation KPI/sémantique | BI | `agent-semantic-docs` | V2 | Oui (doc) | Dictionnaire KPI fiable |
| UC-11 | Extraction legacy | modernisation | `agent-legacy-extractor` | V2 | Oui (spec) | Comprendre l'existant |
| UC-12 | Migration Strangler Fig | modernisation | `agent-migration-port` | V2 | Oui | Moderniser sans big bang |

---

## 3. Use cases détaillés

### UC-01 — Assistant documentaire scopé (`agent-doc-qa`)

**Problème**  
Les développeurs et analystes perdent du temps à chercher conventions, procédures et standards (API, sécurité, déploiement), et les assistants généralistes risquent de mélanger des contextes `app`/`BI`.

**Acteurs**  
- Déclencheur : Développeur `app` ou Analyste `BI`
- Contrôle : PEP/PDP, RAG ACL
- Consultation : Tech Lead / Architecte (optionnel)

**Déclencheur**  
Question posée depuis VS Code ou portail : "Quelle est la procédure de déploiement API ?" / "Quelle est la définition du KPI sinistralité ?"

**Flux**
1. L'utilisateur s'authentifie (OIDC/Entra ID en V1, mock signé en V0).
2. Le PEP dérive `tenant_id`, `team`, rôles côté serveur.
3. Le PDP autorise l'action `doc_qa:query` pour ce périmètre.
4. Le RAG récupère uniquement les documents autorisés (`tenant/team/ACL`).
5. Le modèle (Ollama local par défaut) génère une réponse avec citations.
6. La réponse et les métadonnées de sources sont journalisées (OTel + événement audit).

**Contrôles**
- Default deny si action/rôle/périmètre non autorisé.
- Filtre RAG strict `tenant_id + team + required_acl`.
- Pas d'accès internet hors policy.
- Pas de mutation Git/DB.

**Artefacts**
- Réponse sourcée (liens/fichiers/versions).
- Trace OTel avec `run_id`.

**KPI**
- Temps de recherche réduit.
- 0 document hors périmètre retourné.
- % réponses avec citations valides.

---

### UC-02 — Bugfix + tests gouvernés (`agent-dev-patch`)

**Problème**  
Les bugfix assistés par IA accélèrent la production de code, mais créent un risque de régression, de push non contrôlé et d'auto-approbation.

**Acteurs**  
- Déclencheur : Développeur `app`
- Reviewer agent : Agent 2 (modèle/prompt distinct)
- Approbateur humain : Tech Lead (SoD)
- Contrôle : PEP/PDP, sandbox CI, CAS, Publisher, WORM

**Déclencheur**  
Demande depuis VS Code : "Corriger le bug de calcul X et ajouter tests unitaires."

**Flux**
1. Déclenchement du run `agent-dev-patch` (AgentSpec validé).
2. PEP/PDP vérifie identité, rôle, budget FinOps, repo autorisé.
3. Agent 1 (producer) analyse le contexte autorisé et propose patch + tests.
4. Sandbox exécute `pytest`/`vitest`/`ruff`/SAST selon stack cible.
5. Agent 2 (reviewer) critique le diff, risques, couverture.
6. Le Control Plane calcule `artifact_sha256` (et lie `base_commit_sha`).
7. Tech Lead approuve/rejette en portail HITL (SoD obligatoire).
8. En cas d'approbation, Publisher pousse sur `agent/<slice>-<run_id>-<short_sha>`.
9. WORM enregistre `RUN_REQUESTED`, `HITL_APPROVED/REJECTED`, `BRANCH_PUBLISHED`.

**Contrôles**
- Pas de push sur `main`.
- `approver_id != requester_id` (et != producer selon policy).
- `409 STALE_DIGEST` si diff/base change après approbation.
- Budget FinOps vérifié avant appels modèle.
- Sandbox sans réseau par défaut.

**Artefacts**
- Diff patché + tests.
- Rapport CI/SAST.
- Avis reviewer agent.
- Décision HITL.
- Entrée WORM chaînée.

**KPI**
- Délai bugfix → branche publiable.
- % runs avec CI verte.
- 0 contournement SoD/TOCTOU.

---

### UC-03 — Copilot Split-Plane (gouvernance sans remplacer Copilot)

**Problème**  
L'entreprise a déjà GitHub Copilot, mais pas de contrôle enterprise unifié sur approbation, digest, publication et audit.

**Acteurs**  
- Déclencheur : Développeur avec Copilot
- Contrôle : Agent Harness Control Plane
- Approbateur : Tech Lead / Architecte

**Déclencheur**  
Le dev génère un diff avec Copilot dans VS Code puis choisit "Submit to Agent Harness".

**Flux**
1. Copilot génère une proposition localement (hors autorité de publication).
2. L'extension VS Code envoie le diff + métadonnées au Control Plane.
3. Harness calcule `artifact_sha256`, enregistre le run.
4. CI/SAST/tests s'exécutent en sandbox.
5. Reviewer agent (optionnel) ou policy gate évalue les risques.
6. HITL SoD approuve le digest exact.
7. Publisher crée la branche `agent/*`; WORM journalise.

**Contrôles**
- Copilot ne publie jamais directement.
- Même gates que les runs natifs (CAS, SoD, WORM, FinOps).
- Rejet si artefact modifié post-approbation.

**Artefacts**
- Diff soumis (horodaté).
- Hash SHA-256.
- Résultats CI.
- Preuve d'approbation/publication.

**KPI**
- % de propositions Copilot passant par le canal gouverné.
- Réduction du shadow IT.
- 0 merge non gouverné sur périmètre pilote.

---

### UC-04 — Spécification fonctionnelle traçable (`agent-func-specs`)

**Problème**  
Les besoins métier assurance (éligibilité, franchises, plafonds, exclusions) sont ambigus, ce qui provoque des dérives coûteuses en dev et UAT.

**Acteurs**  
- Déclencheur : Product Owner / Métier
- Reviewer : Architecte métier / QA
- Approbateur : PO/Métier (HITL 1)

**Déclencheur**  
Nouveau besoin ou évolution de règle (ex. "Règle de franchise sinistre auto").

**Flux**
1. Soumission du besoin (texte, ticket, doc).
2. RAG récupère règles internes et contraintes existantes.
3. Agent 1 produit spec structurée + cas limites + Gherkin.
4. Agent 2 vérifie complétude, ambiguïtés, contradictions.
5. PO valide en HITL 1.
6. Control Plane fige `func_sha256`.

**Contrôles**
- Citations de sources internes.
- Validation humaine obligatoire (HITL 1).
- Versionnement de la spec.

**Artefacts**
- Spec fonctionnelle.
- Scénarios Gherkin.
- `func_sha256`.

**KPI**
- Diminution des retours "besoin incompris".
- % specs validées du premier cycle.

---

### UC-05 — Architecture technique alignée (`agent-tech-arch`)

**Problème**  
Les designs techniques dérivent des règles métier validées ou manquent de preuves de conformité sécurité.

**Acteurs**  
- Déclencheur : Architecte
- Approbateur : Architecte + RSSI (HITL 2)
- Contrôle : PEP/PDP, CAS

**Déclencheur**  
`func_sha256` validé disponible.

**Flux**
1. Lancement `agent-tech-arch` avec référence `func_sha256`.
2. PEP/PDP vérifie présence et validité du digest fonctionnel.
3. Agent 1 propose ADR, OpenAPI, schéma SQL, impacts SI.
4. Agent 2 audite sécurité, traçabilité, conformité AgentSpec.
5. Architecte/RSSI approuve (HITL 2).
6. Control Plane fige `arch_sha256`.

**Contrôles**
- Blocage `409 STALE_DIGEST`/`DIGEST_MISMATCH` si `func_sha256` invalide.
- SoD si requis.
- ADR et contrats versionnés.

**Artefacts**
- ADR Markdown.
- Contrat OpenAPI.
- Schéma SQL/migration.
- `arch_sha256`.

**KPI**
- Traçabilité func→arch complète.
- Réduction des rework archi en dev.

---

### UC-06 — UAT gouvernée (`agent-uat-runner`)

**Problème**  
Les tests d'acceptation arrivent tard et ne couvrent pas fidèlement les règles métier validées.

**Acteurs**  
- Déclencheur : QA / PO
- Approbateur : Métier + QA/RSSI (HITL 4)
- Exécution : Runner déterministe

**Déclencheur**  
Code publié sur branche `agent/*` et scénarios Gherkin validés.

**Flux**
1. Agent dérive/structure les cas UAT depuis Gherkin (`func_sha256`).
2. Sandbox exécute Playwright/pytest selon périmètre.
3. Résultats collectés (pass/fail, logs, captures).
4. Rapport UAT généré et hashé (`uat_report_sha256`).
5. HITL 4 décide Go/No-Go.

**Contrôles**
- Exécution en environnement de test isolé.
- Pas d'accès prod.
- Rapport immuable lié au run.

**Artefacts**
- Scénarios UAT.
- Rapport d'exécution.
- `uat_report_sha256`.

**KPI**
- Couverture des critères d'acceptation.
- Temps de préparation UAT.
- Défauts détectés avant merge/release.

---

### UC-07 — SQL analytique read-only (`agent-bi-sql-ro`)

**Problème**  
Les analystes BI/actuariat dépendent des équipes data pour des requêtes SQL exploratoires, mais l'accès libre aux données est risqué.

**Acteurs**  
- Déclencheur : Analyste BI / Actuaire
- Contrôle : PEP/PDP, PIIGuard, DB policy
- Validateur : Data Steward (si KPI sensible)

**Déclencheur**  
Question : "Donner le nombre de sinistres auto ouverts par mois sur 12 mois, hors test."

**Flux**
1. Authentification + vérification rôle `team:bi`.
2. RAG récupère dictionnaire KPI/modèle sémantique autorisé.
3. Agent génère SQL `SELECT` uniquement.
4. Policy gate vérifie requête (pas de DDL/DML, tables autorisées).
5. Exécution sur compte DB read-only (timeout, row limit).
6. PIIGuard masque les champs sensibles si nécessaire.
7. Réponse + SQL + sources retournées.

**Contrôles**
- DB role read-only.
- Allowlist schémas/tables.
- Interdiction `INSERT/UPDATE/DELETE/DROP/ALTER`.
- Limite lignes/temps/coût.
- Egress cloud bloqué si PIIGuard fail.

**Artefacts**
- Requête SQL générée.
- Résultat tabulaire borné.
- Log d'accès/audit.

**KPI**
- Délai question métier → réponse.
- 0 requête destructive.
- 0 fuite PII hors policy.

---

### UC-08 — Remédiation CVE/SAST (`agent-remediation`)

**Problème**  
Les backlogs de vulnérabilités s'accumulent (dépendances, SAST), avec correction lente et risque de régression.

**Acteurs**  
- Déclencheur : SecOps / Tech Lead
- Approbateur : SecOps + Tech Lead
- Contrôle : PEP/PDP, CI, CAS

**Déclencheur**  
Alerte CVE/dependabot/SAST sur un repo autorisé.

**Flux**
1. Ingestion alerte + contexte repo.
2. Agent 1 propose patch minimal (upgrade/défense en profondeur).
3. Sandbox exécute tests + SAST + scan dépendances.
4. Agent 2 vérifie absence de downgrade sécurité.
5. HITL SoD approuve.
6. Publication branche `agent/*` + preuve WORM.

**Contrôles**
- Interdiction de désactiver checks sécurité.
- Patch limité au périmètre.
- Validation humaine obligatoire.

**Artefacts**
- Patch correctif.
- Rapport avant/après scan.
- Décision d'approbation.

**KPI**
- MTTR vulnérabilité.
- % CVE critiques traitées dans SLA.

---

### UC-09 — Dossier d'audit SOX/RSSI (`agent-audit-pack`)

**Problème**  
Les preuves d'audit sont dispersées (Git, logs, tickets, SIEM), rendant les audits longs et coûteux.

**Acteurs**  
- Déclencheur : RSSI / Compliance / Auditeur
- Contrôle : accès read-only audit

**Déclencheur**  
Demande d'audit sur un run, une période ou un incident.

**Flux**
1. Requête d'export audit (`run_id`, période, équipe).
2. PEP/PDP valide rôle audit.
3. Agent assemble les preuves : AgentSpec, décisions PDP, approbations HITL, digests, événements WORM, traces OTel.
4. Vérification d'intégrité (`prev_hash/entry_hash`, `worm_seq`).
5. Génération d'un pack d'audit.

**Contrôles**
- Read-only.
- Accès scoped par tenant/rôle.
- Aucune altération WORM.

**Artefacts**
- Rapport d'audit (PDF/MD/JSON).
- Export WORM.
- Table de corrélation `run_id`/digests/PR.

**KPI**
- Temps de constitution dossier audit.
- % runs critiques reconstituables.

---

### UC-10 — Documentation KPI / sémantique BI (`agent-semantic-docs`)

**Problème**  
Les définitions KPI varient selon les équipes (sinistre, prime acquise, délai de règlement), créant des incohérences de pilotage.

**Acteurs**  
- Déclencheur : Data Steward / BI Lead
- Approbateur : Data Steward

**Déclencheur**  
Nouveau KPI ou modification de schéma/définition.

**Flux**
1. Lecture des métadonnées (schémas, dictionnaire, dashboards).
2. Agent propose fiche KPI (définition, formule, source, owner, limites).
3. Agent 2 détecte incohérences/duplications.
4. HITL Data Steward valide.
5. Publication doc versionnée (et éventuellement PR `agent/*`).

**Contrôles**
- Namespace BI.
- Pas d'accès PII brute non nécessaire.
- Validation humaine.

**Artefacts**
- Fiche KPI versionnée.
- Changelog sémantique.

**KPI**
- % KPI documentés.
- Réduction des conflits de définition.

---

### UC-11 — Extraction legacy (`agent-legacy-extractor`)

**Problème**  
Les applications legacy (PHP/Python/monolithes) contiennent des règles métier implicites difficiles à migrer.

**Acteurs**  
- Déclencheur : Architecte / Migration Lead
- Approbateur : PO + Architecte

**Déclencheur**  
Périmètre de migration sélectionné (ex. module sinistres).

**Flux**
1. Analyse code, schémas, tests, docs existants.
2. Agent 1 extrait règles métier, flux, dépendances, contrats.
3. Agent 2 vérifie couverture et zones d'incertitude.
4. Génération de tests de caractérisation.
5. HITL valide la spec d'extraction (`legacy_spec_sha256`).

**Contrôles**
- Read-mostly sur code source.
- Aucun changement runtime production.
- Traçabilité vers fichiers sources.

**Artefacts**
- Carte des règles/flux.
- Tests de caractérisation.
- Backlog de migration.

**KPI**
- % règles critiques cartographiées.
- Réduction surprise en migration.

---

### UC-12 — Migration Strangler Fig (`agent-migration-port`)

**Problème**  
Réécrire un legacy en big bang est risqué; il faut migrer par tranches avec parité fonctionnelle.

**Acteurs**  
- Déclencheur : Migration Lead
- Approbateur : Architecte + Tech Lead (+ Métier pour cutover)
- Contrôle : CI, contract tests, CAS, SoD

**Déclencheur**  
Spec d'extraction validée + tranche cible définie.

**Flux**
1. Sélection d'une tranche (endpoint/fonction).
2. Agent 1 génère implémentation cible (ex. Rust/React) + tests.
3. Agent 2 vérifie parité contrat et risques.
4. Sandbox exécute tests de caractérisation/contrat.
5. HITL approuve.
6. Publication sur `agent/*`.
7. Déploiement canary/strangler géré hors autorité LLM.

**Contrôles**
- Parité API/contrat obligatoire.
- Pas de cutover automatique.
- Rollback plan requis.
- WORM + digests.

**Artefacts**
- Code cible + tests.
- Rapport de parité.
- Plan de bascule.

**KPI**
- % tranches migrées sans régression.
- Diminution périmètre legacy.

---

## 4. Use cases explicitement exclus

| Use case exclu | Raison | Alternative |
|---|---|---|
| Décision automatique d'indemnisation | Impact réglementaire/métier élevé | Moteur règles déterministe + HITL |
| Tarification auto en production | Risque financier/compliance | Modèles actuariels validés |
| Push direct sur `main` | Rupture SoD/gouvernance | Branche `agent/*` + PR |
| Requête SQL en écriture par agent BI | Risque intégrité données | Compte read-only + DBA process |
| Envoi PII brute au cloud sans contrôle | Risque RGPD/confidentialité | PIIGuard + policy + local-first |

---

## 5. Priorisation recommandée

| Priorité | Use cases | Pourquoi |
|---|---|---|
| **P0 (V0)** | UC-01, UC-02, UC-03 | Valeur rapide + preuve gouvernance |
| **P1 (V1)** | UC-04, UC-05, UC-06, UC-07 | Chaîne E2E et extension BI |
| **P2 (V2)** | UC-08, UC-09, UC-10, UC-11, UC-12 | Industrialisation et legacy |
