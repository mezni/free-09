"""Execute a queued execution payload through the Copilot SDK."""

from copilot import BUILTIN_TOOLS_ISOLATED

from worker.agents.copilot_agent import CopilotAgent

_SAFE_TOOLS = {f"builtin:{name}" for name in BUILTIN_TOOLS_ISOLATED}


def validate_allowed_tools(allowed_tools) -> list[str]:
    """Only session-isolated built-in tools can be enabled; everything else fails."""
    if allowed_tools is None:
        return []
    if not isinstance(allowed_tools, list):
        raise TypeError("config_snapshot.allowed_tools must be a list")

    for tool in allowed_tools:
        if tool not in _SAFE_TOOLS:
            raise ValueError(f"Tool is not permitted in the worker sandbox: {tool}")

    return list(allowed_tools)


class ExecutionExecutor:
    def __init__(self, agent: CopilotAgent | None = None):
        self.agent = agent or CopilotAgent()

    async def start(self):
        await self.agent.start()

    async def execute(self, execution: dict) -> str:
        config = execution["config_snapshot"]
        instructions = config["instructions"]

        return await self.agent.execute(
            prompt=execution["prompt"],
            instructions=instructions,
            model=config.get("model", "auto"),
            allowed_tools=validate_allowed_tools(config.get("allowed_tools")),
        )

    async def stop(self):
        await self.agent.stop()
