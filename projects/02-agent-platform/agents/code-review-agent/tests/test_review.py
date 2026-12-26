import json
import subprocess
import sys
from pathlib import Path
from typing import Any

AGENT_DIRECTORY = Path(__file__).resolve().parents[1]
AGENT_SCRIPT = AGENT_DIRECTORY / "review.py"


def invoke_agent(payload: dict[str, Any]) -> tuple[int, dict[str, Any]]:
    process = subprocess.run(
        [sys.executable, str(AGENT_SCRIPT)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )

    return process.returncode, json.loads(process.stdout)


def standard(
    rule_id: str,
    severity: str,
    enabled: bool = True,
) -> dict[str, Any]:
    return {
        "id": rule_id,
        "severity": severity,
        "enabled": enabled,
    }


def test_detects_hardcoded_secret() -> None:
    exit_code, result = invoke_agent(
        {
            "code": 'API_KEY = "my-secret"\n',
            "file_path": "example.py",
            "standards": [standard("SEC-001", "high")],
        }
    )

    assert exit_code == 0
    assert result["status"] == "succeeded"
    assert result["metadata"]["findings_count"] == 1
    assert result["findings"][0]["rule_id"] == "SEC-001"
    assert result["findings"][0]["line_number"] == 1


def test_detects_todo() -> None:
    exit_code, result = invoke_agent(
        {
            "code": "# TODO: fix this\n",
            "file_path": "example.py",
            "standards": [standard("QUAL-001", "low")],
        }
    )

    assert exit_code == 0
    assert result["metadata"]["findings_count"] == 1
    assert result["findings"][0]["rule_id"] == "QUAL-001"


def test_detects_multiple_findings() -> None:
    exit_code, result = invoke_agent(
        {
            "code": ('API_KEY = "my-secret"\n# TODO: remove this\n'),
            "file_path": "example.py",
            "standards": [
                standard("SEC-001", "high"),
                standard("QUAL-001", "low"),
            ],
        }
    )

    assert exit_code == 0
    assert result["metadata"]["findings_count"] == 2
    assert {item["rule_id"] for item in result["findings"]} == {
        "SEC-001",
        "QUAL-001",
    }


def test_clean_code_has_no_findings() -> None:
    exit_code, result = invoke_agent(
        {
            "code": "def hello():\n    return 'hello'\n",
            "file_path": "example.py",
            "standards": [
                standard("SEC-001", "high"),
                standard("QUAL-001", "low"),
            ],
        }
    )

    assert exit_code == 0
    assert result["status"] == "succeeded"
    assert result["findings"] == []
    assert result["metadata"]["findings_count"] == 0


def test_disabled_rule_is_not_executed() -> None:
    exit_code, result = invoke_agent(
        {
            "code": 'API_KEY = "my-secret"\n',
            "file_path": "example.py",
            "standards": [
                standard("SEC-001", "high", enabled=False),
            ],
        }
    )

    assert exit_code == 0
    assert result["findings"] == []
    assert result["metadata"]["rules_checked"] == 0


def test_unknown_rule_is_ignored() -> None:
    exit_code, result = invoke_agent(
        {
            "code": "# TODO: fix this\n",
            "file_path": "example.py",
            "standards": [standard("CUSTOM-001", "medium")],
        }
    )

    assert exit_code == 0
    assert result["findings"] == []
    assert result["metadata"]["rules_checked"] == 0


def test_invalid_input_returns_structured_failure() -> None:
    process = subprocess.run(
        [sys.executable, str(AGENT_SCRIPT)],
        input=json.dumps({"code": 123}),
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )

    result = json.loads(process.stdout)

    assert process.returncode == 1
    assert result["status"] == "failed"
    assert result["findings"] == []
    assert "code" in result["error"]


def test_invalid_json_returns_structured_failure() -> None:
    process = subprocess.run(
        [sys.executable, str(AGENT_SCRIPT)],
        input="{invalid json",
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )

    result = json.loads(process.stdout)

    assert process.returncode == 1
    assert result["status"] == "failed"
    assert "error" in result


def test_empty_code_is_rejected() -> None:
    exit_code, result = invoke_agent(
        {
            "code": "  ",
            "file_path": "example.py",
            "standards": [],
        }
    )

    assert exit_code == 1
    assert result["status"] == "failed"
