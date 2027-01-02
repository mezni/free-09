# Agent Harness — Market Discovery & Positioning

| Métadonnée | Valeur |
|---|---|
| **Document** | `docs2/01-market-discovery-and-positioning.md` |
| **Statut** | Draft v1 |
| **Date** | 2027-01-01 |
| **Audience** | DSI, RSSI, Architecture, Product, Direction Transformation |

---

## 1. Objectif de cette discovery

Ce document analyse le marché des solutions permettant d'utiliser des agents IA dans le développement logiciel et les workflows data/IT en entreprise. L'objectif est de répondre à quatre questions :

1. Quels produits existent et quelles catégories structurent le marché ?
2. Quels problèmes ces produits résolvent-ils réellement ?
3. Où restent les angles morts pour une entreprise régulée (assurance, SOX, données sensibles) ?
4. Pourquoi **Agent Harness** est pertinent et différenciant.

---

## 2. Synthèse marché (2026)

Le marché n'est pas un seul marché : il est composé de **4 catégories** qui se recouvrent partiellement mais ne couvrent pas le même besoin.

| Catégorie | Produits représentatifs | Promesse principale | Acheteur typique |
|---|---|---|---|
| **A. Assistants & agents de code (IDE/Git)** | GitHub Copilot (Enterprise/Business, coding agent), Cursor, Claude Code, Sourcegraph Cody, JetBrains AI | Accélérer l'écriture, la compréhension et la revue de code dans l'IDE/PR | Engineering, DevEx |
| **B. Frameworks d'orchestration d'agents** | LangGraph, Microsoft Agent Framework (AutoGen/Semantic Kernel lineage), CrewAI, AWS Strands, Google ADK, OpenAI Agents SDK | Construire des workflows agents/outils avec état, graphes, handoffs, mémoire | Platform/AI engineering |
| **C. Plateformes d'agents/AI apps managées** | Microsoft Copilot Studio / Azure AI Foundry Agent Service, AWS Bedrock Agents, Google Vertex AI Agent Builder, Salesforce Agentforce | Déployer rapidement des agents connectés aux systèmes d'entreprise | IT, métiers, intégrateurs |
| **D. Gouvernance AI/data & contrôles runtime** | Collibra AI Governance, IBM watsonx.governance, Microsoft Purview (AI/data governance), Snowflake governance controls, MCP gateways/policy proxies (ex. Obot), API gateways | Gouverner modèles, données, accès, politiques, conformité, observabilité | RSSI, Risk, Data Gov, Plateforme |

**Constat clé :** les catégories A et B optimisent la **capacité à produire** ; la catégorie C optimise le **déploiement managé** ; la catégorie D optimise la **gouvernance des données/modèles/politiques**.  
L'angle mort commun : **le flux de changement gouverné de bout en bout** (demande → génération → revue indépendante → approbation SoD sur artefact exact → publication contrôlée → preuve d'audit exploitable), en particulier pour des workflows **app + BI** dans un SI régulé.

---

## 3. Ce que les produits du marché résolvent

### A. Assistants & agents de code (IDE/Git)

**Problèmes résolus :**
- Productivité développeur : complétion, génération, refactor, tests, explication de code.
- Onboarding codebase : questions/réponses sur le dépôt, recherche contextuelle.
- Revue initiale : suggestions de PR, détection de patterns risqués, génération de descriptions.
- Intégration workflow dev : VS Code/JetBrains, GitHub PR/issues, terminal, MCP tools.

**Valeur apportée :** time-to-first-draft très faible, adoption développeur forte, UX native.

**Limites structurelles (pour SI régulé) :**
- Gouvernance principalement centrée sur l'outil/tenant éditeur, pas sur une politique de publication transverse multi-systèmes.
- Pas de séparation native "Control Plane enterprise" vs "Data Plane agent" indépendante du fournisseur.
- L'approbation humaine n'est pas, par défaut, liée cryptographiquement au digest exact de l'artefact publié (risque TOCTOU organisationnel).
- Peu adapté aux workflows BI/actuariat/architecture qui ne sont pas des PR code classiques.
- Traçabilité d'audit souvent orientée logs produit, pas preuve WORM hash-chaînée corrélée SIEM par run.

### B. Frameworks d'orchestration d'agents

**Problèmes résolus :**
- Composition d'agents : graphes d'états, multi-agents, tool calling, retries, checkpoints.
- Human-in-the-loop technique : pauses, interrupts, reprise.
- Observabilité développeur : traces d'exécution, debugging de graphes.
- Portabilité de patterns : pipeline, supervisor, planner/executor, reviewer.

**Valeur apportée :** vitesse de construction d'agents, flexibilité, contrôle développeur.

**Limites structurelles :**
- Ce sont des **frameworks**, pas un produit de gouvernance enterprise prêt à l'audit.
- L'identité, la SoD, le WORM, FinOps, la politique de publication Git, l'anti-TOCTOU et le RBAC/ABAC sont à construire.
- Le LLM/outil peut facilement devenir l'autorité implicite si l'architecture n'est pas disciplinée.
- Pas de portail DSI/RSSI/métier clé en main pour demandes, refus, approbations et coûts.

