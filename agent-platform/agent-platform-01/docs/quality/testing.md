# Tests et critères d'acceptation

## Pyramide de tests

```mermaid
flowchart TB
    E2E[E2E : parcours utilisateur complet]
    SEC[Security : auth, isolation, approval, secrets]
    INT[Integration : API, DB, GitHub mock, worker]
    UNIT[Unit : services, policy engine, state machine]
    E2E --> SEC --> INT --> UNIT
```

## Organisation

```text
tests/
├── unit/
├── integration/
├── security/
├── architecture/
└── e2e/
```

## Exemples de tests obligatoires

### Unit
- `default deny`.
- mapping outil → décision.
- transitions de statut.
- hash canonique d'action.
- approbation expirée ou déjà consommée.

### Integration
- routes authentifiées.
- persistence SQLite.
- connecteur GitHub via `httpx.MockTransport`.
- worker claim et update d'une exécution.
- reprise après approbation.

### Security
- accès cross-team refusé.
- approbation par rôle non autorisé refusée.
- secret absent des réponses et logs.
- action `deny` non exécutée.
- action modifiée après approbation refusée.
- replay d'approbation impossible.
- prompt injection ne modifie pas les permissions.

### Architecture
- routers n'importent pas directement les repositories.
- worker n'importe pas les routers.
- connecteur GitHub ne dépend pas des modèles ORM.
- dépendances inter-modules explicites.

### E2E
- lancer une exécution depuis API/VS Code ;
- worker la récupère ;
- agent lit un repository de test ;
- action d'écriture attend une approbation ;
- approbation reprend l'exécution ;
- issue créée une seule fois ;
- résultat affiché.

## Commandes indicatives

```bash
cd backend
uv run pytest tests/unit -v
uv run pytest tests/integration -v
uv run pytest tests/security -v
uv run pytest tests/architecture -v
uv run pytest tests/e2e -v
uv run ruff check .
```

```bash
cd worker
uv run pytest -v
uv run ruff check .
```

```bash
cd vscode-extension
npm run compile
npm test
```

`npm test` n'est valable que lorsqu'un framework et un script de test ont été configurés.

## Gate de démo
Aucune démo d'écriture GitHub avant validation des tests d'isolation, de policy, d'approbation, de non-rejeu et d'idempotence.
