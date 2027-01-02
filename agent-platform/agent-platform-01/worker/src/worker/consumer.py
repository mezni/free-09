"""Consume executions from the shared local queue and persist their result.

Note (P7): ``api.modules.executions.queue.execution_queue`` is an in-memory
``asyncio.Queue``. For this demo the worker must run in the same process and
event loop as the API (or the queue must be replaced by an IPC broker such as
Redis/Postgres) before starting the worker as a separate process.
"""

from api.modules.executions.queue import complete_execution, dequeue_execution

from worker import adapter
from worker.executor import ExecutionExecutor


def build_execution_payload(execution) -> dict:
    """Build the SDK-facing execution contract from the database row."""
    return {
        "execution_id": execution.id,
        "prompt": execution.prompt,
        "config_snapshot": execution.config_snapshot,
    }


async def process_execution(
    execution_id: int, executor: ExecutionExecutor | None = None
):
    """Claim an execution, run it, and persist completed/failed into executions.result."""
    execution = await adapter.mark_running(execution_id)
    if execution is None:
        return None

    try:
        runner = executor or ExecutionExecutor()
        result = await runner.execute(build_execution_payload(execution))
    except Exception as exc:  # noqa: BLE001 - persist any execution failure in the DB
        return await adapter.mark_failed(execution_id, str(exc))

    return await adapter.mark_completed(execution_id, result)


async def start_worker(executor: ExecutionExecutor | None = None):
    """Recover pending executions and consume the shared local queue."""
    await adapter.recover_pending_executions()

    runner = executor or ExecutionExecutor()
    await runner.start()
    try:
        while True:
            execution_id = await dequeue_execution()
            try:
                await process_execution(execution_id, runner)
            finally:
                complete_execution()
    finally:
        await runner.stop()
