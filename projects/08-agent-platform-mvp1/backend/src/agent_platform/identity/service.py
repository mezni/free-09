from agent_platform.identity.models import IdentityContext
from agent_platform.identity.provider import IdentityProvider


class IdentityService:
    """Application service for resolving platform identities."""

    def __init__(self, provider: IdentityProvider) -> None:
        self._provider = provider

    def resolve_identity(self, subject: str) -> IdentityContext:
        if not subject.strip():
            raise ValueError("Identity subject must not be empty.")

        return self._provider.resolve(subject)
