from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path


def run_isolated_pytest(repo_dir: Path, target: str = "tests") -> int:
    docker_bin = shutil.which("docker")
    if not docker_bin:
        raise RuntimeError("docker CLI not found in PATH")

    cmd = [
        docker_bin,
        "run",
        "--rm",
        "--network=none",
        "--read-only",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--pids-limit=128",
        "--memory=512m",
        "--tmpfs=/tmp:rw,noexec,nosuid,size=128m",
        "-v",
        f"{repo_dir.resolve()}:/workspace:ro",
        "-w",
        "/workspace",
        "python:3.12-slim",
        "python",
        "-m",
        "pytest",
        "-q",
        target,
    ]
    proc = subprocess.run(cmd, check=False)
    return proc.returncode


def main() -> None:
    parser = argparse.ArgumentParser(description="Run pytest inside an isolated container")
    parser.add_argument("--repo", type=Path, default=Path("."))
    parser.add_argument("--target", default="tests")
    args = parser.parse_args()
    raise SystemExit(run_isolated_pytest(args.repo, args.target))


if __name__ == "__main__":
    main()
