"""Approval lifecycle with transactional decisions and reviewer authorization."""

import hashlib
import json
from datetime import UTC, datetime, timedelta

from api.modules.approvals.models import (
    DEFAULT_APPROVAL_TTL,
    Approval,
    ApprovalStatus,
)
from api.modules.approvals.repo import ApprovalRepository
from api.modules.executions.repo import ExecutionRepository
from api.modules.executions.service import ExecutionService
from api.modules.teams.repo import TeamRepository

REVIEWER_ROLES = frozenset({"owner", "reviewer"})


class ApprovalError(Exception):
    """Base error for invalid approval decisions."""


class ApprovalAlreadyProcessed(ApprovalError):
    """A decision was already recorded for this approval."""


class ApprovalExpired(ApprovalError):
    """The approval window has closed."""


def _as_utc(value: datetime) -> datetime:
    """SQLite returns naive datetimes; normalize to UTC-aware for comparisons."""
    return value if value.tzinfo is not None else value.replace(tzinfo=UTC)


def hash_arguments(arguments: dict) -> str:
    """Stable digest of the exact arguments that were presented for approval."""
    canonical = json.dumps(
        arguments, sort_keys=True, separators=(",", ":"), default=str
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class ApprovalService:
    def __init__(
        self,
        repo: ApprovalRepository,
        team_repo: TeamRepository | None = None,
        execution_service: ExecutionService | None = None,
    ):
        self.repo = repo
        self.team_repo = team_repo or TeamRepository(repo.db)
        self.execution_service = execution_service or ExecutionService(
            ExecutionRepository(repo.db)
        )

    async def request_approval(
        self,
        *,
        execution_id: int,
        tool_name: str,
        arguments: dict,
        user_id: int,
        team_id: int,
        expires_in: timedelta = DEFAULT_APPROVAL_TTL,
    ) -> Approval:
        """Create a pending approval bound to the execution, team and arguments."""
        now = datetime.now(UTC)
        existing = await self.repo.get_for_execution(execution_id, tool_name)
        if (
            existing
            and existing.status == ApprovalStatus.PENDING
            and _as_utc(existing.expires_at) > now
        ):
            return existing

        approval = Approval(
            execution_id=execution_id,
            team_id=team_id,
            tool_name=tool_name,
            arguments=dict(arguments),
            arguments_hash=hash_arguments(arguments),
            requested_by=user_id,
            status=ApprovalStatus.PENDING,
            created_at=now,
            expires_at=now + expires_in,
        )
        return await self.repo.create(approval)

    async def get_approval(self, approval_id: int) -> Approval | None:
        return await self.repo.get_by_id(approval_id)

    async def list_approvals(self, user_id: int) -> list[Approval]:
        return await self.repo.list_for_user(user_id)

    async def get_for_execution(
        self, execution_id: int, tool_name: str | None = None
    ) -> Approval | None:
        return await self.repo.get_for_execution(execution_id, tool_name)

    async def authorize_viewer(self, approval: Approval, user_id: int) -> None:
        """Any member of the approval's team may view the request."""
        membership = await self.team_repo.is_member(approval.team_id, user_id)
        if not membership:
            raise PermissionError("User is not a member of this team")

    async def authorize_reviewer(self, approval: Approval, reviewer_id: int) -> None:
        """Reviewer must belong to the approval's team with an authorized role."""
        membership = await self.team_repo.is_member(approval.team_id, reviewer_id)
        if not membership or membership.role not in REVIEWER_ROLES:
            raise PermissionError("Reviewer is not authorized for this team")

    async def approve(self, approval: Approval | int, reviewer_id: int) -> Approval:
        """Atomically approve and re-enqueue the paused execution."""
        record = await self._resolve(approval)
        await self.authorize_reviewer(record, reviewer_id)

        if record.status != ApprovalStatus.PENDING:
            raise ApprovalAlreadyProcessed("Approval already processed")
        if _as_utc(record.expires_at) <= datetime.now(UTC):
            raise ApprovalExpired("Approval expired")

        updated = await self.repo.transition(
            record.id,
            expected_status=ApprovalStatus.PENDING,
            new_status=ApprovalStatus.APPROVED,
            reviewer_id=reviewer_id,
        )
        if updated is None:
            raise ApprovalAlreadyProcessed("Approval already processed or expired")

        await self.execution_service.resume(updated.execution_id)
        return updated

    async def reject(self, approval: Approval | int, reviewer_id: int) -> Approval:
        """Atomically reject; the execution stays paused and is never re-enqueued."""
        record = await self._resolve(approval)
        await self.authorize_reviewer(record, reviewer_id)

        if record.status != ApprovalStatus.PENDING:
            raise ApprovalAlreadyProcessed("Approval already processed")
        if _as_utc(record.expires_at) <= datetime.now(UTC):
            raise ApprovalExpired("Approval expired")

        updated = await self.repo.transition(
            record.id,
            expected_status=ApprovalStatus.PENDING,
            new_status=ApprovalStatus.REJECTED,
            reviewer_id=reviewer_id,
        )
        if updated is None:
            raise ApprovalAlreadyProcessed("Approval already processed or expired")

        return updated

    async def verify_approved_arguments(
        self, approval: Approval | int, arguments: dict
    ) -> bool:
        """Confirm a non-expired approved decision covers these exact arguments."""
        record = await self._resolve(approval)
        return (
            record is not None
            and record.status == ApprovalStatus.APPROVED
            and _as_utc(record.expires_at) > datetime.now(UTC)
            and record.arguments_hash == hash_arguments(arguments)
        )

    async def _resolve(self, approval: Approval | int) -> Approval:
        if isinstance(approval, int):
            record = await self.repo.get_by_id(approval)
            if record is None:
                raise LookupError("Approval not found")
            return record
        return approval
