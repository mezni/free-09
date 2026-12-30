from uuid import uuid4

import pytest

from agent_platform.authorization import (
    AccessDeniedError,
    ActorContext,
    AuthorizationService,
    Permission,
    TeamAccess,
)


def test_member_with_permission_is_authorized():
    team_id = uuid4()
    actor = ActorContext(
        user_id=uuid4(),
        tenant_id=uuid4(),
        subject="alice",
        teams=(
            TeamAccess(
                team_id,
                frozenset({Permission.AGENT_REGISTER.value}),
            ),
        ),
    )

    AuthorizationService().require(
        actor,
        Permission.AGENT_REGISTER,
        team_id,
    )


def test_non_member_is_denied():
    actor = ActorContext(
        user_id=uuid4(),
        tenant_id=uuid4(),
        subject="alice",
        teams=(),
    )

    with pytest.raises(AccessDeniedError):
        AuthorizationService().require(
            actor,
            Permission.AGENT_READ,
            uuid4(),
        )


def test_member_without_permission_is_denied():
    team_id = uuid4()
    actor = ActorContext(
        user_id=uuid4(),
        tenant_id=uuid4(),
        subject="charlie",
        teams=(TeamAccess(team_id, frozenset()),),
    )

    with pytest.raises(AccessDeniedError):
        AuthorizationService().require(
            actor,
            Permission.AGENT_REGISTER,
            team_id,
        )


def test_permissions_are_team_scoped():
    app_team = uuid4()
    bi_team = uuid4()

    actor = ActorContext(
        user_id=uuid4(),
        tenant_id=uuid4(),
        subject="alice",
        teams=(
            TeamAccess(
                app_team,
                frozenset({Permission.AGENT_REGISTER.value}),
            ),
            TeamAccess(
                bi_team,
                frozenset({Permission.AGENT_READ.value}),
            ),
        ),
    )

    authorization = AuthorizationService()

    authorization.require(actor, Permission.AGENT_REGISTER, app_team)

    with pytest.raises(AccessDeniedError):
        authorization.require(actor, Permission.AGENT_REGISTER, bi_team)
