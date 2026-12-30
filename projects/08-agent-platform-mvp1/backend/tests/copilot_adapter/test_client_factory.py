from unittest.mock import MagicMock, patch

from agent_platform.infrastructure.copilot.client_factory import (
    CopilotClientFactory,
)


def test_factory_creates_client_with_spawned_runtime():
    runtime = MagicMock()
    client = MagicMock()

    with (
        patch(
            "agent_platform.infrastructure.copilot.client_factory."
            "RuntimeConnection.for_spawned_stdio",
            return_value=runtime,
        ) as runtime_factory,
        patch(
            "agent_platform.infrastructure.copilot.client_factory.CopilotClient",
            return_value=client,
        ) as client_constructor,
    ):
        factory = CopilotClientFactory(
            runtime_path="/usr/local/bin/copilot",
        )

        result = factory.create()

    assert result is client

    runtime_factory.assert_called_once_with(
        path="/usr/local/bin/copilot",
    )
    client_constructor.assert_called_once_with(
        runtime=runtime,
        mode="empty",
    )


def test_factory_uses_default_runtime_path():
    runtime = MagicMock()

    with (
        patch(
            "agent_platform.infrastructure.copilot.client_factory."
            "RuntimeConnection.for_spawned_stdio",
            return_value=runtime,
        ) as runtime_factory,
        patch(
            "agent_platform.infrastructure.copilot.client_factory.CopilotClient",
        ),
    ):
        CopilotClientFactory().create()

    runtime_factory.assert_called_once_with(path=None)
