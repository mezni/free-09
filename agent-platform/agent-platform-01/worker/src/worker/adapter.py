"""Local adapter connecting the worker to the backend's shared queue and database.

The API and the worker import the same ``api.modules.executions.queue`` instance
and ``api.core.database.SessionLocal``. Running both in the same process/event
loop gives a shared local queue and a shared SQLite database for the demo.
"""

from api.core.database import SessionLocal
from api.modules.executions.models import Execution
from api.modules.executions.queue import enqueue_execution
from api.modules.executions.repo import ExecutionRepository
from sqlalchemy import select


async def recover_pending_executions() -> int:
    """Re-enqueue executions left pending in the database (e.g. after restart)."""
    async with SessionLocal() as session:
        pending_ids = (
            (
                await session.execute(
                    select(Execution.id).where(Execution.status == "pending")
                )
            )
            .scalars()
            .all()
        )

    for execution_id in pending_ids:
        await enqueue_execution(execution_id)

    return len(pending_ids)


async def mark_running(execution_id: int) -> Execution | None:
    async with SessionLocal() as session:
        return await ExecutionRepository(session).update_status(execution_id, "running")


async def mark_completed(execution_id: int, result_text: str) -> Execution | None:
    async with SessionLocal() as session:
        return await ExecutionRepository(session).update_status(
            execution_id, "completed", result_text
        )


async def mark_failed(execution_id: int, error_message: str) -> Execution | None:
    async with SessionLocal() as session:
        return await ExecutionRepository(session).update_status(
            execution_id, "failed", error_message
        )
