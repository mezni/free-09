from uuid import UUID

from agent_platform.authorization.context import ActorContext
from agent_platform.authorization.enums import Permission
from agent_platform.authorization.exceptions import AccessDeniedError
from agent_platform.authorization.permissions import has_permission


class AuthorizationService:
    """Enforces team-scoped permissions. Denies access by default."""

    def require_team_membership(
        self,
        actor: ActorContext,
        team_id: UUID,
    ) -> None:
        if team_id not in actor.team_ids:
            raise AccessDeniedError("Actor is not a member of this team.")

    def require(
        self,
        actor: ActorContext,
        permission: Permission,
        team_id: UUID,
    ) -> None:
        self.require_team_membership(actor, team_id)

        if not has_permission(actor, permission, team_id):
            raise AccessDeniedError(
                f"Missing permission '{permission.value}' for team '{team_id}'."
            )
