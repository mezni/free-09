"""Shared authorization gate used by both the API e2e flow and the Worker.

No GitHub tool is ever invoked without passing through ``PolicyGuard.run``.
An ``APPROVAL`` decision pauses the execution instead of blocking the worker.
"""

from collections.abc import Awaitable, Callable
from datetime import UTC, datetime

from api.modules.approvals.models import ApprovalStatus
from api.modules.approvals.service import ApprovalService, _as_utc
from api.modules.executions.service import ExecutionService
from api.modules.policies.models import PolicyDecision
from api.modules.policies.service import PolicyService

ToolRunner = Callable[[str, dict], Awaitable[str]]


class PolicyGuard:
    def __init__(
        self,
        policy_service: PolicyService,
        approval_service: ApprovalService,
        execution_service: ExecutionService,
    ):
        self.policy_service = policy_service
        self.approval_service = approval_service
        self.execution_service = execution_service

    async def run(
        self,
        *,
        execution_id: int,
        team_id: int,
        agent_id: int,
        requested_by: int,
        tool_name: str,
        arguments: dict,
        execute_tool: ToolRunner,
        rules: list[dict] | None = None,
    ) -> str | None:
        """Return the tool result, or None when paused awaiting human approval."""
        effective_rules = (
            rules
            if rules is not None
            else await self.policy_service.get_rules(team_id, agent_id)
        )
        decision = self.policy_service.evaluate(tool_name, effective_rules)

        if decision == PolicyDecision.DENY:
            raise PermissionError("Action denied by policy")

        if decision == PolicyDecision.APPROVAL:
            return await self._handle_approval(
                execution_id=execution_id,
                team_id=team_id,
                requested_by=requested_by,
                tool_name=tool_name,
                arguments=arguments,
                execute_tool=execute_tool,
                rules=effective_rules,
            )

        return await execute_tool(tool_name, arguments)

    async def _handle_approval(
        self,
        *,
        execution_id: int,
        team_id: int,
        requested_by: int,
        tool_name: str,
        arguments: dict,
        execute_tool: ToolRunner,
        rules: list[dict],
    ) -> str | None:
        approval = await self.approval_service.get_for_execution(
            execution_id, tool_name
        )
        is_expired = approval is not None and _as_utc(
            approval.expires_at
        ) <= datetime.now(UTC)

        if approval is None or is_expired:
            await self.execution_service.pause(execution_id, reason="approval_required")
            await self.approval_service.request_approval(
                execution_id=execution_id,
                tool_name=tool_name,
                arguments=arguments,
                user_id=requested_by,
                team_id=team_id,
            )
            return None

        if approval.status == ApprovalStatus.PENDING:
            await self.execution_service.pause(execution_id, reason="approval_required")
            return None

        if approval.status == ApprovalStatus.REJECTED:
            raise PermissionError("Action rejected by reviewer")

        if approval.status != ApprovalStatus.APPROVED:
            raise PermissionError("Approval is no longer valid")

        # Resume path: re-verify the policy, the execution state, and exact arguments.
        if self.policy_service.evaluate(tool_name, rules) != PolicyDecision.APPROVAL:
            raise PermissionError("Action denied by policy")
        execution = await self.execution_service.get_execution(execution_id)
        if execution is None or execution.status != "pending":
            raise PermissionError("Execution is not awaiting a resumed approval")
        if not await self.approval_service.verify_approved_arguments(
            approval, arguments
        ):
            raise PermissionError("Approved arguments were modified")

        return await execute_tool(tool_name, arguments)
