import re
from pathlib import PurePosixPath
from agent_platform.modules.audit.service import deny


def require(ok, user, reason, ref=None, code=403):
    if not ok:
        deny(code, reason, ref, user["team"], user["name"])


def safe_path(path):
    p = PurePosixPath(path)
    return not p.is_absolute() and not {"..", ".git", ".github"} & set(p.parts)


def has_secret(content):
    return bool(re.search(r"(?i)(password|secret|api_key|token)\s*=\s*['\"]", content))
