from fastapi import Request

from agent_platform.application.services.agent_service import AgentService
from agent_platform.application.services.execution_service import (
    ExecutionService,
)


def get_agent_service(request: Request) -> AgentService:
    return request.app.state.agent_service


def get_execution_service(request: Request) -> ExecutionService:
    return request.app.state.execution_service
