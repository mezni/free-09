from uuid import uuid4

import pytest

from agent_platform.security.exceptions import IdentityNotProvisionedError
from agent_platform.security.tenant_resolver import IdentityGrant, StaticTenantResolver


def test_resolves_tenant_and_roles_only_for_exact_issuer_subject_pair():
    tenant_id = uuid4()
    resolver = StaticTenantResolver(
        {
            ("https://issuer-a.test", "subject-1"): IdentityGrant(
                tenant_id=tenant_id,
                roles=frozenset({"agent_reader"}),
            )
        }
    )
    identity = resolver.resolve("https://issuer-a.test", "subject-1")
    assert identity.tenant_id == tenant_id
    assert identity.roles == frozenset({"agent_reader"})


def test_does_not_resolve_same_subject_from_another_issuer():
    resolver = StaticTenantResolver(
        {
            ("https://issuer-a.test", "subject-1"): IdentityGrant(
                tenant_id=uuid4(),
                roles=frozenset({"agent_reader"}),
            )
        }
    )
    with pytest.raises(IdentityNotProvisionedError):
        resolver.resolve("https://issuer-b.test", "subject-1")
