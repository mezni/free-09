import json
import subprocess
import sys
from pathlib import Path
from typing import Any


class PythonProcessRunner:
    """Run an independent Python agent process."""

    def run(
        self,
        *,
        entrypoint: Path,
        input_payload: dict[str, Any],
        working_directory: Path,
        timeout_seconds: int,
    ) -> subprocess.CompletedProcess[str]:
        serialized_input = json.dumps(input_payload)

        return subprocess.run(
            [sys.executable, str(entrypoint)],
            input=serialized_input,
            text=True,
            capture_output=True,
            cwd=working_directory,
            timeout=timeout_seconds,
            check=False,
        )
