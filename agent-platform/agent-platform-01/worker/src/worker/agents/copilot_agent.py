"""Copilot SDK integration in empty mode (no coding-agent tools enabled)."""

import tempfile
from pathlib import Path

from copilot import CopilotClient
from copilot.generated.rpc import PermissionDecisionReject

DEFAULT_BASE_DIRECTORY = Path(tempfile.gettempdir()) / "agent-platform-worker"


def deny_permission_request(request, invocation):
    """Reject all tool permission requests; permissions stay in the Gateway."""
    return PermissionDecisionReject(
        feedback="Permissions are managed by the Gateway, not the worker"
    )


class CopilotAgent:
    def __init__(self, base_directory: str | Path = DEFAULT_BASE_DIRECTORY):
        base_dir = Path(base_directory)
        base_dir.mkdir(parents=True, exist_ok=True)
        # mode="empty" disables coding-agent tools automatically; the SDK also
        # requires explicit per-tenant storage and an explicit available_tools list.
        self.client = CopilotClient(mode="empty", base_directory=str(base_dir))

    async def start(self):
        await self.client.start()

    async def execute(
        self,
        prompt: str,
        instructions: str,
        model: str = "auto",
        allowed_tools: list[str] | None = None,
    ) -> str:
        session = await self.client.create_session(
            model=model,
            system_message={"content": instructions},
            available_tools=list(allowed_tools or []),
            on_permission_request=deny_permission_request,
        )

        try:
            response = await session.send_and_wait(prompt)

            if not response or not response.data or not response.data.content:
                raise RuntimeError("Empty Copilot response")

            return response.data.content

        finally:
            await session.disconnect()

    async def stop(self):
        await self.client.stop()
