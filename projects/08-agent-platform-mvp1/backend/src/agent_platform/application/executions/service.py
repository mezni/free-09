from uuid import UUID

from agent_platform.application.executions.commands import (
    CreateExecutionCommand,
)
from agent_platform.application.executions.queries import (
    GetExecutionQuery,
    ListExecutionsQuery,
)
from agent_platform.application.runtime.execution_queue import (
    ExecutionMessage,
    ExecutionQueue,
)
from agent_platform.authorization import (
    AccessDeniedError,
    ActorContext,
    AuthorizationService,
    Permission,
)
from agent_platform.domain.entities import Execution
from agent_platform.domain.enums import AgentStatus
from agent_platform.domain.repositories import (
    AgentRepository,
    ExecutionRepository,
)


class ExecutionNotFoundError(Exception):
    """Raised when an execution cannot be found in the actor's scope."""


class AgentNotExecutableError(Exception):
    """Raised when the requested agent cannot be executed."""


class ExecutionService:
    def __init__(
        self,
        agent_repository: AgentRepository,
        execution_repository: ExecutionRepository,
        authorization: AuthorizationService | None = None,
        execution_queue: ExecutionQueue | None = None,
    ) -> None:
        self._agents = agent_repository
        self._executions = execution_repository
        self._authorization = authorization or AuthorizationService()
        self._execution_queue = execution_queue

    def create(
        self,
        actor: ActorContext,
        command: CreateExecutionCommand,
    ) -> Execution:
        agent = self._agents.get_by_id(
            actor.tenant_id,
            command.agent_id,
        )

        if agent is None:
            raise ExecutionNotFoundError("Agent not found.")

        try:
            self._authorization.require(
                actor,
                Permission.EXECUTION_CREATE,
                agent.team_id,
            )
        except AccessDeniedError as exc:
            raise ExecutionNotFoundError("Agent not found.") from exc

        if agent.status != AgentStatus.ACTIVE:
            raise AgentNotExecutableError("Only active agents can be executed.")

        version = self._agents.get_version(
            agent.id,
            command.agent_version_id,
        )

        if version is None:
            raise ExecutionNotFoundError("Agent version not found.")

        execution = Execution(
            tenant_id=actor.tenant_id,
            team_id=agent.team_id,
            agent_id=agent.id,
            agent_version_id=version.id,
            requested_by=actor.user_id,
            task=command.task,
        )

        self._executions.add(execution)

        if self._execution_queue is not None:
            self._execution_queue.publish(
                ExecutionMessage.create(
                    execution_id=execution.id,
                    tenant_id=execution.tenant_id,
                )
            )

        return execution

    def get(
        self,
        actor: ActorContext,
        query: GetExecutionQuery,
    ) -> Execution:
        execution = self._executions.get_by_id(
            actor.tenant_id,
            query.execution_id,
        )

        if execution is None:
            raise ExecutionNotFoundError("Execution not found.")

        try:
            self._authorization.require(
                actor,
                Permission.EXECUTION_READ,
                execution.team_id,
            )
        except AccessDeniedError as exc:
            raise ExecutionNotFoundError("Execution not found.") from exc

        return execution

    def list(
        self,
        actor: ActorContext,
        query: ListExecutionsQuery,
    ) -> list[Execution]:
        if query.team_id is not None:
            try:
                self._authorization.require(
                    actor,
                    Permission.EXECUTION_READ,
                    query.team_id,
                )
            except AccessDeniedError:
                return []

            return self._executions.list_by_scope(
                actor.tenant_id,
                frozenset({query.team_id}),
            )

        readable_teams: set[UUID] = set()

        for team_id in actor.team_ids:
            try:
                self._authorization.require(
                    actor,
                    Permission.EXECUTION_READ,
                    team_id,
                )
            except AccessDeniedError:
                continue

            readable_teams.add(team_id)

        return self._executions.list_by_scope(
            actor.tenant_id,
            frozenset(readable_teams),
        )
