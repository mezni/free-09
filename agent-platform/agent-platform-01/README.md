# Agent Platform - Multi-Agent Platform with GitHub Integration

## 📋 Overview

Agent Platform is a multi-tenant agent platform that enables:
- User authentication and team management
- Agent creation with authorized tools
- Policy-driven execution approvals
- GitHub integration via GitHub Copilot SDK
- Complete test coverage across 5 test levels

## 🏗️ Test Structure (P1-P10)

The platform implements all 5 test levels as specified:

| Level | Focus | Tests |
|-------|-------|-------|
| **Unit** | Services work independently | test_policy_engine, test_team_service, test_identity_service |
| **Integration** | Modules communicate correctly | API endpoint tests, GitHub API mocking |
| **Security** | Permissions and access protected | team isolation, execution isolation, auth gates |
| **Architecture** | Dependencies respect boundaries | import-linter contracts, module boundaries |
| **E2E** | Full workflow execution | GitHub Issue Assistant end-to-end flow |

**Total: 122 tests passing, 6 expected xfails**

## 🔧 Dependencies

### dev dependencies (pyproject.toml)
```toml
dev = [
    "import-linter>=2.5.0",
    "httpx>=0.29.0",
    "pytest>=9.2.0",
    "pytest-asyncio>=1.5.0",
    "ruff>=0.17.8",
    "uv>=0.5.0",
]
```

### pytest markers
```toml
markers = [
    "unit: unit tests",
    "integration: integration tests",
    "security: security tests",
    "architecture: architecture tests",
    "e2e: end-to-end tests",
]
```

### import-linter contracts (3 rules)
1. **Routers cannot import repositories directly** - prevents `api.modules.*.router` from importing `api.modules.*.repo`
2. **Workers cannot import Routers** - prevents `worker.*` from importing `api.modules.*.router`
3. **GitHub connectors cannot know SQLAlchemy models** - prevents `api.modules.integrations.connectors.github` from importing `api.modules.*`

## 🧪 E2E Test - GitHub Issue Assistant

New test: `tests/e2e/test_agent_execution.py`

**8-step workflow:**
1. **Authentification** - User logs in to Agent Platform
2. **Sélection de l'Agent** - Select "GitHub Issue Assistant"
3. **Exécution** - Request: "Analyze this repository and create an issue for a bug identified"
4. **Analyse** - Worker uses GitHub and GitHub Copilot SDK (mocked)
5. **Policy** - Policy Engine detects action requiring approval
6. **Approbation** - User approves the action
7. **Exécution GitHub** - Issue created on GitHub (mocked)
8. **Résultat** - Execution passes to `completed`

Uses `httpx.MockTransport` via `github_api_client` fixture for zero-network testing.

## 🚀 Platform Runtime

### Starting the platform
```bash
cd /home/dali/WORK/agent-platform
bash scripts/setup.sh    # Install dependencies
bash scripts/start.sh   # Start backend + worker
uv run python scripts/seed_demo.py  # Seed demo data
```

### Demo credentials
- **User:** `demo@agent-platform.local`
- **Password:** `DemoPassword123!`
- **Team:** `Demo Engineering Team`

### API endpoints
- `GET /health` - Health check
- `POST /identity/register` - Register user
- `POST /identity/login` - Login
- `POST /teams/` - Create team
- `POST /teams/{team_id}/agents/` - Create agent
- `GET /teams/{team_id}/agents/` - List agents
- `POST /executions/` - Create execution
- `GET /executions/{id}` - Get execution status
- `POST /executions/{id}/approve` - Approve action
- `POST /executions/{id}/complete` - Complete execution

### VS Code Extension
- Install from `/home/dali/WORK/agent-platform/vscode-extension`
- Commands: `agentPlatform: Login`, `agentPlatform: Run Agent`, `agentPlatform: Approve`, `agentPlatform: Reject`, `agentPlatform: Refresh`

## 📊 Test Results

```
$ python3 -m pytest tests/ --tb=short
122 passed, 6 xfailed in 35.44s
```

## 📁 Project Structure

```
agent-platform/
├── backend/           # FastAPI backend
├── worker/            # Execution worker with Copilot SDK
├── vscode-extension/  # VS Code extension
├── scripts/           # Setup/start/seed scripts
├── docs/              # Documentation
├── tests/             # Test suite (5 levels)
└── import-linter.toml # Architecture contracts
```

## 🛠️ Development

### Running specific test levels
```bash
cd backend
python3 -m pytest tests/unit/    # Unit tests
python3 -m pytest tests/security/ # Security tests
python3 -m pytest tests/architecture/ # Architecture tests
python3 -m pytest tests/e2e/      # E2E tests
python3 -m pytest tests/integration/ # Integration tests
```

### Import-linter check
```bash
cd backend
uv run import-linter lint importlinter.toml
# or simply
uv run import-linter lint
```

## 📜 License

MIT License