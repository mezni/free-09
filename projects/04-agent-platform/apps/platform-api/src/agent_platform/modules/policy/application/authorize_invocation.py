from agent_platform.modules.agent_registry.domain.models import AgentDefinition
from agent_platform.modules.policy.domain.exceptions import AuthorizationError


class AuthorizeInvocation:
    DEMO_USER = "demo-developer"

    def execute(self, user: str, agent: AgentDefinition) -> None:
        if user != self.DEMO_USER:
            raise AuthorizationError("User is not authorized in this demo.")
        if "source.read" not in agent.permissions:
            raise AuthorizationError("Agent does not have the source.read permission.")
