import json
import re
import sys

SECRET_PATTERN = re.compile(r"\b(?:API_KEY|SECRET_KEY)\s*=\s*(['\"])[^'\"]+\1")


def review(payload: dict) -> dict:
    code = payload.get("code", "")
    rules = {rule["id"]: rule for rule in payload.get("rules", [])}
    findings = []

    for line_number, line in enumerate(code.splitlines(), start=1):
        if rules.get("SEC-001", {}).get("enabled") and SECRET_PATTERN.search(line):
            findings.append(
                {
                    "rule": "SEC-001",
                    "severity": "high",
                    "line": line_number,
                    "message": "Cle potentiellement codee en dur (controle demonstratif).",
                }
            )

        if rules.get("QUAL-001", {}).get("enabled") and "TODO" in line:
            findings.append(
                {
                    "rule": "QUAL-001",
                    "severity": "low",
                    "line": line_number,
                    "message": "Marqueur TODO present.",
                }
            )

    return {"status": "succeeded", "findings": findings}


def main() -> int:
    try:
        payload = json.load(sys.stdin)
        print(json.dumps(review(payload)))
        return 0
    except Exception as exc:
        print(json.dumps({"status": "failed", "findings": [], "error": type(exc).__name__}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
