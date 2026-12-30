from uuid import uuid4

import pytest

from agent_platform.domain.entities import AgentVersion
from agent_platform.domain.exceptions import InvalidAgentVersionError


def test_create_agent_version() -> None:
    version = AgentVersion(
        agent_id=uuid4(),
        version="1.0.0",
        definition_hash="a" * 64,
        created_by=uuid4(),
    )

    assert version.version == "1.0.0"


def test_agent_version_is_immutable() -> None:
    version = AgentVersion(
        agent_id=uuid4(),
        version="1.0.0",
        definition_hash="a" * 64,
        created_by=uuid4(),
    )

    with pytest.raises(AttributeError):
        version.version = "2.0.0"  # type: ignore[misc]


def test_invalid_semantic_version() -> None:
    with pytest.raises(InvalidAgentVersionError):
        AgentVersion(
            agent_id=uuid4(),
            version="invalid",
            definition_hash="a" * 64,
            created_by=uuid4(),
        )
