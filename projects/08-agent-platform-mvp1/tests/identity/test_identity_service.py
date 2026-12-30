from unittest.mock import Mock

import pytest
from agent_platform.identity.models import IdentityContext
from agent_platform.identity.service import IdentityService


def test_service_delegates_identity_resolution() -> None:
    expected = IdentityContext(
        user_id="user-app-alice",
        subject="local|alice",
        email="alice@insurance-demo.local",
        display_name="Alice Martin",
        tenant_id="insurance-demo",
        memberships=(),
        issuer="https://identity.insurance-demo.local",
        audience="agent-platform",
    )

    provider = Mock()
    provider.resolve.return_value = expected

    service = IdentityService(provider)

    result = service.resolve_identity("local|alice")

    assert result == expected
    provider.resolve.assert_called_once_with("local|alice")


def test_service_rejects_empty_subject() -> None:
    provider = Mock()
    service = IdentityService(provider)

    with pytest.raises(ValueError, match="must not be empty"):
        service.resolve_identity(" ")

    provider.resolve.assert_not_called()
