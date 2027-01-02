"""Policy lookup and evaluation for a team/agent."""

from api.modules.policies.engine import PolicyEngine, policy_engine
from api.modules.policies.models import PolicyDecision
from api.modules.policies.repo import PolicyRepository


class PolicyService:
    def __init__(self, repo: PolicyRepository, engine: PolicyEngine | None = None):
        self.repo = repo
        self.engine = engine or policy_engine

    async def get_rules(self, team_id: int, agent_id: int | None = None) -> list[dict]:
        policy = await self.repo.get_for_team(team_id, agent_id)
        return list(policy.rules) if policy else []

    def evaluate(self, tool_name: str, rules: list[dict]) -> PolicyDecision:
        return self.engine.evaluate(tool_name, rules)

    async def evaluate_for_team(
        self,
        tool_name: str,
        team_id: int,
        agent_id: int | None = None,
    ) -> PolicyDecision:
        return self.evaluate(tool_name, await self.get_rules(team_id, agent_id))
