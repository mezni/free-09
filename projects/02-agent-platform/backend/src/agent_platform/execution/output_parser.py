import json
from typing import Any

from agent_platform.domain.enums import FindingSeverity
from agent_platform.domain.exceptions import InvalidAgentResultError
from agent_platform.domain.result import AgentResult, Finding

from agent_platform.execution.exceptions import AgentOutputError


def parse_agent_output(raw_output: str) -> AgentResult:
    """Convert the agent's JSON output into a domain AgentResult."""

    try:
        payload = json.loads(raw_output)
    except json.JSONDecodeError as exc:
        raise AgentOutputError("Agent returned invalid JSON.") from exc

    if not isinstance(payload, dict):
        raise AgentOutputError("Agent output must be a JSON object.")

    if payload.get("status") != "succeeded":
        raise AgentOutputError(str(payload.get("error", "Agent execution failed.")))

    summary = payload.get("summary")
    findings_payload = payload.get("findings", [])
    metadata = payload.get("metadata", {})

    if not isinstance(summary, str):
        raise AgentOutputError("Agent summary must be a string.")

    if not isinstance(findings_payload, list):
        raise AgentOutputError("Agent findings must be a list.")

    if not isinstance(metadata, dict):
        raise AgentOutputError("Agent metadata must be an object.")

    findings: list[Finding] = []

    try:
        for item in findings_payload:
            if not isinstance(item, dict):
                raise AgentOutputError("Each finding must be an object.")

            severity = FindingSeverity(item["severity"])

            line_number = item.get("line_number")
            if line_number is not None and (not isinstance(line_number, int) or line_number < 1):
                raise AgentOutputError("Finding line_number must be a positive integer.")

            findings.append(
                Finding(
                    rule_id=item["rule_id"],
                    message=item["message"],
                    severity=severity,
                    file_path=item.get("file_path"),
                    line_number=line_number,
                    recommendation=item.get("recommendation"),
                )
            )

    except (KeyError, TypeError, ValueError, InvalidAgentResultError) as exc:
        raise AgentOutputError(f"Agent returned an invalid finding: {exc}") from exc

    return AgentResult(
        status="succeeded",
        summary=summary,
        findings=tuple(findings),
        metadata=metadata,
    )
