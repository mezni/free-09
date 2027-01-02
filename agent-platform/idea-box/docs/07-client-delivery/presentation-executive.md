# Agent Harness — Présentation Exécutive & Différenciation Marché

| Élément | Détail |
| :--- | :--- |
| **Positionnement** | Control Plane Zero Trust pour agents IA en environnement réglementé (assurance, app, BI, architecture) |
| **Principe central** | Séparation stricte entre Control Plane (autorité déterministe) et Data Plane (exécution IA non-autorité) |
| **Cible** | DSI, RSSI, Direction Architecture, Responsables app & BI |

---

## 1. La Problématique

Dans une compagnie d'assurance, l'adoption d'agents IA se heurte rarement à la capacité du modèle à rédiger du code ou du SQL — elle échoue sur la gouvernance d'exécution :

* **Absence de frontière d'autorité** : un agent qui lit, propose et publie dans le même contexte crée du shadow IT et expose des périmètres sensibles (données clients/santé, calculs actuariels).
* **Vulnérabilité TOCTOU en revue** : un correctif ou une spécification validée humainement peut changer avant publication si l'approbation n'est pas liée cryptographiquement au digest SHA-256.
* **Contournement de la séparation des tâches (SoD)** : auto-approbation, confusion des rôles Entra ID ou push direct sur main.
* **Preuves d'audit fragmentées** : logs dispersés sans chaînage WORM ni corrélation OpenTelemetry / SIEM pour répondre aux exigences SOX ou RSSI.
* **Dérapage FinOps & souveraineté** : escalade cloud incontrôlée ou fuite de données avant masquage.

---

## 2. Comment Agent Harness Résout le Problème

### Verrouillage côté serveur (PEP / PDP / PAP)
* Dérivation de `tenant_id`, `team` et `role` depuis l'identité (OIDC / Entra ID), refus par défaut (DENY), contrôle strict de la SoD (`approver_id != requester_id`).

### Intégrité CAS (SHA-256) de bout en bout
* Chaque livrable (`func_sha256`, `arch_sha256`, `code_sha256`, `uat_report_sha256`) est figé avant approbation ; toute altération déclenche un blocage (409 STALE_DIGEST).

### Orchestration bornée & chaînée
* Patrons pipeline (lecture seule app/BI), producer_reviewer (mutation avec modèle/revue distincte) et WorkflowSpec multi-portes (func → arch → dev → UAT), avec publication limitée aux branches `agent/*`.
* Zero push direct sur `main`.

### Preuve immuable & télémétrie
* Journal WORM hash-chaîné (`prev_hash` / `entry_hash`), réconciliation `worm_seq` ↔ SIEM et corrélation OpenTelemetry.

### FinOps & adaptabilité à l'existant
* Routage hybride (Ollama local → repli Azure OpenAI sous garde PDP), ou mode Split-Plane si le client n'a que GitHub Copilot (génération IDE, gouvernance/CI/SoD/SHA-256/WORM côté Control Plane).

---

## 3. Les Avantages Concrets

| Public | Avantage clé | Effet mesurable |
|---|---|---|
| **RSSI & Conformité** | Autorité hors-LLM, anti-TOCTOU, WORM + SIEM | Preuve d'audit reconstructible, 0 contournement SoD |
| **DSI & FinOps** | Quotas par tenant/équipe, coupure/repli déterministes | Prévisibilité budgétaire, souveraineté des données |
| **Architectes** | Chaînage ADR / OpenAPI / SQL + revue AgentSpec | Moins de dérive entre règles métier, code et BI |
| **Équipes app & BI** | Isolation par `run_id` (`agent/<slice>-<run_id>`), read-only SQL | Concurrence sans écrasement, adoption sans friction |

---

## 4. Différenciation Face aux Produits du Marché

