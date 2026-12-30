from pydantic import BaseModel, ConfigDict, Field


class IdentityUser(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    subject: str
    email: str
    display_name: str = Field(alias="displayName")
    enabled: bool


class IdentityRole(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    display_name: str = Field(alias="displayName")
    description: str
    permissions: tuple[str, ...]


class TeamMembership(BaseModel):
    model_config = ConfigDict(frozen=True)

    team_id: str = Field(alias="teamId")
    roles: tuple[str, ...]
    permissions: tuple[str, ...] = ()


class IdentityContext(BaseModel):
    """Provider-neutral identity context consumed by the platform."""

    model_config = ConfigDict(frozen=True)

    user_id: str
    subject: str
    email: str
    display_name: str
    tenant_id: str
    memberships: tuple[TeamMembership, ...]

    issuer: str
    audience: str

    def teams(self) -> frozenset[str]:
        return frozenset(membership.team_id for membership in self.memberships)

    def roles_for_team(self, team_id: str) -> frozenset[str]:
        return frozenset(
            role
            for membership in self.memberships
            if membership.team_id == team_id
            for role in membership.roles
        )

    def permissions_for_team(self, team_id: str) -> frozenset[str]:
        return frozenset(
            permission
            for membership in self.memberships
            if membership.team_id == team_id
            for permission in membership.permissions
        )


class UserRecord(BaseModel):
    """Internal user record loaded by an identity provider."""

    model_config = ConfigDict(frozen=True)

    id: str
    subject: str
    email: str
    display_name: str
    enabled: bool


class MembershipRecord(BaseModel):
    model_config = ConfigDict(frozen=True)

    user_id: str
    team_id: str
    roles: tuple[str, ...]


class IdentityClaims(BaseModel):
    """OIDC-shaped claims produced by a trusted identity adapter."""

    model_config = ConfigDict(frozen=True)

    sub: str
    iss: str
    aud: str
    email: str
    name: str
