from api.modules.executions.queue import enqueue_execution
from api.modules.executions.repo import ExecutionRepository


class ExecutionService:
    def __init__(self, repo: ExecutionRepository):
        self.repo = repo

    async def create_execution(
        self,
        agent_id: int,
        team_id: int,
        prompt: str,
        config_snapshot: dict,
        requested_by: int = 1,
    ):
        execution = await self.repo.create(
            {
                "agent_id": agent_id,
                "team_id": team_id,
                "prompt": prompt,
                "status": "pending",
                "config_snapshot": config_snapshot,
                "requested_by": requested_by,
            }
        )

        await enqueue_execution(execution.id)

        return execution

    async def get_execution(self, execution_id: int):
        return await self.repo.get_by_id(execution_id)

    async def pause(self, execution_id: int, reason: str = "approval_required"):
        """Pause an execution awaiting an external decision (non-blocking)."""
        return await self.repo.update_execution(
            execution_id,
            status="waiting_approval",
            pause_reason=reason,
        )

    async def resume(self, execution_id: int):
        """Re-enqueue a paused execution once its approval has been granted."""
        execution = await self.repo.update_execution(
            execution_id,
            status="pending",
            clear_pause_reason=True,
        )
        if execution is not None:
            await enqueue_execution(execution.id)
        return execution