| Dimension | Assistants IDE / Agents natifs (ex. Copilot, agents repo) | Frameworks d'orchestration (ex. LangGraph, SDKs) | Plateformes No-Code / Copilot Studio | Agent Harness |
|---|---|---|---|---|
| **Autorité de sécurité** | Liée à l'hôte / siège | À coder par chaque équipe | Dépendante de l'éditeur | Control Plane dédié (PEP/PDP hors-LLM) |
| **Anti-TOCTOU CAS (SHA-256)** | Rarement natif sur le cycle HITL | Absent par défaut | Limité | Natifs sur artefacts & transitions |
| **SoD serveur + multi-tenant** | Centré utilisateur/repo | Manuel | Centré tenant SaaS | Strict (approver != requester, Entra ID) |
| **Audit WORM + réconciliation SIEM** | Logs produit / export | À construire | Variable | Hash-chaîné + contrôle de séquence |
| **FinOps & routage souverain** | Forfait / catalogue éditeur | À intégrer | Quotas plateforme | Hard-stop par tenant + Ollama / Azure |
| **Compatibilité existant** | Moteur de proposition | Moteur de graphe | Écosystème fermé | Compatible Split-Plane (dont Copilot-only) |

**Ce qui fait la différence en comité :**
* Pas un énième wrapper LLM : le framework d'orchestration reste interchangeable (LangGraph aujourd'hui, adaptateur Microsoft Agent Framework demain) sans déplacer la gouvernance.
* Défense en profondeur sur les mutations : même avec un modèle ou un outil externe (comme GitHub Copilot en Split-Plane), la porte finale reste cryptographique et humaine.
* Coût de contrôle maîtrisé : seuls les livrables et transitions critiques déclenchent des portes HITL et des écritures d'audit complètes.

---

## 5. Trajectoire de Déploiement (Go / No-Go)

| Phase | Objectif | Livrables clés |
|---|---|---|
| **V0 (POC — 4 sem.)** | Prouver la gouvernance de bout en bout | `agent-doc-qa` + `agent-dev-patch`, SoD, SHA-256, WORM local, test de refus (403/409) |
| **V1 (Pilote — 6–8 sem.)** | Durcir pour la production assurance | Entra ID, mTLS/SPIFFE, Object Lock WORM, réconciliation SIEM, périmètre app + BI |
| **V2 (Échelle)** | Généraliser le catalogue (10–14 AgentSpec) | Chaîne `func` → `arch` → dev → UAT, migrations Strangler Fig Python/PHP → Rust/React |

---

## 6. Le Marché 2026 : Structure & Positionnement

### 1. Comparatif du marché actuel (2026)

| Catégorie & Exemples | Ce qu'ils font très bien | Limites face à votre besoin précis |
|---|---|---|
| **Assistants & Agents IDE / Git**<br>GitHub Copilot Enterprise (custom agents, MCP, hooks, Copilot Spaces, code review) | Intégration native dans VS Code et GitHub, instructions par dépôt/organisation, pare-feu et registre MCP, revue de code automatisée. | Centré sur un écosystème unique (GitHub). Ne gère pas nativement la séparation métier app vs BI hors dépôts Git, ni un portail transversal d'approbation SoD avec digest anti-TOCTOU et refacturation FinOps multi-équipes. |
| **Frameworks d'orchestration**<br>LangGraph, Microsoft Agent Framework, CrewAI, Google ADK, AWS Strands | Exécution déterministe (graphes d'état, checkpoints, pause HITL native chez LangGraph), orchestration structurée par rôles (Microsoft Agent Framework, CrewAI), mémoire persistante. | Ce sont des librairies de code, pas des produits de gouvernance. Ils n'apportent ni portail admin/métier, ni contrôle PEP/PDP hors du modèle, ni isolation multi-tenant serveur, ni journal d'audit WORM. |
| **Plans de contrôle IA & Data**<br>Collibra, IBM, Snowflake, Obot (MCP Gateway) | Registre d'agents, identité agent dédiée, gouvernance de la donnée et du contexte métier, enforcement inline via passerelles AI/MCP et preuves d'audit. | Très orientés gouvernance data / infrastructure / sécurité globale : lourds à déployer, éloignés du workflow quotidien du développeur dans VS Code et du cycle de vie Proposition → Revue → Branche dédiée. |
| **Agent Harness** | Couche de gouvernance légère au-dessus de VS Code, Copilot, GitHub & Azure | Relie les règles d'équipe (app & BI), l'orchestration déclarative (AgentSpec YAML), la double validation (Agent 2 + humain 2e identité sur hash exact) et la traçabilité FinOps/audit. | Doit éviter de réinventer ce que GitHub/Azure font déjà (ex. protection de branches, SSO Entra ID) et se concentrer sur l'assemblage contractuel. |

