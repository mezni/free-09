from fastapi import Header, HTTPException, Request, status

from agent_platform.application.executions.service import ExecutionService
from agent_platform.authorization import ActorContext
from agent_platform.identity.local_provider import (
    DisabledIdentityError,
    UnknownIdentityError,
)
from agent_platform.identity.service import IdentityService


def get_execution_service(request: Request) -> ExecutionService:
    service = getattr(request.app.state, "execution_service", None)

    if service is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Execution service is not configured.",
        )

    return service


def get_current_actor(
    request: Request,
    demo_subject: str | None = Header(
        default=None,
        alias="X-Demo-Subject",
    ),
) -> ActorContext:
    settings = request.app.state.settings

    # The local identity adapter is never an authentication mechanism
    # outside the development environment.
    if settings.environment != "development":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication provider is not configured.",
        )

    if not demo_subject:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing demo identity.",
        )

    identity_service: IdentityService | None = getattr(
        request.app.state,
        "identity_service",
        None,
    )

    if identity_service is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Identity service is not configured.",
        )

    try:
        identity = identity_service.resolve_identity(demo_subject)
    except (UnknownIdentityError, DisabledIdentityError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid demo identity.",
        ) from exc

    return ActorContext.from_identity(identity)
