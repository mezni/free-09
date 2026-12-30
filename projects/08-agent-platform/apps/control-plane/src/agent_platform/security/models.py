from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class IdentityContext:
    """Identity established by verified authentication and server-side mapping."""

    issuer: str
    subject: str
    tenant_id: UUID
    roles: frozenset[str]

    def has_any_role(self, required_roles: frozenset[str]) -> bool:
        return bool(self.roles.intersection(required_roles))