### 2. Ce que révèle l'analyse pour votre positionnement

La tendance lourde de 2026 est la séparation Control Plane / Data Plane : les acteurs enterprise (IBM, Snowflake, Collibra, Obot) confirment qu'une politique écrite dans un document ou un prompt ne suffit pas — elle doit être exécutée inline au runtime avant chaque appel d'outil, avec une identité vérifiable et une trace exploitable.

L'angle mort du marché : les outils dev (GitHub Copilot) excellent dans la proposition mais restent faibles sur la gouvernance transversale app + BI et les preuves d'approbation strictes ; les plateformes de gouvernance (Collibra, IBM) excellent dans la politique mais manquent d'ergonomie dans VS Code.

Votre différenciation nette : vous comblez exactement cet espace vide — un Control Plane orienté flux de changement qui réutilise GitHub Copilot et Microsoft Entra ID / Azure, tout en garantissant trois choses que les autres ne lient pas nativement :
- Injection filtrée des règles métier/techniques par équipe (app vs BI).
- Chaîne stricte Agent 1 (propose) → Agent 2 (revue) → Humain 2e identité (approuve le hash exact).
- Portail unifié (demande, avis, refus visibles, délais et coût par équipe).

### 3. Recommandation stratégique (Build vs Reuse)

<div class="subtitle">Nous capitalisons sur vos investissements GitHub, Microsoft Entra ID et Azure pour concentrer notre développement sur la gouvernance d'exécution.</div>

