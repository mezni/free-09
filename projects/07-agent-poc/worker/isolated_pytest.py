from __future__ import annotations

import argparse
import shutil
import subprocess
import sys


def build_docker_cmd(
    *,
    image: str,
    repo_mount: str,
    pytest_args: list[str],
    pids_limit: int = 128,
    memory_limit: str = "512m",
) -> list[str]:
    cmd = [
        "docker",
        "run",
        "--rm",
        "--network=none",
        "--read-only",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        f"--pids-limit={pids_limit}",
        f"--memory={memory_limit}",
        "--tmpfs=/tmp:rw,noexec,nosuid,size=128m",
        "-v",
        f"{repo_mount}:/workspace:ro",
        "-w",
        "/workspace",
        image,
        "pytest",
        "-q",
    ]
    cmd.extend(pytest_args)
    return cmd


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run pytest inside an isolated Docker sandbox.")
    parser.add_argument("--image", default="python:3.12-slim", help="Container image with pytest")
    parser.add_argument("--repo-mount", default=".", help="Host repository path mounted read-only")
    parser.add_argument("pytest_args", nargs="*", default=["tests/test_auth.py"])
    args = parser.parse_args(argv)

    if shutil.which("docker") is None:
        sys.stderr.write("ERROR: docker CLI not found in PATH\n")
        return 127

    cmd = build_docker_cmd(
        image=args.image,
        repo_mount=args.repo_mount,
        pytest_args=args.pytest_args,
    )
    completed = subprocess.run(cmd, check=False)
    return completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
