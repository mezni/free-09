"""Worker package bootstrap for the shared local backend adapter."""

import sys
from importlib import import_module
from pathlib import Path

BACKEND_SRC = Path(__file__).resolve().parents[3] / "backend" / "src"
if BACKEND_SRC.is_dir() and str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

# Register all backend tables on the shared SQLAlchemy metadata.
for _model_module in (
    "api.modules.identity.models",
    "api.modules.teams.models",
    "api.modules.agents.models",
    "api.modules.executions.models",
):
    import_module(_model_module)


def main() -> None:
    print("Hello from worker!")
