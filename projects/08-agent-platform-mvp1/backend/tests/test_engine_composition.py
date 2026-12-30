from agent_platform.config import Settings
from agent_platform.infrastructure.copilot.execution_engine import (
    CopilotExecutionEngine,
)
from agent_platform.infrastructure.runtime.deterministic_engine import (
    DeterministicExecutionEngine,
)
from agent_platform.main import create_app


def test_application_uses_deterministic_engine_by_default():
    app = create_app(Settings(environment="test"))

    assert isinstance(
        app.state.execution_engine,
        DeterministicExecutionEngine,
    )


def test_application_can_use_copilot_engine():
    settings = Settings(
        environment="test",
        PLATFORM_EXECUTION_ENGINE="copilot",
        PLATFORM_COPILOT_TIMEOUT_SECONDS=90,
    )

    app = create_app(settings)

    assert isinstance(
        app.state.execution_engine,
        CopilotExecutionEngine,
    )
    assert app.state.execution_engine._timeout_seconds == 90
