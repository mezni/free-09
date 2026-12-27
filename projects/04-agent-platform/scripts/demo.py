from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
API = "http://127.0.0.1:8000"


def run_sample(filename: str) -> None:
    code = (ROOT / "examples/code-review" / filename).read_text(encoding="utf-8")
    response = httpx.post(
        f"{API}/executions",
        json={"agent": "code-review-agent", "code": code},
        timeout=30,
    )
    response.raise_for_status()
    result = response.json()

    print(f"\nSample: {filename}")
    print(f"Status: {result['status']}")
    print(f"Execution ID: {result['executionId']}")
    print(f"Findings: {len(result['findings'])}")
    for finding in result["findings"]:
        print(
            f"- {finding['rule']} | line {finding['line']} | "
            f"{finding['severity']} | {finding['message']}"
        )


def main() -> None:
    with httpx.Client(timeout=5) as client:
        response = client.get(f"{API}/health")
        response.raise_for_status()
    run_sample("sample_bad.py")
    run_sample("sample_fixed.py")


if __name__ == "__main__":
    main()
