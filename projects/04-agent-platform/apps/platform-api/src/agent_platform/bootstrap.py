import os
from dataclasses import dataclass
from pathlib import Path

from fastapi import FastAPI

from agent_platform.entrypoints.api.routers.agents import router as agents_router
from agent_platform.entrypoints.api.routers.executions import router as executions_router
from agent_platform.entrypoints.api.routers.health import router as health_router
from agent_platform.modules.agent_registry.application.list_agents import ListAgents
from agent_platform.modules.agent_registry.infrastructure.json_repository import (
    JsonAgentRepository,
)
from agent_platform.modules.audit.infrastructure.sqlite_repository import (
    SqliteAuditRepository,
)
from agent_platform.modules.execution.application.invoke_agent import InvokeAgent
from agent_platform.modules.execution.infrastructure.subprocess_runner import (
    SubprocessAgentRunner,
)
from agent_platform.modules.policy.application.authorize_invocation import (
    AuthorizeInvocation,
)
from agent_platform.modules.standards.infrastructure.yaml_repository import (
    YamlStandardsRepository,
)


@dataclass(frozen=True, slots=True)
class Container:
    list_agents: ListAgents
    invoke_agent: InvokeAgent
    audit: SqliteAuditRepository


def find_project_root() -> Path:
    configured = os.getenv("AGENT_PLATFORM_ROOT")
    if configured:
        return Path(configured).expanduser().resolve()

    current = Path(__file__).resolve()
    for candidate in current.parents:
        if (candidate / "agents").is_dir() and (candidate / "standards").is_dir():
            return candidate
    raise RuntimeError(
        "Cannot locate project root. Set AGENT_PLATFORM_ROOT to the repository root."
    )


def build_container(
    project_root: Path | None = None,
    database_path: Path | None = None,
) -> Container:
    root = (project_root or find_project_root()).resolve()
    catalog_path = (
        Path(os.environ["AGENT_CATALOG_PATH"])
        if os.getenv("AGENT_CATALOG_PATH")
        else Path(__file__).parent / "modules/agent_registry/infrastructure/agents.json"
    )
    standards_path = (
        Path(os.environ["AGENT_STANDARDS_PATH"])
        if os.getenv("AGENT_STANDARDS_PATH")
        else root / "standards/enterprise-ai/rules.yaml"
    )
    db_path = database_path or Path(
        os.getenv("AGENT_DB_PATH", os.getenv("DEMO_DB", str(root / "demo.db")))
    )

    agent_repository = JsonAgentRepository(catalog_path)
    audit = SqliteAuditRepository(db_path)
    return Container(
        list_agents=ListAgents(agent_repository),
        invoke_agent=InvokeAgent(
            project_root=root,
            agents=agent_repository,
            standards=YamlStandardsRepository(standards_path),
            authorizer=AuthorizeInvocation(),
            runner=SubprocessAgentRunner(root / "agents"),
            audit=audit,
        ),
        audit=audit,
    )


def create_application(
    project_root: Path | None = None,
    database_path: Path | None = None,
) -> FastAPI:
    application = FastAPI(
        title="Enterprise Agent Platform",
        version="0.2.0",
        description="Governed agent discovery, invocation and execution audit demo.",
    )
    application.state.container = build_container(project_root, database_path)
    application.include_router(health_router)
    application.include_router(agents_router)
    application.include_router(executions_router)
    return application
