"""Deterministic policy evaluation: default deny, first matching rule wins."""

from api.modules.policies.models import PolicyDecision


class PolicyEngine:
    def evaluate(self, tool_name: str, rules: list) -> PolicyDecision:
        for rule in rules or []:
            if rule.get("tool") == tool_name:
                return PolicyDecision(rule["decision"])

        # Par défaut : aucune permission
        return PolicyDecision.DENY


policy_engine = PolicyEngine()
