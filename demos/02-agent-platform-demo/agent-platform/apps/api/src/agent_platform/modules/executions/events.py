import asyncio, json
from agent_platform.modules.audit import repo


async def stream(u, once):
    sent = 0
    while True:
        past = repo.all_events()
        for e in past[sent:]:
            if u["role"] == "admin" or e["team"] in (u["team"], "*"):
                yield f"data: {json.dumps(e)}\n\n"
        sent = len(past)
        if once:
            return
        yield ": ping\n\n"
        await asyncio.sleep(0.5)
