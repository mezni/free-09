import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AGENT_PATH = ROOT / "agents/code-review-agent/review.py"
SPEC = importlib.util.spec_from_file_location("review_agent", AGENT_PATH)
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def test_review_detects_secret_and_todo() -> None:
    result = MODULE.review(
        {
            "code": 'API_KEY = "abc"\n# TODO: fix',
            "rules": [
                {"id": "SEC-001", "enabled": True},
                {"id": "QUAL-001", "enabled": True},
            ],
        }
    )
    assert [finding["rule"] for finding in result["findings"]] == [
        "SEC-001",
        "QUAL-001",
    ]


def test_review_respects_disabled_optional_rule() -> None:
    result = MODULE.review(
        {
            "code": "# TODO: fix",
            "rules": [{"id": "QUAL-001", "enabled": False}],
        }
    )
    assert result["findings"] == []
