import json
from agent_platform import settings


def load():
    path = settings.CONFIG if settings.CONFIG.exists() else settings.DEFAULT_CONFIG
    return json.loads(path.read_text(encoding="utf-8"))


def save(config):
    settings.CONFIG.parent.mkdir(parents=True, exist_ok=True)
    settings.CONFIG.write_text(json.dumps(config, indent=2), encoding="utf-8")
