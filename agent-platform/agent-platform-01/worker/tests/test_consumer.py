"""Tests for the worker connected to the shared local queue and database."""

import asyncio
from unittest.mock import AsyncMock

import pytest
from api.modules.executions.queue import enqueue_execution
from api.modules.executions.repo import ExecutionRepository

from worker import consumer
from worker.consumer import process_execution, start_worker

CONFIG_SNAPSHOT = {
    "instructions": "You are a GitHub repository analyst.",
    "model": "auto",
    "allowed_tools": [],
}


async def _create_execution(
    session_factory, prompt: str = "Say hello", config_snapshot: dict | None = None
):
    async with session_factory() as session:
        return await ExecutionRepository(session).create(
            {
                "agent_id": 1,
                "team_id": 1,
                "prompt": prompt,
                "status": "pending",
                "config_snapshot": (
                    CONFIG_SNAPSHOT if config_snapshot is None else config_snapshot
                ),
            }
        )


async def _get_execution(session_factory, execution_id: int):
    async with session_factory() as session:
        return await ExecutionRepository(session).get_by_id(execution_id)


async def _wait_for_status(session_factory, execution_id: int, status: str):
    """Poll until the worker has persisted the terminal status."""
    loop = asyncio.get_running_loop()
    deadline = loop.time() + 5
    while loop.time() < deadline:
        execution = await _get_execution(session_factory, execution_id)
        if execution.status == status:
            return execution
        await asyncio.sleep(0.01)
    raise AssertionError(f"Execution {execution_id} never reached {status}")


async def test_process_execution_transitions_pending_running_completed(
    worker_db, fake_executor
):
    """The worker sends the full payload and marks running before completed."""
    execution = await _create_execution(worker_db)
    observed_statuses: list[str] = []

    async def fake_execute(payload: dict) -> str:
        assert payload["execution_id"] == execution.id
        current = await _get_execution(worker_db, execution.id)
        observed_statuses.append(current.status)
        return f"Done: {payload['prompt']}"

    fake_executor.execute = AsyncMock(side_effect=fake_execute)

    await process_execution(execution.id, fake_executor)

    assert observed_statuses == ["running"]
    final = await _get_execution(worker_db, execution.id)
    assert final.status == "completed"
    assert final.result == "Done: Say hello"


async def test_process_execution_marks_failed_on_error(worker_db, fake_executor):
    """An executor error is recorded in executions.result with failed status."""
    execution = await _create_execution(worker_db)
    fake_executor.execute = AsyncMock(side_effect=RuntimeError("boom"))

    await process_execution(execution.id, fake_executor)

    final = await _get_execution(worker_db, execution.id)
    assert final.status == "failed"
    assert final.result == "boom"


async def test_process_execution_missing_id_returns_none(worker_db, fake_executor):
    """A deleted or unknown execution id is ignored safely."""
    assert await process_execution(999999, fake_executor) is None
    assert fake_executor.payloads == []


async def test_start_worker_recovers_pending_and_consumes_queue(
    worker_db, monkeypatch, fake_executor
):
    """Pending executions in the DB are recovered and processed once."""
    execution = await _create_execution(worker_db)
    monkeypatch.setattr(consumer, "ExecutionExecutor", lambda: fake_executor)

    task = asyncio.create_task(start_worker())
    try:
        await _wait_for_status(worker_db, execution.id, "completed")
    finally:
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task

    assert fake_executor.start.await_count == 1
    assert fake_executor.stop.await_count == 1
    assert fake_executor.payloads == [
        {
            "execution_id": execution.id,
            "prompt": "Say hello",
            "config_snapshot": CONFIG_SNAPSHOT,
        }
    ]
    final = await _get_execution(worker_db, execution.id)
    assert final.status == "completed"
    assert final.result == "Execution completed"


async def test_start_worker_consumes_already_enqueued_execution(
    worker_db, monkeypatch, fake_executor
):
    """An enqueued execution is consumed and its result persisted."""
    execution = await _create_execution(worker_db)
    async with worker_db() as session:
        claimed = await ExecutionRepository(session).update_status(
            execution.id, "running"
        )
    await enqueue_execution(claimed.id)
    monkeypatch.setattr(consumer, "ExecutionExecutor", lambda: fake_executor)

    task = asyncio.create_task(start_worker())
    try:
        await _wait_for_status(worker_db, execution.id, "completed")
    finally:
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task

    assert len(fake_executor.payloads) == 1
    assert fake_executor.payloads[0]["execution_id"] == execution.id
    final = await _get_execution(worker_db, execution.id)
    assert final.status == "completed"
    assert final.result == "Execution completed"
