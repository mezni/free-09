import json
import subprocess
import sys
from pathlib import Path

from agent_platform.modules.execution.domain.models import AgentExecutionResult


class SubprocessAgentRunner:
    def __init__(self, agents_root: Path) -> None:
        self._agents_root = agents_root.resolve()

    def run(
        self,
        entrypoint: Path,
        code: str,
        rules: list[dict],
        timeout_seconds: int,
    ) -> AgentExecutionResult:
        resolved = entrypoint.resolve()
        if not resolved.is_relative_to(self._agents_root):
            raise ValueError(
                "Agent entrypoint must be located inside the registered agents directory."
            )
        if not resolved.is_file():
            raise ValueError(f"Agent entrypoint does not exist: {resolved}")

        payload = json.dumps({"code": code, "rules": rules})
        try:
            completed = subprocess.run(
                [sys.executable, str(resolved)],
                input=payload,
                text=True,
                capture_output=True,
                check=True,
                timeout=timeout_seconds,
                cwd=self._agents_root.parent,
            )
            result = json.loads(completed.stdout)
            return AgentExecutionResult(
                status=result.get("status", "succeeded"),
                findings=result.get("findings", []),
                error=result.get("error"),
            )
        except subprocess.TimeoutExpired:
            return AgentExecutionResult(status="failed", findings=[], error="AgentTimeout")
        except subprocess.CalledProcessError:
            return AgentExecutionResult(status="failed", findings=[], error="AgentProcessError")
        except json.JSONDecodeError:
            return AgentExecutionResult(status="failed", findings=[], error="InvalidAgentResponse")