### C. Plateformes d'agents/AI apps managées

**Problèmes résolus :**
- Déploiement rapide d'agents connectés aux systèmes (M365, CRM, ERP, data platforms).
- Gestion centralisée des connecteurs, prompts, canaux et environnements.
- Contrôles tenant/administration fournis par l'éditeur cloud.
- Réduction de la charge d'infrastructure.

**Valeur apportée :** time-to-market, intégration écosystème, support enterprise.

**Limites structurelles :**
- Dépendance écosystème/éditeur (lock-in fonctionnel).
- Gouvernance centrée sur la plateforme éditeur; difficile d'imposer un même contrôle pour VS Code + GitHub + BI + legacy.
- Les contrôles "publication de changement" (PR, branche dédiée, digest exact, SoD forte) ne sont pas le cœur du produit.
- Souveraineté/local-first (Ollama/on-prem) et mode hybride finement gouverné souvent limités ou complexes.

### D. Gouvernance AI/data & contrôles runtime

**Problèmes résolus :**
- Inventaire des modèles/agents/cas d'usage IA.
- Politiques d'accès data/AI, classification, lignage, conformité.
- Contrôles et logs d'usage des modèles/données.
- Gestion des risques et preuves pour audit/compliance.

**Valeur apportée :** visibilité et contrôle au niveau governance/compliance.

**Limites structurenelles :**
- Souvent loin du geste quotidien du développeur (IDE/PR/tests).
- Peut être lourd à déployer, coûteux, et orienté data catalog/governance plus que SDLC agentique.
- Ne fournit pas nativement un workflow "proposer → reviewer agent → HITL SoD sur hash → publish branche agent/*".
- Lien faible entre décision d'architecture, patch code, requête BI read-only et chaîne de preuves unifiée.

---

## 4. Problèmes terrain non résolus (opportunité Agent Harness)

| Problème terrain (assurance/SI régulé) | Pourquoi c'est critique | Couverture marché actuelle |
|---|---|---|
| Un agent peut produire et pousser un changement sans frontière d'autorité claire | Risque de shadow IT, erreur de prod, non-conformité | Partielle (politiques repo/outils) |
| L'approbation humaine ne porte pas sur le digest exact du livrable | Risque TOCTOU (le contenu change après validation) | Rare / sur-mesure |
| SoD non enforceée côté serveur pour les actions agentiques | Auto-approbation, conflit d'intérêts | Partielle (IAM général) |
| Pas de chaîne de preuves unifiée (demande, règles, décision, artefact, publication) | Audit SOX/RSSI lent et contestable | Fragmentée (logs, SIEM, Git, outils IA) |
| Règles app/BI/architecture non injectées de façon scopée | Fuites inter-équipes, réponses non conformes | Partielle (RAG/permissions) |
| Coûts IA non pilotés par run/équipe/tenant | Dérive FinOps, blocage adoption | Partielle (quotas cloud) |
| Besoin de coexister avec Copilot/Ollama/Azure | Réalité terrain hétérogène | Variable, souvent lock-in |

---

## 5. Avantages d'Agent Harness

### 5.1 Avantages business

- **Adoption IA contrôlée** : permet d'utiliser des agents là où ils étaient bloqués (code, BI, architecture, conformité).
- **Réduction du risque opérationnel** : pas de push direct `main`, pas d'action hors politique, pas d'auto-approbation.
- **Auditabilité prête pour RSSI/SOX** : preuves WORM hash-chaînées corrélées aux runs.
- **Maîtrise des coûts** : quotas FinOps par tenant/équipe, local-first (Ollama), escalade cloud gouvernée.
- **Réutilisation de l'existant** : fonctionne au-dessus de VS Code, GitHub, Entra ID, Azure, Copilot.

### 5.2 Avantages techniques

- **Control Plane déterministe** : les décisions de sécurité ne dépendent pas du LLM.
- **CAS SHA-256 anti-TOCTOU** : une approbation vaut pour un artefact exact.
- **SoD serveur** : identité et rôles dérivés côté serveur (claims vérifiés).
- **AgentSpec/WorkflowSpec déclaratifs** : comportements versionnés, testables, auditables.
- **Isolation multi-contexte** : `tenant_id`, `team` (`app`/`BI`), ACL RAG, branches `agent/*` par run.
- **Portabilité d'orchestration** : LangGraph en V0/V1, adaptateur possible vers Microsoft Agent Framework.

### 5.3 Avantages pour les équipes

| Persona | Bénéfice concret |
|---|---|
| Développeur `app` | Gagne du temps sur bugfix/tests/docs sans perdre le contrôle PR/CI. |
| Analyste `BI` | Requêtes SQL read-only assistées, avec garde-fous PII et droits. |
| Architecte | ADR/specs traçables, cohérence `func -> arch -> dev -> UAT`. |
| RSSI/Compliance | Refus explicites, preuves immuables, politiques versionnées. |
| DSI/FinOps | Visibilité coût par run/équipe, plafonds et mode local. |

---

## 6. Différenciation Agent Harness

### 6.1 Positionnement en une phrase

