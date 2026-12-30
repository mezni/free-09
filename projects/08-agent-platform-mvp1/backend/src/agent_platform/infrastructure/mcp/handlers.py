from uuid import UUID

from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError

from agent_platform.application.executions.commands import (
    CreateExecutionCommand,
)
from agent_platform.application.executions.queries import GetExecutionQuery
from agent_platform.application.executions.service import (
    AgentNotExecutableError,
    ExecutionNotFoundError,
    ExecutionService,
)
from agent_platform.application.mcp_gateway.contracts import (
    AgentDetails,
    AgentSummary,
    ExecutionDetails,
    ExecutionSubmission,
    GetAgentRequest,
    GetExecutionRequest,
    InvokeAgentRequest,
    ListAgentsRequest,
)
from agent_platform.application.registry.queries import (
    GetAgentQuery,
    ListAgentsQuery,
)
from agent_platform.application.registry.service import (
    AgentNotFoundError,
    AgentRegistryService,
)
from agent_platform.application.runtime.exceptions import (
    ExecutionDispatchError,
)
from agent_platform.authorization import AccessDeniedError, ActorContext
from agent_platform.infrastructure.mcp.actor_resolver import (
    ActorResolver,
    McpAuthenticationError,
)


def register_mcp_tools(
    server: MCPServer,
    registry_service: AgentRegistryService,
    execution_service: ExecutionService,
    actor_resolver: ActorResolver,
) -> None:
    def resolve_actor(ctx: Context) -> ActorContext:
        try:
            return actor_resolver(ctx)
        except McpAuthenticationError as exc:
            raise ToolError("Authentication required or identity unavailable.") from exc

    def list_agents(
        ctx: Context,
        team_id: UUID | None = None,
    ) -> list[AgentSummary]:
        request = ListAgentsRequest(team_id=team_id)
        actor = resolve_actor(ctx)

        try:
            agents = registry_service.list(
                actor,
                ListAgentsQuery(team_id=request.team_id),
            )
        except AccessDeniedError as exc:
            raise ToolError("Team not found or access denied.") from exc

        return [
            AgentSummary.model_validate(agent, from_attributes=True) for agent in agents
        ]

    def get_agent(
        ctx: Context,
        agent_id: UUID,
    ) -> AgentDetails:
        request = GetAgentRequest(agent_id=agent_id)
        actor = resolve_actor(ctx)

        try:
            agent = registry_service.get(
                actor,
                GetAgentQuery(agent_id=request.agent_id),
            )
        except AgentNotFoundError as exc:
            raise ToolError("Agent not found or access denied.") from exc

        return AgentDetails.model_validate(
            agent,
            from_attributes=True,
        )

    def invoke_agent(
        ctx: Context,
        agent_id: UUID,
        agent_version_id: UUID,
        task: str,
    ) -> ExecutionSubmission:
        request = InvokeAgentRequest(
            agent_id=agent_id,
            agent_version_id=agent_version_id,
            task=task,
        )
        actor = resolve_actor(ctx)

        try:
            execution = execution_service.create(
                actor=actor,
                command=CreateExecutionCommand(
                    agent_id=request.agent_id,
                    agent_version_id=request.agent_version_id,
                    task=request.task,
                ),
            )
        except ExecutionNotFoundError as exc:
            raise ToolError(
                "Agent or agent version not found, or access denied."
            ) from exc
        except AgentNotExecutableError as exc:
            raise ToolError("The requested agent is not executable.") from exc
        except ExecutionDispatchError as exc:
            raise ToolError(
                "Execution was created but could not be dispatched. "
                f"Execution ID: {exc.execution_id}"
            ) from exc

        return ExecutionSubmission(
            execution_id=execution.id,
            status=execution.status,
        )

    def get_execution(
        ctx: Context,
        execution_id: UUID,
    ) -> ExecutionDetails:
        request = GetExecutionRequest(execution_id=execution_id)
        actor = resolve_actor(ctx)

        try:
            execution = execution_service.get(
                actor,
                GetExecutionQuery(
                    execution_id=request.execution_id,
                ),
            )
        except ExecutionNotFoundError as exc:
            raise ToolError("Execution not found or access denied.") from exc

        return ExecutionDetails(
            execution_id=execution.id,
            status=execution.status,
            agent_id=execution.agent_id,
            agent_version_id=execution.agent_version_id,
            team_id=execution.team_id,
            requested_by=execution.requested_by,
            created_at=execution.created_at,
            started_at=execution.started_at,
            completed_at=execution.completed_at,
            failure_reason=execution.failure_reason,
            output=execution.output,
        )

    server.add_tool(
        list_agents,
        name="list_agents",
        description=("List agents accessible to the authenticated developer."),
        structured_output=True,
    )

    server.add_tool(
        get_agent,
        name="get_agent",
        description=("Retrieve details of an accessible agent."),
        structured_output=True,
    )

    server.add_tool(
        invoke_agent,
        name="invoke_agent",
        description=(
            "Submit a task to an authorized agent version for "
            "asynchronous execution. Returns the execution identifier "
            "and initial status."
        ),
        structured_output=True,
    )

    server.add_tool(
        get_execution,
        name="get_execution",
        description=("Retrieve the status and details of an accessible execution."),
        structured_output=True,
    )
