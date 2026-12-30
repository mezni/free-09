import hmac, secrets
from fastapi import Header
from agent_platform.modules.audit.service import deny
from agent_platform.modules.teams import repo as teams

SECRET = secrets.token_bytes(32)


def token(name):
    return name + ":" + hmac.new(SECRET, name.encode(), "sha256").hexdigest()


def authenticate(value):
    name = (value or "").partition(":")[0]
    cfg = teams.load()
    if name not in cfg["users"] or not hmac.compare_digest((value or "").encode(), token(name).encode()):
        deny(401, "Identité absente ou invalide")
    u = cfg["users"][name]
    return {"name": name, **u, **cfg["teams"][u["team"]]}


def current_user(x_token: str = Header(None)):
    return authenticate(x_token)
