import ast
from pathlib import Path

DOMAIN_ROOT = Path(__file__).parents[2] / "src" / "agent_platform" / "registry" / "domain"

FORBIDDEN_ROOTS = {
    "fastapi",
    "pydantic",
    "sqlalchemy",
    "httpx",
    "starlette",
    "agent_platform.registry.application",
    "agent_platform.registry.infrastructure",
}


def test_domain_does_not_import_framework_or_outer_layers() -> None:
    violations: list[str] = []

    for source_file in DOMAIN_ROOT.glob("*.py"):
        tree = ast.parse(source_file.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            imported: list[str] = []
            if isinstance(node, ast.Import):
                imported.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.append(node.module)

            for module in imported:
                if any(
                    module == forbidden or module.startswith(f"{forbidden}.")
                    for forbidden in FORBIDDEN_ROOTS
                ):
                    violations.append(f"{source_file.name}: {module}")

    assert not violations, "Forbidden domain dependencies: " + ", ".join(violations)
