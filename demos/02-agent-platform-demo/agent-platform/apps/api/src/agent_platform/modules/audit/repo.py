import json
from agent_platform.db import db


def add(event):
    with db:
        db.execute("INSERT INTO events VALUES(?,?)", (event["seq"], json.dumps(event)))


def all_events():
    return [json.loads(r[0]) for r in db.execute("SELECT body FROM events ORDER BY seq")]
