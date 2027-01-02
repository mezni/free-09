"""Unit tests for the deterministic Policy Engine."""

import pytest

from api.modules.policies.engine import PolicyDecision, PolicyEngine


@pytest.mark.parametrize(
    ("tool_name", "rules", "expected"),
    [
        # Exact match
        (
            "github.create_issue",
            [{"tool": "github.create_issue", "decision": "approval"}],
            PolicyDecision.APPROVAL,
        ),
        # Exact match deny
        (
            "exec.delete",
            [{"tool": "exec.delete", "decision": "deny"}],
            PolicyDecision.DENY,
        ),
        # Default deny when no rule matches
        (
            "unknown.tool",
            [{"tool": "other.tool", "decision": "allow"}],
            PolicyDecision.DENY,
        ),
        # First matching rule wins
        (
            "exec.delete",
            [
                {"tool": "exec.delete", "decision": "deny"},
                {"tool": "exec.delete", "decision": "allow"},
            ],
            PolicyDecision.DENY,
        ),
        # Empty rules default deny
        ("anything", [], PolicyDecision.DENY),
    ],
)
def test_policy_engine_evaluates(tool_name, rules, expected):
    engine = PolicyEngine()
    result = engine.evaluate(tool_name, rules)
    assert result == expected
