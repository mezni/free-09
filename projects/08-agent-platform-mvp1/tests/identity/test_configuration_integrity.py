import shutil
from pathlib import Path

import pytest
import yaml
from agent_platform.identity.local_provider import (
    IdentityConfigurationError,
    LocalIdentityProvider,
)

SOURCE_DIR = (
    Path(__file__).resolve().parents[2] / "environments" / "clients" / "insurance-demo" / "identity"
)


@pytest.fixture
def identity_dir(tmp_path: Path) -> Path:
    destination = tmp_path / "identity"
    shutil.copytree(SOURCE_DIR, destination)

    # The provider expects the sibling teams directory.
    shutil.copytree(
        SOURCE_DIR.parent / "teams",
        tmp_path / "teams",
    )

    return destination


def update_yaml(path: Path, update) -> None:
    document = yaml.safe_load(path.read_text(encoding="utf-8"))
    update(document)
    path.write_text(
        yaml.safe_dump(document, sort_keys=False),
        encoding="utf-8",
    )


def test_rejects_tenant_mismatch(identity_dir: Path) -> None:
    roles_file = identity_dir / "roles.yaml"

    update_yaml(
        roles_file,
        lambda document: document["metadata"].update({"tenantId": "another-tenant"}),
    )

    with pytest.raises(IdentityConfigurationError, match="Tenant mismatch"):
        LocalIdentityProvider(identity_dir)


def test_rejects_unknown_team_membership(identity_dir: Path) -> None:
    memberships_file = identity_dir / "memberships.yaml"

    update_yaml(
        memberships_file,
        lambda document: document["memberships"][0].update({"teamId": "unknown-team"}),
    )

    with pytest.raises(
        IdentityConfigurationError,
        match="unknown team",
    ):
        LocalIdentityProvider(identity_dir)


def test_rejects_unknown_role(identity_dir: Path) -> None:
    memberships_file = identity_dir / "memberships.yaml"

    update_yaml(
        memberships_file,
        lambda document: document["memberships"][0].update({"roles": ["unknown-role"]}),
    )

    with pytest.raises(
        IdentityConfigurationError,
        match="unknown role",
    ):
        LocalIdentityProvider(identity_dir)
