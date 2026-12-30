from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from agent_platform.api.router import api_router
from agent_platform.application.executions.service import ExecutionService
from agent_platform.application.registry.service import AgentRegistryService
from agent_platform.application.runtime.execution_runtime import (
    ExecutionRuntimeService,
)
from agent_platform.application.runtime.execution_worker import ExecutionWorker
from agent_platform.application.runtime.worker_lifecycle import WorkerLifecycle
from agent_platform.application.runtime.worker_runner import ExecutionWorkerRunner
from agent_platform.authorization import AuthorizationService
from agent_platform.config import Settings, get_settings
from agent_platform.identity.local_provider import LocalIdentityProvider
from agent_platform.identity.service import IdentityService
from agent_platform.infrastructure.mcp import (
    DevelopmentActorResolver,
    create_mcp_server,
)
from agent_platform.infrastructure.messaging.memory.execution_queue import (
    InMemoryExecutionQueue,
)
from agent_platform.infrastructure.persistence.memory.agent_repository import (
    InMemoryAgentRepository,
)
from agent_platform.infrastructure.persistence.memory.execution_repository import (
    InMemoryExecutionRepository,
)
from agent_platform.infrastructure.runtime.engine_factory import (
    create_execution_engine,
)


def create_app(
    settings: Settings | None = None,
    *,
    agent_repository: InMemoryAgentRepository | None = None,
    execution_repository: InMemoryExecutionRepository | None = None,
    execution_queue: InMemoryExecutionQueue | None = None,
) -> FastAPI:
    settings = settings or get_settings()

    agents = agent_repository or InMemoryAgentRepository()
    executions = execution_repository or InMemoryExecutionRepository()
    queue = execution_queue or InMemoryExecutionQueue()

    identity_service = IdentityService(LocalIdentityProvider(settings.identity_dir))
    authorization = AuthorizationService()

    registry_service = AgentRegistryService(
        repository=agents,
        authorization=authorization,
    )

    execution_service = ExecutionService(
        agent_repository=agents,
        execution_repository=executions,
        authorization=authorization,
        execution_queue=queue,
    )
    execution_engine = create_execution_engine(
        settings.execution_engine,
        copilot_runtime_path=settings.copilot_runtime_path,
        copilot_timeout_seconds=settings.copilot_timeout_seconds,
    )
    runtime = ExecutionRuntimeService(
        execution_repository=executions,
        engine=execution_engine,
    )

    worker = ExecutionWorker(
        queue=queue,
        runtime=runtime,
    )
    runner = ExecutionWorkerRunner(worker)
    worker_lifecycle = WorkerLifecycle(runner)

    # MCP server is only created in development environment
    mcp_server = None
    if settings.environment == "development":
        actor_resolver = DevelopmentActorResolver(
            identity_service=identity_service,
            subject=settings.mcp_demo_subject,
            environment=settings.environment,
        )

        mcp_server = create_mcp_server(
            registry_service=registry_service,
            execution_service=execution_service,
            actor_resolver=actor_resolver,
        )

        # The MCP SDK app has its own lifespan. Enter it explicitly from
        # FastAPI's lifespan so its session manager is initialized and closed.
        mcp_app = mcp_server.streamable_http_app(
            streamable_http_path="/",
            json_response=True,
            stateless_http=True,
            host="127.0.0.1",
        )
    else:
        mcp_app = None

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        if mcp_app is not None:
            async with mcp_app.router.lifespan_context(mcp_app):
                worker_lifecycle.start()
                try:
                    yield
                finally:
                    worker_lifecycle.stop()
        else:
            worker_lifecycle.start()
            try:
                yield
            finally:
                worker_lifecycle.stop()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Enterprise Agent Platform API",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=[
            "Authorization",
            "Content-Type",
            "X-Request-ID",
            "X-Demo-Subject",
        ],
    )

    # Shared application dependencies.
    app.state.settings = settings
    app.state.identity_service = identity_service
    app.state.agent_repository = agents
    app.state.execution_repository = executions
    app.state.execution_queue = queue
    app.state.agent_registry_service = registry_service
    app.state.execution_service = execution_service
    app.state.worker_lifecycle = worker_lifecycle
    app.state.mcp_server = mcp_server
    app.state.execution_engine = execution_engine

    app.include_router(api_router)

    # Mount the MCP transport at /mcp only when configured
    if mcp_app is not None:
        app.mount("/mcp", mcp_app, name="mcp")

    @app.get("/", tags=["Root"])
    async def root() -> dict[str, str]:
        return {
            "name": settings.app_name,
            "version": settings.app_version,
            "documentation": "/docs",
            "mcp": "/mcp",
        }

    return app


app = create_app()
