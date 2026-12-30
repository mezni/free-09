from dataclasses import dataclass
from uuid import UUID, uuid5

from agent_platform.identity.models import IdentityContext

# Stable namespace for converting external demo identifiers into domain UUIDs.
# Replace this mapping strategy with canonical IDs when persistent identity
# and team records are introduced.
IDENTITY_NAMESPACE = UUID("2a6e5e12-59d7-4c2a-9f8d-6e4a2f51d310")


def stable_id(kind: str, value: str) -> UUID:
    if not value.strip():
        raise ValueError(f"{kind} identifier cannot be empty.")

    return uuid5(IDENTITY_NAMESPACE, f"{kind}:{value}")


@dataclass(frozen=True, slots=True)
class TeamAccess:
    team_id: UUID
    permissions: frozenset[str]


@dataclass(frozen=True, slots=True)
class ActorContext:
    """Trusted actor context created from a resolved identity."""

    user_id: UUID
    tenant_id: UUID
    subject: str
    teams: tuple[TeamAccess, ...]

    @classmethod
    def from_identity(cls, identity: IdentityContext) -> "ActorContext":
        if not identity.user_id.strip() or not identity.tenant_id.strip():
            raise ValueError("Identity must contain user and tenant identifiers.")

        teams = tuple(
            TeamAccess(
                team_id=stable_id("team", membership.team_id),
                permissions=frozenset(membership.permissions),
            )
            for membership in identity.memberships
        )

        return cls(
            user_id=stable_id("user", identity.user_id),
            tenant_id=stable_id("tenant", identity.tenant_id),
            subject=identity.subject,
            teams=teams,
        )

    @property
    def team_ids(self) -> frozenset[UUID]:
        return frozenset(team.team_id for team in self.teams)

    def permissions_for(self, team_id: UUID) -> frozenset[str]:
        return next(
            (team.permissions for team in self.teams if team.team_id == team_id),
            frozenset(),
        )
