import uuid
from agent_platform import publisher_client, settings
from agent_platform.modules.audit.service import log
from agent_platform.modules.policies.service import require


def context(u, repo):
    require(repo in u["repos"], u, "Dépôt hors périmètre")
    docs = {f"{d}/{f.name}": f.read_text(encoding="utf-8")
            for d in u["knowledge"] for f in sorted((settings.KNOWLEDGE / d).glob("*.md"))}
    log("ctx-" + uuid.uuid4().hex[:8], u["team"], u["name"], "Contexte consulté", repo=repo, sources=list(docs))
    files = {p: publisher_client.call("read", repo, p) for p in publisher_client.call("files", repo)}
    return {"knowledge": docs, "files": files}
