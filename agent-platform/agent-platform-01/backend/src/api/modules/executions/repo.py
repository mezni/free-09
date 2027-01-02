from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.modules.executions.models import Execution


class ExecutionRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, data: dict):
        execution = Execution(**data)

        self.db.add(execution)
        await self.db.commit()
        await self.db.refresh(execution)

        return execution

    async def get_by_id(self, execution_id: int):
        result = await self.db.execute(
            select(Execution).where(Execution.id == execution_id)
        )
        return result.scalar_one_or_none()

    async def update_status(
        self,
        execution_id: int,
        status: str,
        result_text: str | None = None,
    ):
        execution = await self.get_by_id(execution_id)

        if not execution:
            return None

        execution.status = status

        if result_text is not None:
            execution.result = result_text

        await self.db.commit()
        await self.db.refresh(execution)

        return execution

    async def update_execution(
        self,
        execution_id: int,
        *,
        status: str,
        result_text: str | None = None,
        pause_reason: str | None = None,
        clear_pause_reason: bool = False,
    ):
        execution = await self.get_by_id(execution_id)
        if not execution:
            return None

        execution.status = status
        if result_text is not None:
            execution.result = result_text
        if clear_pause_reason:
            execution.pause_reason = None
        elif pause_reason is not None:
            execution.pause_reason = pause_reason

        await self.db.commit()
        await self.db.refresh(execution)
        return execution
