"""Aucune application n'importe le code d'une autre ; un module n'utilise pas le routeur d'un autre."""
import ast
from pathlib import Path

apps = {"api": "agent_platform", "publisher": "publisher", "mcp-gateway": "mcp_gateway"}
for app, own in apps.items():
    for f in Path("apps", app).rglob("*.py"):
        for node in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else \
                    [node.module or ""] if isinstance(node, ast.ImportFrom) else []
            for n in names:
                assert n.split(".")[0] not in set(apps.values()) - {own}, f"{f}: {n}"
                assert not (n.endswith(".router") and f.name != "main.py"), f"{f}: {n}"
print("OK frontières")
