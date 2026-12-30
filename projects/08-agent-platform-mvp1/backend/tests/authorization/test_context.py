from agent_platform.authorization import ActorContext
from agent_platform.authorization.context import stable_id
from agent_platform.identity.models import IdentityContext, TeamMembership


def test_stable_id_is_deterministic():
    first = stable_id("team", "app")
    second = stable_id("team", "app")

    assert first == second


def test_different_identifier_kinds_produce_different_ids():
    assert stable_id("team", "app") != stable_id("user", "app")


def test_actor_context_maps_identity_and_permissions():
    identity = IdentityContext(
        user_id="user-app-alice",
        subject="alice",
        email="alice@example.test",
        display_name="Alice",
        tenant_id="insurance-demo",
        memberships=(
            TeamMembership(
                teamId="app",
                roles=("team-developer",),
                permissions=("agent:read", "agent:register"),
            ),
        ),
        issuer="https://identity.insurance-demo.local",
        audience="agent-platform",
    )

    actor = ActorContext.from_identity(identity)

    assert actor.user_id == stable_id("user", "user-app-alice")
    assert actor.tenant_id == stable_id("tenant", "insurance-demo")
    assert stable_id("team", "app") in actor.team_ids
    assert "agent:register" in actor.permissions_for(stable_id("team", "app"))
