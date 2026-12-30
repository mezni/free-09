from agent_platform.agent_definition import (
    AgentCapability,
    AgentDefinition,
    AgentTool,
    ToolPermission,
)
from agent_platform.agent_definition.validator import validate_agent_definition


def test_write_tool_without_approval_generates_warning() -> None:
    definition = AgentDefinition(
        name="Test Agent",
        slug="test-agent",
        description="Test",
        version="1.0.0",
        owner_team="application-engineering",
        capabilities=frozenset({AgentCapability.CODE_GENERATION}),
        tools=(
            AgentTool(
                name="write_file",
                description="Write a file.",
                permissions=frozenset({ToolPermission.WRITE}),
            ),
        ),
    )

    warnings = validate_agent_definition(definition)

    assert any("without explicit approval" in warning for warning in warnings)


def test_network_access_generates_warning() -> None:
    definition = AgentDefinition(
        name="Test Agent",
        slug="test-agent",
        description="Test",
        version="1.0.0",
        owner_team="application-engineering",
        capabilities=frozenset({AgentCapability.CODE_ANALYSIS}),
        security={"network_access": True},
    )

    warnings = validate_agent_definition(definition)

    assert any("Network access is enabled" in warning for warning in warnings)
