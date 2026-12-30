import sys
from typing import Protocol

import anyio
from copilot import CopilotClient
from copilot.session import CopilotSession

from agent_platform.application.runtime.execution_context import (
    ExecutionContext,
)
from agent_platform.application.runtime.execution_engine import (
    EngineResult,
)
from agent_platform.infrastructure.copilot.client_factory import (
    CopilotClientFactory,
)
from agent_platform.infrastructure.copilot.exceptions import (
    CopilotClientError,
    CopilotExecutionError,
)
from agent_platform.infrastructure.copilot.response_parser import (
    extract_assistant_response,
)


class CopilotClientProvider(Protocol):
    def create(self) -> CopilotClient: ...


class CopilotExecutionEngine:
    """
    ExecutionEngine implementation backed by Microsoft Copilot SDK.

    A new client and session are created for each platform execution.
    """

    def __init__(
        self,
        client_factory: CopilotClientProvider | None = None,
        timeout_seconds: float = 120.0,
    ) -> None:
        if timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive.")

        self._client_factory = client_factory or CopilotClientFactory()
        self._timeout_seconds = timeout_seconds

    def execute(self, context: ExecutionContext) -> EngineResult:
        try:
            return anyio.run(self._execute, context)
        except CopilotExecutionError:
            raise
        except Exception as exc:
            raise CopilotClientError("Copilot execution failed.") from exc

    async def _execute(
        self,
        context: ExecutionContext,
    ) -> EngineResult:
        client = self._client_factory.create()
        session: CopilotSession | None = None

        try:
            await client.start()

            session = await client.create_session()

            event = await session.send_and_wait(
                self._build_prompt(context),
                timeout=self._timeout_seconds,
            )

            return EngineResult(
                output=extract_assistant_response(event),
            )

        except CopilotExecutionError:
            raise

        except Exception as exc:
            raise CopilotClientError(
                "Failed to execute task using Copilot SDK."
            ) from exc

        finally:
            # Cleanup must not replace the original execution exception.
            cleanup_errors: list[Exception] = []

            if session is not None:
                try:
                    await session.disconnect()
                except Exception as exc:  # noqa: BLE001
                    cleanup_errors.append(exc)

            try:
                await client.stop()
            except Exception as exc:  # noqa: BLE001
                cleanup_errors.append(exc)

            # If execution itself is already failing, preserve that error.
            if cleanup_errors and sys.exc_info()[0] is None:
                raise CopilotClientError(
                    "Copilot client cleanup failed."
                ) from cleanup_errors[0]

    @staticmethod
    def _build_prompt(context: ExecutionContext) -> str:
        return (
            "You are executing a task within the Agent Platform.\n\n"
            "Platform execution context:\n"
            f"- Execution ID: {context.execution_id}\n"
            f"- Tenant ID: {context.tenant_id}\n"
            f"- Team ID: {context.team_id}\n"
            f"- Agent ID: {context.agent_id}\n"
            f"- Agent Version ID: {context.agent_version_id}\n"
            f"- Requested By: {context.requested_by}\n\n"
            "Task:\n"
            f"{context.task}\n\n"
            "Provide a clear and concise result."
        )
