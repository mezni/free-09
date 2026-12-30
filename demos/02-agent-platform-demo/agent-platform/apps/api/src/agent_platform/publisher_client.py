"""L'API appelle le publisher comme un processus séparé, sans l'importer."""
import json, subprocess, sys
from agent_platform.settings import ROOT

SCRIPT = ROOT / "apps/publisher/src/publisher/main.py"


def call(op, *args):
    out = subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps({"op": op, "args": args}),
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout)
