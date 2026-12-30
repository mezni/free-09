import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
CONFIG = Path(os.getenv("CONFIG_PATH", ROOT / "data/config.json"))
DEFAULT_CONFIG = ROOT / "config/teams.json"
KNOWLEDGE = ROOT / "knowledge"
PORTAL = ROOT / "apps/portal/index.html"
