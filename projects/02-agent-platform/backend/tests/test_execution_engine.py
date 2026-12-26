from dataclasses import replace
from pathlib import Path
import subprocess

import pytest

from agent_platform.domain.enums import AgentStatus, ExecutionStatus
from agent_platform.execution.engine import AgentExecutionEngine
from agent_platform.registry.registry import AgentRegistry


PROJECT_ROOT = Path(__file__).resolve().parents[2]
AGENT_DIRECTORY = PROJECT_ROOT / "agents" / "code-review-agent"


@pytest.fixture
def published_agent():
    registry = AgentRegistry()
    registry.load_from_directory(AGENT_DIRECTORY)

    agents = registry.list()
    assert agents, f"No agent loaded from {AGENT_DIRECTORY}"

    agent = agents[0]
    return replace(agent, status=AgentStatus.PUBLISHED)


@pytest.fixture
def engine():
    return AgentExecutionEngine(project_root=PROJECT_ROOT)


def assert_execution_succeeded(result):
    if result.status != ExecutionStatus.SUCCEEDED:
        pytest.fail(
            "Agent execution failed unexpectedly.\n"
            f"Status: {result.status}\n"
            f"Error: {result.error_message}\n"
            f"Result: {result.result}"
        )


def test_executes_code_review_agent_successfully(engine, published_agent):
    result = engine.execute(
        agent=published_agent,
        requested_by="test-user",
        input_payload={
            "code": 'API_KEY = "test-secret"\n# TODO: fix this',
            "file_path": "example.py",
            "standards": [
                {
                    "id": "SEC-001",
                    "enabled": True,
                    "severity": "high",
                },
                {
                    "id": "QUAL-001",
                    "enabled": True,
                    "severity": "medium",
                },
            ],
        },
    )

    assert_execution_succeeded(result)

    assert result.result is not None
    assert len(result.result.findings) == 2
    assert result.error_message is None


def test_executes_agent_with_no_findings(engine, published_agent):
    result = engine.execute(
        agent=published_agent,
        requested_by="test-user",
        input_payload={
            "code": ("def calculate_total():\n    return 10\n"),
            "file_path": "clean.py",
        },
    )

    assert_execution_succeeded(result)

    assert result.result is not None
    assert result.result.findings == ()
    assert result.error_message is None


def test_rejects_draft_agent(engine, published_agent):
    draft_agent = replace(
        published_agent,
        status=AgentStatus.DRAFT,
    )

    result = engine.execute(
        agent=draft_agent,
        requested_by="test-user",
        input_payload={"code": "print('hello')"},
    )

    assert result.status == ExecutionStatus.FAILED
    assert result.error_message is not None
    assert "not published" in result.error_message


def test_rejects_missing_entrypoint(engine, published_agent):
    invalid_agent = replace(
        published_agent,
        runtime=replace(
            published_agent.runtime,
            entrypoint="agents/missing-agent/review.py",
        ),
    )

    result = engine.execute(
        agent=invalid_agent,
        requested_by="test-user",
        input_payload={"code": "print('hello')"},
    )

    assert result.status == ExecutionStatus.FAILED
    assert result.error_message is not None
    assert "does not exist" in result.error_message


def test_rejects_entrypoint_outside_agent_directory(
    engine,
    published_agent,
):
    invalid_agent = replace(
        published_agent,
        runtime=replace(
            published_agent.runtime,
            entrypoint="../../outside.py",
        ),
    )

    result = engine.execute(
        agent=invalid_agent,
        requested_by="test-user",
        input_payload={"code": "print('hello')"},
    )

    assert result.status == ExecutionStatus.FAILED
    assert result.error_message is not None
    assert "inside its agent directory" in result.error_message


def test_rejects_unsupported_runtime(engine, published_agent):
    invalid_agent = replace(
        published_agent,
        runtime=replace(
            published_agent.runtime,
            type="node",
        ),
    )

    result = engine.execute(
        agent=invalid_agent,
        requested_by="test-user",
        input_payload={"code": "print('hello')"},
    )

    assert result.status == ExecutionStatus.FAILED
    assert result.error_message is not None
    assert "Unsupported runtime" in result.error_message


def test_handles_process_timeout(published_agent):
    class TimeoutRunner:
        def run(self, **kwargs):
            raise subprocess.TimeoutExpired(
                cmd="review.py",
                timeout=1,
            )

    engine = AgentExecutionEngine(
        project_root=PROJECT_ROOT,
        runner=TimeoutRunner(),
    )

    result = engine.execute(
        agent=published_agent,
        requested_by="test-user",
        input_payload={"code": "print('hello')"},
    )

    assert result.status == ExecutionStatus.FAILED
    assert result.error_message is not None
