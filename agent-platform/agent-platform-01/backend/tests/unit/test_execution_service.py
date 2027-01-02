"""Unit tests for ExecutionService and ExecutionRepository."""

from unittest.mock import AsyncMock, patch

import pytest

from api.modules.executions.models import Execution
from api.modules.executions.queue import complete_execution, dequeue_execution
from api.modules.executions.repo import ExecutionRepository
from api.modules.executions.service import ExecutionService


@pytest.fixture
def mock_repo():
    return AsyncMock(spec=ExecutionRepository)


@pytest.fixture
def service(mock_repo):
    return ExecutionService(mock_repo)


@pytest.mark.asyncio
async def test_create_execution_persists_pending_and_enqueues(
    service, mock_repo, clean_execution_queue
):
    """Creation writes a pending execution and enqueues its id."""
    execution = Execution(
        id=7, agent_id=1, team_id=2, prompt="Summarize", status="pending"
    )
    mock_repo.create.return_value = execution
    config = {"temperature": 0.2}

    with patch(
        "api.modules.executions.service.enqueue_execution", new_callable=AsyncMock
    ) as mock_enqueue:
        result = await service.create_execution(1, 2, "Summarize", config)

    assert result is execution
    mock_repo.create.assert_awaited_once_with(
        {
            "agent_id": 1,
            "team_id": 2,
            "prompt": "Summarize",
            "status": "pending",
            "config_snapshot": config,
            "requested_by": 1,
        }
    )
    mock_enqueue.assert_awaited_once_with(7)


@pytest.mark.asyncio
async def test_create_execution_enqueues_on_shared_queue(
    async_db_session, clean_execution_queue
):
    """The execution id is placed on the shared local queue."""
    service = ExecutionService(ExecutionRepository(async_db_session))

    execution = await service.create_execution(1, 2, "Summarize", {"model": "auto"})

    assert execution.status == "pending"
    assert execution.prompt == "Summarize"
    assert execution.config_snapshot == {"model": "auto"}
    assert await dequeue_execution() == execution.id
    complete_execution()


@pytest.mark.asyncio
async def test_get_execution_delegates_to_repo(service, mock_repo):
    """Fetching by id delegates to the repository."""
    execution = Execution(id=3, agent_id=1, team_id=2, prompt="Hello")
    mock_repo.get_by_id.return_value = execution

    assert await service.get_execution(3) is execution
    mock_repo.get_by_id.assert_awaited_once_with(3)


@pytest.mark.asyncio
async def test_get_execution_returns_none_when_missing(service, mock_repo):
    """An unknown execution id returns None."""
    mock_repo.get_by_id.return_value = None

    assert await service.get_execution(999) is None


@pytest.mark.asyncio
async def test_status_transition_pending_running_completed(
    async_db_session, clean_execution_queue
):
    """An execution moves from pending to running to completed with its result."""
    service = ExecutionService(ExecutionRepository(async_db_session))
    execution = await service.create_execution(1, 2, "Summarize", {})

    assert execution.status == "pending"
    assert execution.result is None

    running = await ExecutionRepository(async_db_session).update_status(
        execution.id, "running"
    )
    assert running.status == "running"
    assert running.result is None

    completed = await ExecutionRepository(async_db_session).update_status(
        execution.id, "completed", "Summary ready"
    )
    assert completed.status == "completed"
    assert completed.result == "Summary ready"


@pytest.mark.asyncio
async def test_failed_status_records_error_result(
    async_db_session, clean_execution_queue
):
    """Errors are persisted as a failed status with the error message."""
    service = ExecutionService(ExecutionRepository(async_db_session))
    execution = await service.create_execution(1, 2, "Summarize", {})

    failed = await ExecutionRepository(async_db_session).update_status(
        execution.id, "failed", "Executor crashed"
    )

    assert failed.status == "failed"
    assert failed.result == "Executor crashed"


@pytest.mark.asyncio
async def test_update_status_unknown_execution_returns_none(async_db_session):
    """Updating a non-existent execution does not raise."""
    assert (
        await ExecutionRepository(async_db_session).update_status(
            999999, "failed", "missing"
        )
        is None
    )


@pytest.mark.asyncio
async def test_executions_remain_scoped_to_their_team(
    async_db_session, clean_execution_queue
):
    """Updating one team's execution never changes another team's execution."""
    service = ExecutionService(ExecutionRepository(async_db_session))
    repo = ExecutionRepository(async_db_session)
    first = await service.create_execution(1, 10, "Team A prompt", {})
    second = await service.create_execution(1, 20, "Team B prompt", {})

    await repo.update_status(first.id, "completed", "Team A result")

    assert (await service.get_execution(first.id)).team_id == 10
    assert (await service.get_execution(first.id)).status == "completed"
    assert (await service.get_execution(second.id)).team_id == 20
    assert (await service.get_execution(second.id)).status == "pending"
