import hmac, secrets
from fastapi import Header
from agent_platform.modules.audit.service import deny

SECRET = secrets.token_bytes(32)
USERS = {"alice.dev": ("app-team", "developer"), "bob.architect": ("app-team", "architect"),
         "carol.bi": ("bi-team", "architect")}

def token(user):
    return user + ":" + hmac.new(SECRET, user.encode(), "sha256").hexdigest()

def auth(tok):
    user = (tok or "").partition(":")[0]
    if user not in USERS or not hmac.compare_digest((tok or "").encode(), token(user).encode()):
        deny(401, "Identité absente ou invalide")
    return (user, *USERS[user])

def current_user(x_token: str = Header(None)):
    return auth(x_token)
