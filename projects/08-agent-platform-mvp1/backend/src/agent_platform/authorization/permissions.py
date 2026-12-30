from agent_platform.authorization.context import ActorContext
from agent_platform.authorization.enums import Permission


def has_permission(
    actor: ActorContext,
    permission: Permission,
    team_id,
) -> bool:
    return permission.value in actor.permissions_for(team_id)