| Domaine | **REUSE — Délégué à l'existant** | **BUILD — Implémenté par Agent Harness** |
| :--- | :--- | :--- |
| **Identité & Accès** | `Microsoft Entra ID` (SSO, OIDC, groupes d'équipes `app` / `BI`, MFA) | Dérivation serveur du `tenant_id`, autorisation **PEP/PDP** (`RBAC`/`ABAC`) avant chaque outil |
| **Interface & Proposition** | `VS Code` + `GitHub Copilot` (édition, génération de code, UX développeur) | Extension / déclencheur léger + injection filtrée des règles métier (`ContextLedger`) |
| **Orchestration & Agents** | Primitives `LangGraph` (et adaptateur futur) + connecteurs `MCP` standards | Compilateur déclaratif **`AgentSpec`** (YAML) + workflow strict *Agent 1 → Agent 2* |
| **Approbation & Intégrité** | *Pull Requests* et règles de protection de branches (`GitHub`) | Porte **HITL** à double identité (**SoD**) + verrou **anti-TOCTOU (CAS / SHA-256)** |
| **Hébergement & Stockage** | `Azure` (VM/Conteneurs, `PostgreSQL`, stockage objet S3/Blob, réseau privé) | API Control Plane (`FastAPI`), isolation stricte des caches et passerelle de publication dédiée |
| **Observabilité & FinOps** | Collecte standard `OpenTelemetry` / journaux d'infrastructure Azure | Portail Web (`app` & `BI`), journal **WORM** chaîné, refus visibles (`DENY`) et **budgets temps réel** |

### 4. Script oral calibré (2 min / ~260 mots)

> **[0:00 – 0:20 | Cadrage — "Complément, pas remplacement"]**
> « Avant d'entrer dans le détail technique, une clarification essentielle : nous ne venons pas remplacer GitHub Copilot, ni vos outils Microsoft ou Azure. Vous avez déjà fait ces investissements, et ils font très bien leur métier. Ce que montre cette matrice, c'est le vide de gouvernance qui reste entre le moment où un agent propose un changement et le moment où il est publié. »
>
> **[0:20 – 1:15 | Parcours des 3 alternatives]**
> « Si l'on regarde les trois familles du marché :
> - À gauche, GitHub Copilot Enterprise est imbattable dans VS Code pour proposer du code. Mais il reste centré sur un dépôt Git : il ne porte pas vos règles transversales app et BI, ni une chaîne d'approbation stricte avec séparation des tâches et refacturation par équipe.
> - Au milieu, les frameworks comme LangGraph ou Microsoft Agent Framework sont d'excellentes librairies d'orchestration. Mais ce ne sont que des briques de code : ils n'ont aucune autorité de sécurité hors du modèle, pas de portail d'approbation, ni de journal d'audit WORM.
> - À droite, les Control Planes enterprise apportent des politiques solides et de la traçabilité… mais au prix de projets longs, coûteux, et très éloignés du quotidien d'un développeur dans VS Code. »
>
> **[1:15 – 1:50 | Notre positionnement — DSI + RSSI]**
> « Agent Harness se place exactement dans cet espace vide, avec une règle simple : Copilot propose, la plateforme contrôle, un humain décide.
> Pour vous, Monsieur/Madame le DSI : vos équipes gardent VS Code et GitHub, mais avec des parcours déclaratifs (AgentSpec) réutilisables entre l'applicatif et la BI, et une visibilité claire sur les délais et les coûts.
> Pour vous, Monsieur/Madame le RSSI : aucun agent n'a le droit de contourner nos portes PEP/PDP, et toute publication exige l'approbation d'une seconde identité sur le hash exact du contenu — ce qui élimine le risque de modification entre la revue et le push. »
>
> **[1:50 – 2:00 | Transition]**
> « Si ce positionnement résonne avec vos enjeux, je vous propose de voir concrètement ce qu'on délègue à GitHub et Azure, et ce que notre plateforme contrôle en propre. »

### 5. Architecture Build vs Reuse : zéro réinvention, contrôle ciblé

<div class="subtitle">Nous ne remplaçons ni GitHub Copilot ni Azure — nous ajoutons le contrôle déterministe entre la proposition IA et la publication.</div>

| Capacité clé | GitHub Copilot Enterprise | Frameworks (LangGraph / Microsoft) | Control Planes Enterprise (IBM / Collibra / Snowflake) | **Agent Harness (Notre produit)** |
| :--- | :---: | :---: | :---: | :---: |
| **Intégration native `VS Code` / `GitHub`** | ✅ Natif | ⚠️ À coder | ❌ Éloigné du dev | ✅ **Au-dessus de l'existant** |
| **Contexte métier filtré (`app` vs `BI`)** | ⚠️ Centré dépôt Git | ⚠️ À développer | ✅ Orienté data/politiques | ✅ **Scopé par équipe & ACL** |
| **Double agent (Proposition → Revue)** | ⚠️ Revue code simple | ✅ Primitives dispo | ❌ Hors périmètre | ✅ **Déclaratif (`AgentSpec`)** |
| **Approbation humaine SoD + hash exact** | ❌ Non natif | ⚠️ Checkpoint manuel | ⚠️ Validation générique | ✅ **Anti-TOCTOU (CAS) natif** |
| **Portes `PEP/PDP` hors du modèle** | ⚠️ Contrôles GitHub | ❌ Non-autorité | ✅ Oui (lourd à déployer) | ✅ **Déterministe & léger** |
| **Traçabilité WORM, refus & coûts FinOps** | ⚠️ Partiel (usage) | ❌ À intégrer | ✅ Oui (coût élevé) | ✅ **Portail unifié `app` & `BI`** |

<div class="callout">
  <strong>Notre différenciation :</strong> <em>Copilot propose, la plateforme contrôle, un humain décide.</em><br/>
  Seul <strong>Agent Harness</strong> relie le workflow quotidien <code>VS Code</code> à une chaîne de preuve complète (règles injectées → avis indépendant → approbation 2<sup>e</sup> identité → branche dédiée → coûts).
</div>

<div class="legend">✅ Couvert nativement &nbsp;|&nbsp; ⚠️ Partiel ou nécessite un développement sur mesure &nbsp;|&nbsp; ❌ Hors périmètre</div>

### 6. Comment fonctionne le couple PEP / PDP en pratique

On y ajoute souvent le PAP pour gérer l'écriture des règles.

**Sigle** | **Nom complet** | **Rôle simple** | **Analogie (aéroport / bâtiment)**
PEP | Policy Enforcement Point (Point d'application) | Intercepte la requête, demande l'avis au PDP, puis applique le résultat (ALLOW ou DENY). Il ne réfléchit pas aux règles lui-même. | Le vigile / portique à l'entrée : il scanne le badge, interroge le système, ouvre ou bloque la porte.
PDP | Policy Decision Point (Point de décision) | Évalue les règles face au contexte (qui, quoi, quelle ressource, quel budget) et répond ALLOW ou DENY. | Le moteur de règles qui vérifie si le badge est valide, actif, et autorisé à cette heure-là.
PAP | Policy Administration Point (Point d'administration) | Stocke et versionne les règles (vos fichiers YAML policies/*.yaml, AgentSpec). | La console d'administration où l'équipe sécurité définit qui peut entrer où.

**Comment cela fonctionne dans Agent Harness**

Prenons l'exemple d'un développeur qui veut approuver un patch ou d'un agent qui veut publier sur une branche GitHub :

1. La requête arrive au PEP (un middleware ou une dépendance dans votre API FastAPI).
2. Le PEP ne fait pas confiance à l'appelant : il extrait l'identité et le tenant_id depuis le jeton OIDC (Entra ID), puis prépare le contexte exact :
   - Qui : alice@entreprise.com (équipe app, rôle architect)
   - Action : approval:decide
   - Ressource : run_42 (créé par bob@entreprise.com, hash sha256:abc...)
3. Le PEP interroge le PDP (un module Python pur, ou plus tard un moteur comme OPA/Cedar) avec ce contexte.
4. Le PDP lit les politiques (PAP) et vérifie les conditions :
   - Même tenant ? Oui.
   - approver_id != requester_id (SoD) ? Oui (alice != bob).
   - sha256 fourni == sha256 actuel (anti-TOCTOU) ? Oui.
   → Le PDP renvoie ALLOW.
5. Le PEP applique la décision :
   - Si ALLOW : il laisse passer la requête vers le service métier et journalise la décision.
   - Si DENY : il retourne immédiatement un 403 Forbidden (sans jamais appeler l'agent ni GitHub) et écrit le refus dans le journal WORM.

**Pourquoi cette séparation change tout**

- Si vous changez une règle métier, vous modifiez uniquement le PAP (YAML) lu par le PDP — vous n'avez pas à réécrire vos routes FastAPI ni vos graphes LangGraph.
- Zéro contournement : même si l'agent IA hallucine ou subit une injection de prompt, il ne peut jamais exécuter une action sans passer par le PEP, qui est un code déterministe situé en dehors du modèle.

---

## 7. Vue d'ensemble (Diagramme de composants)

```mermaid
flowchart TB
    subgraph Clients["1. Interfaces & Déclencheurs"]
        VSC["VS Code (Équipes app & BI)<br/>Extension / Tâche locale"]
        PORTAL_U["Portail Utilisateur (React/Vite)<br/>Demandes, Approbations HITL"]
        PORTAL_A["Portail Admin (React/Vite)<br/>Règles, AgentSpec, FinOps, Audit"]
    end

    subgraph Identity["Identité Externe"]
        ENTRA["Microsoft Entra ID<br/>(OIDC / Groupes RBAC & ABAC)"]
    end

    subgraph ControlPlane["2. Control Plane (FastAPI / Python — Autorité)"]
        PEP["Porte PEP<br/>Dérivation tenant_id + Filtrage"]
        PDP["Moteur PDP / PAP<br/>Politiques RBAC/ABAC + Budgets FinOps"]
        COMP["Compilateur AgentSpec<br/>(YAML -> Graphe validé)"]
        HITL_GW["Service HITL & Anti-TOCTOU<br/>(SoD + CAS / SHA-256)"]
        PUB["Passerelle de Publication<br/>(Branches dédiées agent/*)"]
    end

    subgraph DataPlane["3. Data Plane (Non-Autorité)"]
        ORCH["Orchestrateur (LangGraph)<br/>Agent 1 (Propose) -> Agent 2 (Revue)"]
        CTX["ContextLedger & RAG<br/>Mémoire scopée + PIIGuard"]
        RTR["Router Hybride & Compression<br/>Ollama (Local) / Cloud Fallback"]
        MCP["Passerelle MCP / Outils<br/>(Egress filtré, anti-SSRF)"]
    end

    subgraph Storage["4. Persistance, Preuves & Observabilité"]
        PG[("PostgreSQL<br/>États, Approbations, Quotas")]
        REDIS[("Redis<br/>Cache scopé tenant/ACL")]
        WORM[("Stockage S3/Blob WORM<br/>Audit hash-chaîné append-only")]
        OTEL["OpenTelemetry<br/>Traces, Latences, Coûts FinOps"]
    end

    subgraph External["Écosystème Existant (Reuse)"]
        GH["GitHub / Azure DevOps<br/>(Branches protégées, PR)"]
        LLM["LLMs (Ollama / Azure OpenAI)"]
    end

    VSC & PORTAL_U & PORTAL_A -->|JWT OIDC| PEP
    ENTRA -.->|Validation| PEP
    PEP <--> PDP
    PEP --> COMP
    PEP --> HITL_GW
    COMP --> ORCH
    ORCH <--> CTX
    ORCH <--> RTR
    RTR --> LLM
    ORCH -->|Intention outil| PEP
    PEP -->|Autorisé| MCP
    HITL_GW -->|Approuvé SHA-256| PUB
    PUB --> GH

    PEP & HITL_GW --> PG
    CTX --> REDIS
    PEP & HITL_GW & PUB --> WORM
    ControlPlane & DataPlane --> OTEL
```

---

## 8. Checklist de passage POC → Prod : ce qu'il faut boucler (non négociable)

Pour passer d'un POC/V0 fonctionnel (ou d'un Slice 1–3) à un produit production-ready sur Agent Harness, il reste surtout de l'ingénierie de résilience, d'identité, d'exploitation et de preuve — pas « plus de prompts ».

Voici la checklist concrète de ce qu'il faut boucler, classée par criticité.

### 1. Identité, Isolation & Sécurité (portes bloquantes RSSI)
Fédération OIDC réelle (Microsoft Entra ID) : validation stricte des signatures/audiences/expirations, mapping des groupes app / BI / architect / rssi, révocation rapide.
Identités de charge (mTLS / SPIFFE) : authentification mutuelle entre Control Plane, runners sandbox, passerelle MCP et publisher Git (agent/*).
Durcissement CAS & SoD sous concurrence : transactions PostgreSQL sérialisables/verrous optimistes liant tenant_id, run_id, base_commit_sha et artifact_sha256, plus politique explicite de suppléance d'approbateur (sans jamais désactiver la SoD).
Sandboxing d'exécution réel : exécution isolée des outils/tests (pytest, cargo test, clippy, Playwright) avec quotas CPU/RAM/temps, réseau coupé par défaut et garde anti-SSRF sur la passerelle MCP.
Gestion des secrets & PIIGuard en flux : coffre managé (rotation sans coupure), zéro secret dans les logs/spans, masquage PII vérifié avant tout repli cloud.

### 2. Preuves d'audit, Observabilité & SIEM
Stockage WORM véritablement immuable : verrouillage côté infrastructure (Object Lock / rétention légale), chaînage prev_hash / entry_hash (SHA-256) et vérification cryptographique d'intégrité.
Réconciliation continue WORM ↔ SIEM : job automatisé détectant tout trou de séquence worm_seq ou retard d'ingestion vers le SOC, avec alerte critique.
Export OpenTelemetry durci : mTLS vers le Collector, redaction des payloads/diffs, corrélation trace_id ↔ run_id ↔ worm_entry_hash.

### 3. Fiabilité, FinOps & Concurrence Multi-Équipes
Idempotence & reprise sur panne : clés d'idempotence sur les soumissions, approbations et publications ; gestion propre des états STALE_DIGEST, timeouts Ollama → fallback PDP-gated et dead-letter queues (RabbitMQ / broker).
Dégradation FinOps déterministe : comptage temps réel par tenant_id / équipe, coupure ou passage en mode lecture seule avant dépassement budgétaire, alertes de dérive.
Stratégie de montée en charge & DRP : sauvegardes testées PostgreSQL + Redis + stockage objet, objectifs RPO/RTO, tests de chaos (coupure SIEM, conflit de branche agent/*, rebase obligatoire).

### 4. Qualité logicielle, CI/CD & Supply Chain
Compilateur AgentSpec en CI : validation Pydantic v2, tests de régression sur le golden dataset + suite de tests adversariaux (cross-tenant, auto-approbation, TOCTOU, push main).
Intégrité des artefacts & dépendances : signatures/provenance des images et binaires, scan CVE/SAST bloquant, politique de mise à jour des modèles (Ollama / Azure OpenAI) avec pinning de version.
Couverture de tests bout en bout : pytest (Control Plane/PEP/PDP), Vitest (portails React), Playwright (parcours critiques d'approbation et de revue).

### 5. Produit, Ergonomie & Conformité Contractuelle
Portails React complets : file de revue lisible (diff + digest SHA-256 + motif DENY actionnable), export de dossier d'audit en un clic, gestion des rôles/quotas.
Documentation d'exploitation (runbooks) : procédures d'incident (suspicion anti-TOCTOU, perte WORM, saturation FinOps, révocation Entra ID).
Cadrage juridique/DSI : DPA, résidence des données (on-prem vs Azure), durées de rétention, matrice de responsabilité (SOX / RSSI).

### Ordre de clôture recommandé (Go-Live V1)
Semaines 1–2 (Sécurité & Intégrité) : Entra ID, CAS/SoD transactionnel, WORM managé, sandbox réseau.
Semaines 3–4 (Exploitation & Preuves) : réconciliation WORM ↔ SIEM, idempotence/DLQ, FinOps bloquant, runbooks.
Semaines 5–6 (Validation V1) : tests adversariaux 100 % verts, DRP testé, pilote contrôlé app + BI sur un périmètre borné.

---

## 9. Répartition du catalogue AgentSpec par pôle & niveau de risque

| Pôle IT Assurance | AgentSpec types (exemples) | Patron dominant | Niveau HITL / SoD |
|---|---|---|---|
| **Ingénierie & Core (app)** | 1. `agent-doc-qa` (docs, conventions, API) <br>2. `agent-dev-patch` (bugfix, tests, PR agent/*) <br>3. `agent-remediation` (SAST/CVE, dépendances) | pipeline, producer_reviewer | Lecture seule ou SoD + SHA-256 sur branche dédiée |
| **Architecture & Gouvernance** | 4. `agent-tech-arch` (ADR, contrats, impacts SI) <br>5. `agent-spec-auditor` (conformité YAML AgentSpec / PAP) | producer_reviewer, fan_out_fan_in | SoD Architecte + RSSI si flux sensible |
| **Data, BI & Actuariat (BI)** | 6. `agent-bi-sql-ro` (requêtes analytiques lecture seule) <br>7. `agent-semantic-docs` (KPI, dictionnaire de données) <br>8. `agent-dq-triage` (anomalies, dérive de schéma) | evaluator_optimizer, pipeline | Accès read-only, masquage PII strict, validation métier |
| **Sécurité, Conformité & Ops** | 9. `agent-threat-model` (ébauche STRIDE / contrôles) <br>10. `agent-audit-pack` (synthèse de preuves depuis WORM) <br>11. `agent-uat-runner` (dérivation scénarios Gherkin) | pipeline, producer_reviewer | Lecture/préparation ; décision finale humaine |
| **Modernisation Legacy** | 12. `agent-legacy-extractor` (cartographie règles COBOL/PHP/Java) <br>13. `agent-migration-port` (tranches vers stack cible) | producer_reviewer + hitl_checkpoint | Portes multiples (func → arch → code → UAT) |

---

## 10. Dimensionnement cible du catalogue (AgentSpec finaux)

| Pôle IT Assurance | AgentSpec types (exemples) | Patron dominant | Niveau HITL / SoD |
|---|---|---|---|
| **Ingénierie & Core (app)** | 1. `agent-doc-qa` (docs, conventions, API) <br>2. `agent-dev-patch` (bugfix, tests, PR agent/*) <br>3. `agent-remediation` (SAST/CVE, dépendances) | pipeline, producer_reviewer | Lecture seule ou SoD + SHA-256 sur branche dédiée |
| **Architecture & Gouvernance** | 4. `agent-tech-arch` (ADR, contrats, impacts SI) <br>5. `agent-spec-auditor` (conformité YAML AgentSpec / PAP) | producer_reviewer, fan_out_fan_in | SoD Architecte + RSSI si flux sensible |
| **Data, BI & Actuariat (BI)** | 6. `agent-bi-sql-ro` (requêtes analytiques lecture seule) <br>7. `agent-semantic-docs` (KPI, dictionnaire de données) <br>8. `agent-dq-triage` (anomalies, dérive de schéma) | evaluator_optimizer, pipeline | Accès read-only, masquage PII strict, validation métier |
| **Sécurité, Conformité & Ops** | 9. `agent-threat-model` (ébauche STRIDE / contrôles) <br>10. `agent-audit-pack` (synthèse de preuves depuis WORM) <br>11. `agent-uat-runner` (dérivation scénarios Gherkin) | pipeline, producer_reviewer | Lecture/préparation ; décision finale humaine |
| **Modernisation Legacy** | 12. `agent-legacy-extractor` (cartographie règles COBOL/PHP/Java) <br>13. `agent-migration-port` (tranches vers stack cible) | producer_reviewer + hitl_checkpoint | Portes multiples (func → arch → code → UAT) |

---

## 11. Par où commencer en POC (V0) : seulement 3 agents

Pour valider la plateforme rapidement en local avant de généraliser :

- **agent-doc-qa** (1 agent, pipeline lecture seule) — prouve le RAG scopé app/BI et le routage local Ollama.
- **agent-dev-patch** (2 agents, producer_reviewer + hitl_checkpoint) — prouve la vraie valeur différenciante : SoD, anti-TOCTOU SHA-256, branche dédiée agent/* et journal WORM.

### Ce qui ne doit pas être un agent LLM

Pour garder une gouvernance Zero Trust et un coût prévisible, laissez ces briques en code déterministe :

- Le Control Plane (PEP / PDP / PAP) : ne jamais demander à un LLM s'il a le droit d'agir.
- L'orchestrateur de transition d'états : vérification des digests func_sha256, arch_sha256, code_sha256.
- Les runners CI / Tests / Publication Git (agent/*) : pytest, cargo test, clippy, Playwright, push Git.

### Règle simple pour la suite

**1 AgentSpec = 1 livrable auditable figé par un digest SHA-256.**

Si vous avez plus de 4 à 5 AgentSpec sur un même flux, c'est généralement le signe que vous essayez de faire faire au LLM ce que le Control Plane ou la CI devraient exécuter de façon déterministe.

---

## 12. Roadmap d'expansion (3 AgentSpec → catalogue complet)

| Phase | Objectif | Nouveaux AgentSpec | Focus |
|---|---|---|---|
| **V0 (POC — 4 sem.)** | Prouver la gouvernance de bout en bout | 3 agents (doc-qa, dev-patch, remédiation) | Validation Slice 0–2, entitéEntra ID, CAS, WORM local |
| **V1 (Pilote — 6–8 sem.)** | Durcir pour la production assurance | 7 agents (ajout : tech-arch, bi-sql-ro, spec-auditor, threat-model) | MCP durci, WORM Object Lock, réconciliation SIEM, pilot app + BI |
| **V2 (Échelle)** | Généraliser le catalogue (10–14 AgentSpec) | 6 agents additionnels (dq-triage, legacy-extractor, migration-port, semantic-docs, uat-runner, audit-pack) | Multi-équipes, Strangler Fig, DRP, DR/CR sur tout le périmètre assurance |

---