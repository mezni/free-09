# Agent Harness — Documentation Produit (docs2)

Ce dossier présente **Agent Harness** sous un angle produit et marché : découverte du marché, positionnement, vue produit détaillée, cas d'usage et architecture.

## Contenu

| Document | Description |
|---|---|
| [`01-market-discovery-and-positioning.md`](./01-market-discovery-and-positioning.md) | Étude de marché (catégories et produits représentatifs), problèmes résolus par ces solutions, avantages d'Agent Harness, différenciateurs clés. |
| [`02-product-view.md`](./02-product-view.md) | Vue produit détaillée : proposition de valeur, personas, capacités, parcours utilisateur, modèle de gouvernance, packaging et KPIs. |
| [`03-use-cases.md`](./03-use-cases.md) | Cas d'usage détaillés par domaine (app, BI, architecture, sécurité, modernisation legacy) avec flux, contrôles et résultats attendus. |
| [`04-architecture.md`](./04-architecture.md) | Architecture détaillée : composants, flux de données, modèles de contrôle (PEP/PDP, SoD, CAS anti-TOCTOU, WORM), déploiement et sécurité. |
| [`05-functionalities.md`](./05-functionalities.md) | Catalogue des fonctionnalités (IAM, AgentSpecs/policies, runs, RAG, MCP, modèles, HITL/CAS, Git, audit/WORM, observabilité, portails, IDE, admin) avec priorité V0/V1/V2. |
| [`06-project-structure.md`](./06-project-structure.md) | Structure monorepo proposée (`agent-platform/`) : apps (api/worker/publisher/mcp-gateway/portal), packages partagés, agents, config, database, infra, tests et conventions. |

## Résumé exécutif

**Agent Harness** est un **Control Plane Zero Trust** pour orchestrer des agents IA en environnement régulé (assurance, SI d'entreprise). Il sépare strictement :

- **Control Plane (autorité déterministe)** : identité, politiques PEP/PDP, séparation des tâches (SoD), verrouillage cryptographique SHA-256 anti-TOCTOU, FinOps, audit WORM.
- **Data Plane (exécution non autoritaire)** : agents LLM/outils (LangGraph, MCP, Ollama/Azure OpenAI, mode Split-Plane Copilot) qui proposent des livrables mais ne publient jamais directement en production.

> Principe central : **un LLM propose, la plateforme contrôle, un humain habilité décide.**
