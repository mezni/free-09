"""Standalone deterministic Code Review Agent.

Input: JSON document on stdin.
Output: JSON document on stdout.

This agent intentionally has no dependency on the platform backend.
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from typing import Any

MAX_CODE_LENGTH = 100_000

SECRET_PATTERN = re.compile(r"""^\s*(?:API_KEY|SECRET_KEY)\s*=\s*(['"])(?!\1\1).+?\1\s*$""")

TODO_PATTERN = re.compile(r"\bTODO\b", re.IGNORECASE)

SUPPORTED_RULES = {"SEC-001", "QUAL-001"}

DEFAULT_RECOMMENDATIONS = {
    "SEC-001": (
        "Use an approved secret management mechanism. Do not store credentials in source code."
    ),
    "QUAL-001": (
        "Resolve the TODO or create a tracked work item with an owner and acceptance criteria."
    ),
}


class AgentInputError(Exception):
    """Raised when the agent receives an invalid input document."""


@dataclass(frozen=True, slots=True)
class Rule:
    rule_id: str
    enabled: bool
    severity: str


def validate_input(payload: Any) -> tuple[str, str, tuple[Rule, ...]]:
    if not isinstance(payload, dict):
        raise AgentInputError("Input must be a JSON object.")

    code = payload.get("code")
    if not isinstance(code, str):
        raise AgentInputError("'code' must be a string.")

    if not code.strip():
        raise AgentInputError("'code' cannot be empty.")

    if len(code) > MAX_CODE_LENGTH:
        raise AgentInputError(f"'code' exceeds the maximum length of {MAX_CODE_LENGTH}.")

    file_path = payload.get("file_path", "source.py")
    if not isinstance(file_path, str) or not file_path.strip():
        raise AgentInputError("'file_path' must be a non-empty string.")

    raw_standards = payload.get("standards", [])
    if not isinstance(raw_standards, list):
        raise AgentInputError("'standards' must be a list.")

    rules: list[Rule] = []
    seen_rule_ids: set[str] = set()

    for item in raw_standards:
        if not isinstance(item, dict):
            raise AgentInputError("Each standard must be a JSON object.")

        rule_id = item.get("id")
        enabled = item.get("enabled")
        severity = item.get("severity")

        if not isinstance(rule_id, str) or not rule_id.strip():
            raise AgentInputError("Each standard must have a valid 'id'.")

        if rule_id in seen_rule_ids:
            raise AgentInputError(f"Duplicate standard: {rule_id}.")

        if not isinstance(enabled, bool):
            raise AgentInputError(f"Standard '{rule_id}' must have a boolean 'enabled' value.")

        if not isinstance(severity, str) or not severity.strip():
            raise AgentInputError(f"Standard '{rule_id}' must have a valid 'severity'.")

        if severity not in {"critical", "high", "medium", "low", "info"}:
            raise AgentInputError(f"Standard '{rule_id}' has an unsupported severity.")

        seen_rule_ids.add(rule_id)

        if rule_id in SUPPORTED_RULES and enabled:
            rules.append(
                Rule(
                    rule_id=rule_id,
                    enabled=enabled,
                    severity=severity,
                )
            )

    return code, file_path, tuple(rules)


def analyze(
    code: str,
    file_path: str,
    rules: tuple[Rule, ...],
) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []

    enabled_rule_ids = {rule.rule_id for rule in rules}

    for line_number, line in enumerate(code.splitlines(), start=1):
        if "SEC-001" in enabled_rule_ids and SECRET_PATTERN.search(line):
            rule = next(rule for rule in rules if rule.rule_id == "SEC-001")

            findings.append(
                {
                    "rule_id": rule.rule_id,
                    "message": "Potential hardcoded secret detected.",
                    "severity": rule.severity,
                    "file_path": file_path,
                    "line_number": line_number,
                    "recommendation": DEFAULT_RECOMMENDATIONS[rule.rule_id],
                }
            )

        if "QUAL-001" in enabled_rule_ids and TODO_PATTERN.search(line):
            rule = next(rule for rule in rules if rule.rule_id == "QUAL-001")

            findings.append(
                {
                    "rule_id": rule.rule_id,
                    "message": "TODO comment detected.",
                    "severity": rule.severity,
                    "file_path": file_path,
                    "line_number": line_number,
                    "recommendation": DEFAULT_RECOMMENDATIONS[rule.rule_id],
                }
            )

    count = len(findings)

    return {
        "status": "succeeded",
        "summary": (
            f"Code review completed. {count} {'finding' if count == 1 else 'findings'} detected."
        ),
        "findings": findings,
        "metadata": {
            "rules_checked": len(rules),
            "findings_count": count,
        },
    }


def failed_result(message: str) -> dict[str, Any]:
    return {
        "status": "failed",
        "summary": "Code review could not be completed.",
        "findings": [],
        "metadata": {},
        "error": message,
    }


def main() -> int:
    try:
        payload = json.load(sys.stdin)
        code, file_path, rules = validate_input(payload)
        result = analyze(code, file_path, rules)
        exit_code = 0

    except (json.JSONDecodeError, AgentInputError) as exc:
        result = failed_result(str(exc))
        exit_code = 1

    except Exception:
        # Avoid exposing internal details in agent output.
        result = failed_result("Unexpected internal agent error.")
        exit_code = 1

    json.dump(result, sys.stdout)
    sys.stdout.write("\n")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