**Agent Harness n'est pas un agent de plus ni un framework de plus : c'est la couche de gouvernance d'exécution qui rend les agents utilisables en production régulée.**

### 6.2 Différenciateurs clés

| Différenciateur | Ce que fait Agent Harness | Pourquoi c'est difficile à copier avec l'existant seul |
|---|---|---|
| **Control Plane hors LLM** | PEP/PDP déterministe avant chaque action sensible | Les frameworks orientent l'exécution, pas l'autorité de sécurité |
| **Anti-TOCTOU natif** | Approbation liée à `run_id + artifact_sha256 + base_commit_sha` | Nécessite CAS, état transactionnel et policy enforcement intégrés |
| **SoD cryptographiquement contextualisée** | `approver != requester` (et != producer selon policy) vérifié serveur | Les IAM classiques ne connaissent pas le contexte d'artefact agent |
| **Publication bornée** | Uniquement `agent/<slice>-<run_id>-<short_sha>`, jamais `main` | Exige publisher dédié + règles + audit |
| **Audit WORM + SIEM** | `prev_hash/entry_hash`, `worm_seq`, corrélation OTel/SIEM | Demande conception append-only et réconciliation |
| **Workflow gouverné app + BI** | Même contrôle pour doc, patch, SQL RO, specs, UAT, migration | Les outils sont souvent silo (code OU data OU governance) |
| **Copilot-compatible (Split-Plane)** | Copilot propose, Harness contrôle/publie/prouve | Transforme un assistant existant en flux gouverné sans le remplacer |
| **FinOps by design** | Budgets/quotas/hard-stop/fallback local | Les outils dev ne portent pas le budget runtime multi-équipe |
| **Portabilité d'orchestration** | LangGraph maintenant, MAF plus tard | Le contrôle reste stable même si le moteur d'agents change |

### 6.3 Matrice de différenciation (synthèse)

| Capacité | IDE Agents | Frameworks agents | Plateformes agents managées | Gouvernance AI/Data | **Agent Harness** |
|---|:---:|:---:|:---:|:---:|:---:|
| UX dev IDE native | ✅ | ⚠️ | ⚠️ | ❌ | ✅ (via intégration) |
| Orchestration multi-étapes | ⚠️ | ✅ | ✅ | ❌ | ✅ |
| PEP/PDP déterministe hors LLM | ⚠️ | ❌ | ⚠️ | ✅ (partiel) | ✅ |
| SoD serveur sur artefact | ❌ | ❌ | ⚠️ | ⚠️ | ✅ |
| Anti-TOCTOU SHA-256 | ❌ | ❌ | ❌ | ⚠️ | ✅ |
| Publication Git bornée `agent/*` | ⚠️ | ❌ | ❌ | ❌ | ✅ |
| WORM hash-chaîné + SIEM | ❌ | ❌ | ⚠️ | ⚠️ | ✅ |
| FinOps par tenant/équipe/run | ⚠️ | ❌ | ⚠️ | ⚠️ | ✅ |
| App + BI + architecture unifiés | ❌ | ⚠️ | ⚠️ | ⚠️ | ✅ |
| Compatible Copilot existant | ✅ | ⚠️ | ⚠️ | N/A | ✅ |
| Local-first souverain (Ollama) | ⚠️ | ⚠️ | ⚠️ | N/A | ✅ |

_Légende : ✅ natif / cœur ; ⚠️ partiel, dépendant ou à construire ; ❌ non couvert nativement._

---

## 7. Pourquoi maintenant

- Les agents de code deviennent capables, mais les RSSI bloquent leur passage en production faute de contrôles déterministes.
- Les entreprises ont déjà Copilot/Azure/GitHub : le besoin est un **complément de gouvernance**, pas un remplacement.
- La pression réglementaire et d'audit (SOX, traçabilité, données sensibles) impose des preuves.
- Les coûts d'inférence imposent un pilotage FinOps et des stratégies local-first.

---

## 8. Risques de marché & réponse Agent Harness

| Risque | Réponse |
|---|---|
| "On a déjà Copilot" | Mode Split-Plane : Copilot reste le producteur, Agent Harness devient le contrôle. |
| "On peut construire ça avec LangGraph" | Oui pour l'orchestration; Agent Harness fournit le Control Plane gouvernance (SoD/CAS/WORM/FinOps/publisher). |
| "Ça va ralentir les devs" | Lecture seule et low-risk en V0, HITL seulement sur mutations/étapes critiques. |
| "Lock-in fournisseur" | AgentSpec déclaratif, adaptateur d'orchestration, support Ollama + Azure. |
| "Trop complexe" | Déploiement en vertical slices (V0 POC 4 semaines) avec preuves Go/No-Go. |

---

## 9. Conclusion de positionnement

Le marché offre d'excellents **moteurs d'agents** et d'excellents **assistants dev**, mais pas de **Control Plane de changement agentique** unifiant sécurité déterministe, approbation humaine sur artefact exact, publication Git bornée et preuve d'audit.

**Agent Harness** occupe ce vide : il transforme des agents puissants mais risqués en capacité industrialisable pour l'assurance et les SI régulés.
