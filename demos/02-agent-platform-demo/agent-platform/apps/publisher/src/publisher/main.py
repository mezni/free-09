"""Dépôts Git « bare » locaux, à la place de GitHub."""
import os, subprocess, tempfile
from pathlib import Path

ROOT = Path(os.getenv("REPOS_DIR", "data/repos")).resolve()


def git(*args, cwd=None):
    ident = ["-c", "user.name=agent-platform", "-c", "user.email=agent@demo.local"]
    return subprocess.run(["git", *ident, *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


def bare(repo):
    path = ROOT / f"{repo}.git"
    if not path.exists():
        ROOT.mkdir(parents=True, exist_ok=True)
        git("init", "--bare", "--initial-branch=main", str(path))
        with tempfile.TemporaryDirectory() as tmp:
            git("clone", str(path), tmp)
            Path(tmp, "contract.py").write_text("from datetime import date\n\n\nclass Contract:\n    end: date\n    premium: float\n")
            git("add", ".", cwd=tmp)
            git("commit", "-m", "initial", cwd=tmp)
            git("push", "origin", "HEAD:main", cwd=tmp)
    return path


def head(repo):
    return git("rev-parse", "main", cwd=bare(repo)).strip()


def files(repo):
    return git("ls-tree", "-r", "--name-only", "main", cwd=bare(repo)).split()


def read(repo, path):
    return git("show", f"main:{path}", cwd=bare(repo)) if path in files(repo) else ""


def publish(repo, base, branch, path, content, message):
    with tempfile.TemporaryDirectory() as tmp:
        git("clone", str(bare(repo)), tmp)
        git("checkout", "-b", branch, base, cwd=tmp)
        target = Path(tmp, path)
        if not target.resolve().is_relative_to(Path(tmp).resolve()):
            raise ValueError("chemin hors dépôt")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)
        git("add", "--", path, cwd=tmp)
        git("commit", "-m", message, cwd=tmp)
        git("push", "origin", branch, cwd=tmp)
        return git("rev-parse", "HEAD", cwd=tmp).strip()


if __name__ == "__main__":
    import json, sys
    ops = {"head": head, "files": files, "read": read, "publish": publish}
    req = json.load(sys.stdin)
    print(json.dumps(ops[req["op"]](*req["args"])))
