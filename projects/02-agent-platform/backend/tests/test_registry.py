from pathlib import Path

import pytest
from agent_platform.domain import AgentStatus
from agent_platform.registry import (
    AgentDefinitionLoader,
    AgentNotFoundError,
    AgentRegistry,
    DuplicateAgentError,
    InvalidAgentManifestError,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
AGENT_DIRECTORY = PROJECT_ROOT / "agents"


def test_load_code_review_manifest() -> None:
    loader = AgentDefinitionLoader()

    agent = loader.load(AGENT_DIRECTORY / "code-review-agent" / "agent.yaml")

    assert agent.name == "code-review-agent"
    assert agent.version == "1.0.0"
    assert agent.runtime.type == "python"
    assert agent.runtime.entrypoint == "review.py"
    assert agent.has_capability("code-review")
    assert agent.requests_permission("source", "read")
    assert agent.execution.timeout_seconds == 30
    assert agent.status == AgentStatus.DRAFT


def test_registry_loads_directory() -> None:
    registry = AgentRegistry()

    count = registry.load_from_directory(AGENT_DIRECTORY)

    assert count == 1
    assert len(registry.list()) == 1


def test_registry_retrieves_agent() -> None:
    registry = AgentRegistry()
    registry.load_from_directory(AGENT_DIRECTORY)

    agent = registry.get("code-review-agent", "1.0.0")

    assert agent.name == "code-review-agent"


def test_registry_retrieves_latest_version() -> None:
    registry = AgentRegistry()
    registry.load_from_directory(AGENT_DIRECTORY)

    agent = registry.get("code-review-agent")

    assert agent.version == "1.0.0"


def test_registry_filters_by_capability() -> None:
    registry = AgentRegistry()
    registry.load_from_directory(AGENT_DIRECTORY)

    agents = registry.list(capability="code-review")

    assert len(agents) == 1


def test_registry_filters_by_status() -> None:
    registry = AgentRegistry()
    registry.load_from_directory(AGENT_DIRECTORY)

    agents = registry.list(status=AgentStatus.PUBLISHED)

    assert agents == ()


def test_duplicate_agent_is_rejected() -> None:
    registry = AgentRegistry()
    registry.load_from_directory(AGENT_DIRECTORY)

    agent = registry.get("code-review-agent", "1.0.0")

    with pytest.raises(DuplicateAgentError):
        registry.register(agent)


def test_missing_agent_is_rejected() -> None:
    registry = AgentRegistry()

    with pytest.raises(AgentNotFoundError):
        registry.get("unknown-agent")


def test_invalid_api_version_is_rejected() -> None:
    loader = AgentDefinitionLoader()

    with pytest.raises(InvalidAgentManifestError):
        loader.from_dict(
            {
                "apiVersion": "unknown/v1",
                "kind": "Agent",
                "metadata": {},
                "spec": {},
            }
        )


def test_invalid_timeout_is_rejected(tmp_path: Path) -> None:
    manifest = tmp_path / "agent.yaml"

    manifest.write_text(
        """
apiVersion: platform.company.io/v1
kind: Agent
metadata:
  name: test-agent
  version: "1.0.0"
  description: Test agent
  owner: test-team
spec:
  runtime:
    type: python
    version: "3.12"
    entrypoint: main.py
  capabilities:
    - name: test
  permissions:
    requested: []
  execution:
    timeout_seconds: 999
""",
        encoding="utf-8",
    )

    with pytest.raises(InvalidAgentManifestError):
        AgentDefinitionLoader().load(manifest)


def test_missing_agent_directory_is_rejected() -> None:
    registry = AgentRegistry()

    with pytest.raises(FileNotFoundError):
        registry.load_from_directory(Path("/nonexistent/agents"))
