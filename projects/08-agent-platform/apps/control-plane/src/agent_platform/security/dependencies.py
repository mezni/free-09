from collections.abc import Callable
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from agent_platform.security.exceptions import (
    AuthenticationError,
    IdentityNotProvisionedError,
)
from agent_platform.security.models import IdentityContext

_bearer = HTTPBearer(auto_error=False)


def get_current_identity(
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> IdentityContext:
    """Authenticate a request and establish its trusted tenant context.

    The verifier and resolver are injected into app.state at application startup.
    No tenant identifier or role is read from request headers/body/query params.
    """
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Bearer authentication required.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    verifier = getattr(request.app.state, "oidc_token_verifier", None)
    resolver = getattr(request.app.state, "tenant_resolver", None)
    if verifier is None or resolver is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication services are not configured.",
        )

    try:
        claims = verifier.verify(credentials.credentials)
        identity = resolver.resolve(claims["iss"], claims["sub"])
        return identity
    except AuthenticationError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid bearer token.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
    except IdentityNotProvisionedError as exc:
        # A valid but unprovisioned identity must not receive tenant access.
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Identity is not provisioned.",
        ) from exc


def require_roles(*roles: str) -> Callable[..., IdentityContext]:
    required = frozenset(roles)
    if not required or any(not role.strip() for role in required):
        raise ValueError("At least one non-empty role is required.")

    def dependency(
        identity: Annotated[IdentityContext, Depends(get_current_identity)],
    ) -> IdentityContext:
        if not identity.has_any_role(required):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions.",
            )
        return identity

    return dependency
