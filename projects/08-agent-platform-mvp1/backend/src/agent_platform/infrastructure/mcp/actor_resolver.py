from collections.abc import Callable

from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.mcpserver import Context

from agent_platform.authorization import ActorContext
from agent_platform.identity.local_provider import (
    DisabledIdentityError,
    UnknownIdentityError,
)
from agent_platform.identity.service import IdentityService


class McpAuthenticationError(Exception):
    """Raised when an MCP request cannot be mapped to a platform actor."""


ActorResolver = Callable[[Context], ActorContext]


class DevelopmentActorResolver:
    """Resolve a trusted local identity for a development STDIO process.

    The subject must come from trusted process configuration, never from
    MCP tool arguments or request headers.
    """

    def __init__(
        self,
        identity_service: IdentityService,
        subject: str,
        environment: str,
    ) -> None:
        if environment != "development":
            raise ValueError(
                "DevelopmentActorResolver can only be used in development."
            )

        if not subject.strip():
            raise ValueError("A development identity subject is required.")

        self._identity_service = identity_service
        self._subject = subject

    def __call__(self, ctx: Context) -> ActorContext:
        del ctx  # STDIO has no authenticated HTTP request context.
        return self._resolve(self._subject)

    def _resolve(self, subject: str) -> ActorContext:
        try:
            identity = self._identity_service.resolve_identity(subject)
        except (UnknownIdentityError, DisabledIdentityError, ValueError) as exc:
            raise McpAuthenticationError(
                "The configured development identity is invalid."
            ) from exc

        return ActorContext.from_identity(identity)


class VerifiedTokenActorResolver:
    """Resolve a platform actor from the MCP SDK's verified HTTP access token.

    The MCP SDK authentication middleware must validate the token before
    this resolver is called. This class does not validate JWT signatures.
    """

    def __init__(self, identity_service: IdentityService) -> None:
        self._identity_service = identity_service

    def __call__(self, ctx: Context) -> ActorContext:
        del ctx

        access_token = get_access_token()

        if access_token is None:
            raise McpAuthenticationError("An authenticated MCP request is required.")

        subject = access_token.subject

        if not subject or not subject.strip():
            raise McpAuthenticationError(
                "The verified access token has no user subject."
            )

        try:
            identity = self._identity_service.resolve_identity(subject)
        except (UnknownIdentityError, DisabledIdentityError, ValueError) as exc:
            raise McpAuthenticationError(
                "The authenticated identity is not enabled on this platform."
            ) from exc

        return ActorContext.from_identity(identity)
