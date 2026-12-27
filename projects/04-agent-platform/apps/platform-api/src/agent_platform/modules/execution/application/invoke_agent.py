from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from agent_platform.modules.agent_registry.infrastructure.json_repository import (
    JsonAgentRepository,
)
from agent_platform.modules.audit.domain.models import ExecutionRecord
from agent_platform.modules.audit.infrastructure.sqlite_repository import (
    SqliteAuditRepository,
)
from agent_platform.modules.execution.infrastructure.subprocess_runner import (
    SubprocessAgentRunner,
)
from agent_platform.modules.policy.application.authorize_invocation import (
    AuthorizeInvocation,
)
from agent_platform.modules.standards.infrastructure.yaml_repository import (
    YamlStandardsRepository,
)


class InvokeAgent:
    def __init__(
        self,
        project_root: Path,
        agents: JsonAgentRepository,
        standards: YamlStandardsRepository,
        authorizer: AuthorizeInvocation,
        runner: SubprocessAgentRunner,
        audit: SqliteAuditRepository,
    ) -> None:
        self._project_root = project_root
        self._agents = agents
        self._standards = standards
        self._authorizer = authorizer
        self._runner = runner
        self._audit = audit

    def execute(
        self,
        agent_name: str,
        code: str,
        user: str = "demo-developer",
    ) -> dict:
        if not isinstance(code, str) or not code.strip():
            raise ValueError("Code must be a non-empty string.")
        if len(code) > 100_000:
            raise ValueError("Code exceeds the 100000 character limit.")

        agent = self._agents.get(agent_name)
        self._authorizer.execute(user, agent)
        standards = self._standards.load()

        enabled_rules = [
            {
                "id": rule.id,
                "description": rule.description,
                "severity": rule.severity,
                "mandatory": rule.mandatory,
                "enabled": rule.enabled,
            }
            for rule in standards.rules
            if rule.enabled
        ]

        entrypoint = self._project_root / agent.entrypoint
        result = self._runner.run(
            entrypoint=entrypoint,
            code=code,
            rules=enabled_rules,
            timeout_seconds=agent.timeout_seconds,
        ).to_dict()

        execution_id = str(uuid4())
        record = ExecutionRecord(
            execution_id=execution_id,
            created_at=datetime.now(UTC).isoformat(),
            agent=agent.name,
            status=result["status"],
            standards_version=standards.version,
            result=result,
        )
        self._audit.save(record)

        return {
            "executionId": execution_id,
            "agent": agent.name,
            "standardsVersion": standards.version,
            **result,
        }
