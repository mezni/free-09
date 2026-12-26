import os
from dataclasses import replace
from pathlib import Path

from fastapi import FastAPI

from agent_platform.api.routers import agents, executions, health
from agent_platform.application.services.agent_service import AgentService
from agent_platform.application.services.execution_service import (
    ExecutionService,
)
from agent_platform.domain.enums import AgentStatus
from agent_platform.execution.engine import AgentExecutionEngine
from agent_platform.registry.registry import AgentRegistry


def create_app(
    project_root: Path | None = None,
    *,
    demo_mode: bool = False,
) -> FastAPI:
    """Create and configure the Agent Platform API."""

    if project_root is None:
        project_root = Path(__file__).resolve().parents[4]

    project_root = project_root.resolve()

    # Load agent definitions from the repository.
    loaded_registry = AgentRegistry()
    loaded_registry.load_from_directory(project_root / "agents" / "code-review-agent")

    registry = loaded_registry

    # Local demo convenience only. This bypasses the publication
    # workflow, which has not been implemented yet.
    if demo_mode:
        demo_registry = AgentRegistry()

        for agent in loaded_registry.list():
            demo_registry.register(replace(agent, status=AgentStatus.PUBLISHED))

        registry = demo_registry

    engine = AgentExecutionEngine(
        project_root=project_root,
    )

    agent_service = AgentService(registry)
    execution_service = ExecutionService(engine)

    app = FastAPI(
        title="Agent Platform API",
        description=("API for discovering and executing enterprise agents."),
        version="0.1.0",
    )

    app.state.agent_service = agent_service
    app.state.execution_service = execution_service

    app.include_router(health.router)
    app.include_router(agents.router)
    app.include_router(executions.router)

    return app


app = create_app(
    demo_mode=os.getenv(
        "AGENT_PLATFORM_DEMO_MODE",
        "false",
    ).lower()
    == "true"
)
