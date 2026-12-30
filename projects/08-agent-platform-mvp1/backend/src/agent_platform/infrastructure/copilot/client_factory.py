from copilot import CopilotClient, RuntimeConnection


class CopilotClientFactory:
    """Creates isolated Copilot SDK clients using spawned CLI runtimes."""

    def __init__(
        self,
        runtime_path: str | None = None,
    ) -> None:
        self._runtime_path = runtime_path

    def create(self) -> CopilotClient:
        runtime = RuntimeConnection.for_spawned_stdio(
            path=self._runtime_path,
        )

        return CopilotClient(
            runtime=runtime,
            mode="empty",
        )
