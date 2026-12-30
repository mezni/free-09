from types import SimpleNamespace

import pytest

from agent_platform.authorization import ActorContext
from agent_platform.identity.local_provider import (
    DisabledIdentityError,
    UnknownIdentityError,
)
from agent_platform.identity.models import IdentityContext, TeamMembership
from agent_platform.identity.service import IdentityService
from agent_platform.infrastructure.mcp import actor_resolver as resolver_module
from agent_platform.infrastructure.mcp.actor_resolver import (
    DevelopmentActorResolver,
    McpAuthenticationError,
    VerifiedTokenActorResolver,
)


class FakeIdentityProvider:
    def __init__(self, error=None):
        self.error = error

    def resolve(self, subject: str) -> IdentityContext:
        if self.error:
            raise self.error

        return IdentityContext(
            user_id="user-app-alice",
            subject=subject,
            email="alice@example.test",
            display_name="Alice",
            tenant_id="insurance-demo",
            memberships=(
                TeamMembership(
                    teamId="app",
                    roles=("team-developer",),
                    permissions=("agent:read", "execution:create"),
                ),
            ),
            issuer="https://identity.insurance-demo.local",
            audience="agent-platform",
        )


def make_identity_service(error=None) -> IdentityService:
    return IdentityService(FakeIdentityProvider(error=error))


def test_development_resolver_creates_actor_from_trusted_subject():
    resolver = DevelopmentActorResolver(
        identity_service=make_identity_service(),
        subject="local|alice",
        environment="development",
    )

    actor = resolver(None)

    assert isinstance(actor, ActorContext)
    assert actor.subject == "local|alice"
    assert len(actor.team_ids) == 1


def test_development_resolver_rejects_non_development_environment():
    with pytest.raises(ValueError, match="only be used in development"):
        DevelopmentActorResolver(
            identity_service=make_identity_service(),
            subject="local|alice",
            environment="production",
        )


def test_development_resolver_rejects_empty_subject():
    with pytest.raises(ValueError, match="subject is required"):
        DevelopmentActorResolver(
            identity_service=make_identity_service(),
            subject=" ",
            environment="development",
        )


@pytest.mark.parametrize(
    "error",
    [
        UnknownIdentityError("unknown"),
        DisabledIdentityError("disabled"),
    ],
)
def test_development_resolver_rejects_unknown_or_disabled_identity(error):
    resolver = DevelopmentActorResolver(
        identity_service=make_identity_service(error),
        subject="local|alice",
        environment="development",
    )

    with pytest.raises(McpAuthenticationError):
        resolver(None)


def test_verified_token_resolver_uses_verified_subject(monkeypatch):
    monkeypatch.setattr(
        resolver_module,
        "get_access_token",
        lambda: SimpleNamespace(subject="local|alice"),
    )

    resolver = VerifiedTokenActorResolver(make_identity_service())

    actor = resolver(None)

    assert actor.subject == "local|alice"
    assert len(actor.team_ids) == 1


def test_verified_token_resolver_rejects_missing_token(monkeypatch):
    monkeypatch.setattr(
        resolver_module,
        "get_access_token",
        lambda: None,
    )

    resolver = VerifiedTokenActorResolver(make_identity_service())

    with pytest.raises(McpAuthenticationError, match="authenticated MCP request"):
        resolver(None)


def test_verified_token_resolver_rejects_token_without_subject(monkeypatch):
    monkeypatch.setattr(
        resolver_module,
        "get_access_token",
        lambda: SimpleNamespace(subject=None),
    )

    resolver = VerifiedTokenActorResolver(make_identity_service())

    with pytest.raises(McpAuthenticationError, match="no user subject"):
        resolver(None)


@pytest.mark.parametrize(
    "error",
    [
        UnknownIdentityError("unknown"),
        DisabledIdentityError("disabled"),
    ],
)
def test_verified_token_resolver_rejects_unmapped_identity(monkeypatch, error):
    monkeypatch.setattr(
        resolver_module,
        "get_access_token",
        lambda: SimpleNamespace(subject="local|alice"),
    )

    resolver = VerifiedTokenActorResolver(make_identity_service(error))

    with pytest.raises(McpAuthenticationError):
        resolver(None)
