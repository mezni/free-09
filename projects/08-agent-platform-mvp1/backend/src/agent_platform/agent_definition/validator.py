from agent_platform.agent_definition.models import (
    AgentCapability,
    AgentDefinition,
    ToolPermission,
)


def validate_agent_definition(definition: AgentDefinition) -> list[str]:
    """Return security and consistency warnings for an agent definition."""

    warnings: list[str] = []

    if definition.security.network_access:
        warnings.append("Network access is enabled. Runtime enforcement is required.")

    if definition.security.allow_sensitive_data:
        warnings.append(
            "Sensitive data access is declared. "
            "Additional policy authorization is required."
        )

    for tool in definition.tools:
        if ToolPermission.WRITE in tool.permissions and not tool.requires_approval:
            warnings.append(
                f"Tool '{tool.name}' has write permission without explicit approval."
            )

    if AgentCapability.CODE_GENERATION in definition.capabilities and not any(
        ToolPermission.WRITE in tool.permissions for tool in definition.tools
    ):
        warnings.append(
            "Code generation is declared but no write-capable tool is configured."
        )

    return warnings
