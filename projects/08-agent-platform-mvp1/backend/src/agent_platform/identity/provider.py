from typing import Protocol

from agent_platform.identity.models import IdentityContext


class IdentityProvider(Protocol):
    """Contract implemented by local and external identity adapters."""

    def resolve(self, subject: str) -> IdentityContext:
        """Resolve a trusted identity subject into a platform context."""
        ...
