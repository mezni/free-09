from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from agent_platform.security.dependencies import get_current_identity
from agent_platform.security.models import IdentityContext

router = APIRouter(prefix="/v1/auth", tags=["authentication"])


class AuthenticatedPrincipal(BaseModel):
    issuer: str
    subject: str
    tenant_id: str
    roles: list[str]


@router.get("/me", response_model=AuthenticatedPrincipal)
def get_me(
    identity: Annotated[IdentityContext, Depends(get_current_identity)],
) -> AuthenticatedPrincipal:
    """Return the authenticated principal; useful for the local demo."""
    return AuthenticatedPrincipal(
        issuer=identity.issuer,
        subject=identity.subject,
        tenant_id=str(identity.tenant_id),
        roles=sorted(identity.roles),
    )
