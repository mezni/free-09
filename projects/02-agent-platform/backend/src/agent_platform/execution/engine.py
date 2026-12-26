from pathlib import Path
from typing import Any

from agent_platform.domain.agent import AgentDefinition
from agent_platform.domain.enums import AgentStatus
from agent_platform.domain.execution import AgentExecution

from agent_platform.execution.exceptions import (
    AgentEntrypointError,
    AgentProcessError,
)
from agent_platform.execution.output_parser import parse_agent_output
from agent_platform.execution.process_runner import PythonProcessRunner


class AgentExecutionEngine:
    """Execute registered agents as independent processes."""

    def __init__(
        self,
        project_root: Path,
        runner: PythonProcessRunner | None = None,
    ) -> None:
        self.project_root = project_root.resolve()
        self.runner = runner or PythonProcessRunner()

    def execute(
        self,
        agent: AgentDefinition,
        input_payload: dict[str, Any],
        requested_by: str,
    ) -> AgentExecution:
        execution = AgentExecution.create(
            agent_name=agent.name,
            agent_version=agent.version,
            requested_by=requested_by,
        )

        execution = execution.start()

        try:
            self._validate_agent(agent)

            agent_directory = self._resolve_agent_directory(agent.name)

            entrypoint = self._resolve_entrypoint(
                agent.runtime.entrypoint,
                agent_directory,
            )

            process_result = self.runner.run(
                entrypoint=entrypoint,
                input_payload=input_payload,
                working_directory=agent_directory,
                timeout_seconds=agent.execution.timeout_seconds,
            )

            if process_result.returncode != 0:
                error_message = self._extract_process_error(
                    process_result.stdout,
                    process_result.stderr,
                )
                raise AgentProcessError(error_message)

            result = parse_agent_output(process_result.stdout)

            return execution.succeed(result)

        except Exception as exc:
            return execution.fail(str(exc))

    def _validate_agent(self, agent: AgentDefinition) -> None:
        if agent.status != AgentStatus.PUBLISHED:
            raise AgentProcessError(f"Agent '{agent.name}' is not published.")

        if agent.runtime.type.lower() != "python":
            raise AgentProcessError(f"Unsupported runtime: {agent.runtime.type}")

    def _resolve_agent_directory(self, agent_name: str) -> Path:
        agent_directory = (self.project_root / "agents" / agent_name).resolve()

        agents_root = (self.project_root / "agents").resolve()

        if not agent_directory.is_relative_to(agents_root):
            raise AgentEntrypointError("Agent directory must be inside the agents directory.")

        if not agent_directory.is_dir():
            raise AgentEntrypointError(f"Agent directory does not exist: {agent_name}")

        return agent_directory

    def _resolve_entrypoint(
        self,
        entrypoint: str,
        agent_directory: Path,
    ) -> Path:
        relative_path = Path(entrypoint)

        if relative_path.is_absolute():
            raise AgentEntrypointError("Agent entrypoint must be a relative path.")

        resolved_path = (agent_directory / relative_path).resolve()

        if not resolved_path.is_relative_to(agent_directory):
            raise AgentEntrypointError("Agent entrypoint must remain inside its agent directory.")

        if not resolved_path.is_file():
            raise AgentEntrypointError(f"Agent entrypoint does not exist: {entrypoint}")

        return resolved_path

    @staticmethod
    def _extract_process_error(stdout: str, stderr: str) -> str:
        # The agent may return a structured failure in JSON.
        if stdout.strip():
            try:
                import json

                payload = json.loads(stdout)
                if isinstance(payload, dict) and payload.get("error"):
                    return str(payload["error"])
            except json.JSONDecodeError:
                pass

        if stderr.strip():
            return stderr.strip()[:2000]

        return "Agent process exited with a non-zero status."
