from pathlib import Path

import pytest
from agent_platform.identity.local_provider import (
    DisabledIdentityError,
    LocalIdentityProvider,
    UnknownIdentityError,
)

IDENTITY_DIR = (
    Path(__file__).resolve().parents[2] / "environments" / "clients" / "insurance-demo" / "identity"
)


@pytest.fixture
def provider() -> LocalIdentityProvider:
    return LocalIdentityProvider(IDENTITY_DIR)


def test_resolves_application_developer(provider: LocalIdentityProvider) -> None:
    identity = provider.resolve("local|alice")

    assert identity.user_id == "user-app-alice"
    assert identity.tenant_id == "insurance-demo"
    assert identity.teams() == {"app"}
    assert identity.roles_for_team("app") == {"team-developer"}


def test_resolves_bi_analyst(provider: LocalIdentityProvider) -> None:
    identity = provider.resolve("local|charlie")

    assert identity.user_id == "user-bi-charlie"
    assert identity.teams() == {"bi"}
    assert identity.roles_for_team("bi") == {"team-bi-analyst"}


def test_platform_admin_has_both_team_memberships(
    provider: LocalIdentityProvider,
) -> None:
    identity = provider.resolve("local|diana")

    assert identity.teams() == {"app", "bi"}
    assert identity.roles_for_team("app") == {"platform-admin"}
    assert identity.roles_for_team("bi") == {"platform-admin"}


def test_disabled_user_cannot_be_resolved(
    provider: LocalIdentityProvider,
) -> None:
    with pytest.raises(DisabledIdentityError):
        provider.resolve("local|erin")


def test_unknown_subject_is_rejected(
    provider: LocalIdentityProvider,
) -> None:
    with pytest.raises(UnknownIdentityError):
        provider.resolve("local|unknown")


def test_identity_has_oidc_compatible_issuer_and_audience(
    provider: LocalIdentityProvider,
) -> None:
    identity = provider.resolve("local|alice")

    assert identity.subject == "local|alice"
    assert identity.issuer == LocalIdentityProvider.ISSUER
    assert identity.audience == LocalIdentityProvider.AUDIENCE
