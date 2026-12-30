import json
from agent_platform.db import db


def save(run):
    with db:
        db.execute("INSERT OR REPLACE INTO runs VALUES(?,?)", (run["id"], json.dumps(run)))


def load(run_id):
    row = db.execute("SELECT body FROM runs WHERE id=?", (run_id,)).fetchone()
    return json.loads(row[0]) if row else None
