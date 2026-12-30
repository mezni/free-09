from dataclasses import dataclass
from uuid import UUID

from agent_platform.security.exceptions import IdentityNotProvisionedError
from agent_platform.security.models import IdentityContext


@dataclass(frozen=True, slots=True)
class IdentityGrant:
    tenant_id: UUID
    roles: frozenset[str]


class StaticTenantResolver:
    """Resolve verified (issuer, subject) pairs using server-owned configuration.

    The mapping key is deliberately the pair (issuer, subject), not subject
    alone: subject identifiers are only unique within an issuer.
    """

    def __init__(self, grants: dict[tuple[str, str], IdentityGrant]) -> None:
        self._grants = dict(grants)

    def resolve(self, issuer: str, subject: str) -> IdentityContext:
        grant = self._grants.get((issuer, subject))
        if grant is None:
            raise IdentityNotProvisionedError("Identity is not provisioned.")
        return IdentityContext(
            issuer=issuer,
            subject=subject,
            tenant_id=grant.tenant_id,
            roles=grant.roles,
        )
