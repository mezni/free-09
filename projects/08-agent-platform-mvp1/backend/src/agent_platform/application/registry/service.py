import builtins
import hashlib
from pathlib import Path
from uuid import UUID

from agent_platform.agent_definition import load_agent_definition
from agent_platform.application.registry.commands import (
    ChangeAgentStatusCommand,
    RegisterAgentCommand,
    RegisterAgentVersionCommand,
)
from agent_platform.application.registry.queries import (
    GetAgentQuery,
    ListAgentsQuery,
    ListAgentVersionsQuery,
)
from agent_platform.authorization import (
    AccessDeniedError,
    ActorContext,
    AuthorizationService,
    Permission,
)
from agent_platform.domain.entities import Agent, AgentVersion
from agent_platform.domain.exceptions import InvalidAgentError
from agent_platform.domain.repositories import AgentRepository


class AgentNotFoundError(Exception):
    pass


class AgentAlreadyExistsError(Exception):
    pass


class AgentVersionAlreadyExistsError(Exception):
    pass


class AgentRegistryService:
    def __init__(
        self,
        repository: AgentRepository,
        authorization: AuthorizationService | None = None,
    ) -> None:
        self._repository = repository
        self._authorization = authorization or AuthorizationService()

    def register(
        self,
        actor: ActorContext,
        command: RegisterAgentCommand,
    ) -> Agent:
        self._authorization.require(
            actor,
            Permission.AGENT_REGISTER,
            command.team_id,
        )

        definition = load_agent_definition(command.definition_path)

        if not definition.owner_team:
            raise InvalidAgentError("Agent team ownership is required.")

        if self._repository.get_by_slug(actor.tenant_id, definition.slug):
            raise AgentAlreadyExistsError(f"Agent '{definition.slug}' already exists.")

        agent = Agent(
            tenant_id=actor.tenant_id,
            team_id=command.team_id,
            owner_id=actor.user_id,
            name=definition.name,
            slug=definition.slug,
            description=definition.description,
        )

        version = self._build_version(
            agent_id=agent.id,
            definition_path=command.definition_path,
            version=definition.version,
            created_by=actor.user_id,
        )

        # Do not persist the agent until the definition and initial version
        # have both been constructed successfully.
        self._repository.add(agent)
        self._repository.add_version(version)

        return agent

    def register_version(
        self,
        actor: ActorContext,
        command: RegisterAgentVersionCommand,
    ) -> AgentVersion:
        agent = self._get_authorized_agent(
            actor,
            command.agent_id,
            Permission.AGENT_VERSION_CREATE,
        )

        definition = load_agent_definition(command.definition_path)

        if definition.slug != agent.slug:
            raise InvalidAgentError(
                "A new version must preserve the registered agent slug."
            )

        existing_versions = self._repository.get_versions(agent.id)

        if any(item.version == definition.version for item in existing_versions):
            raise AgentVersionAlreadyExistsError(
                f"Version '{definition.version}' already exists."
            )

        version = self._build_version(
            agent_id=agent.id,
            definition_path=command.definition_path,
            version=definition.version,
            created_by=actor.user_id,
        )

        self._repository.add_version(version)
        return version

    def get(
        self,
        actor: ActorContext,
        query: GetAgentQuery,
    ) -> Agent:
        return self._get_authorized_agent(
            actor,
            query.agent_id,
            Permission.AGENT_READ,
        )

    def list(
        self,
        actor: ActorContext,
        query: ListAgentsQuery,
    ) -> list[Agent]:
        if query.team_id is not None:
            self._authorization.require(
                actor,
                Permission.AGENT_READ,
                query.team_id,
            )
            return self._repository.list_by_scope(
                actor.tenant_id,
                query.team_id,
            )

        agents: dict[UUID, Agent] = {}

        for team_id in actor.team_ids:
            try:
                self._authorization.require(
                    actor,
                    Permission.AGENT_READ,
                    team_id,
                )
            except AccessDeniedError:
                continue

            for agent in self._repository.list_by_scope(
                actor.tenant_id,
                team_id,
            ):
                agents[agent.id] = agent

        return list(agents.values())

    def list_versions(
        self,
        actor: ActorContext,
        query: ListAgentVersionsQuery,
    ) -> builtins.list[AgentVersion]:
        agent = self._get_authorized_agent(
            actor,
            query.agent_id,
            Permission.AGENT_READ,
        )
        return self._repository.get_versions(agent.id)

    def change_status(
        self,
        actor: ActorContext,
        command: ChangeAgentStatusCommand,
    ) -> Agent:
        agent = self._repository.get_by_id(
            actor.tenant_id,
            command.agent_id,
        )

        if agent is None:
            raise AgentNotFoundError("Agent not found.")

        permission = (
            Permission.AGENT_ARCHIVE
            if command.action == "archive"
            else Permission.AGENT_STATUS_CHANGE
        )

        self._authorization.require(
            actor,
            permission,
            agent.team_id,
        )

        if command.action == "enable":
            agent.enable()
        elif command.action == "disable":
            agent.disable()
        elif command.action == "archive":
            agent.archive()
        else:
            raise ValueError(f"Unsupported agent action: {command.action}")

        return agent

    def _get_authorized_agent(
        self,
        actor: ActorContext,
        agent_id: UUID,
        permission: Permission,
    ) -> Agent:
        agent = self._repository.get_by_id(
            actor.tenant_id,
            agent_id,
        )

        # Avoid disclosing whether an inaccessible resource exists.
        if agent is None:
            raise AgentNotFoundError("Agent not found.")

        try:
            self._authorization.require(
                actor,
                permission,
                agent.team_id,
            )
        except AccessDeniedError as exc:
            raise AgentNotFoundError("Agent not found.") from exc

        return agent

    @staticmethod
    def _build_version(
        agent_id: UUID,
        definition_path: str,
        version: str,
        created_by: UUID,
    ) -> AgentVersion:
        content = Path(definition_path).read_bytes()
        definition_hash = hashlib.sha256(content).hexdigest()

        return AgentVersion(
            agent_id=agent_id,
            version=version,
            definition_hash=definition_hash,
            created_by=created_by,
        )
