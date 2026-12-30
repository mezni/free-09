import json, os, sqlite3

db = sqlite3.connect(os.getenv("DB_PATH", "data/demo.db"), check_same_thread=False)
db.execute("CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY, body TEXT)")
db.execute("CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY, body TEXT)")


def save_run(run):
    with db:
        db.execute("INSERT OR REPLACE INTO runs VALUES(?,?)", (run["id"], json.dumps(run)))


def load_run(run_id):
    row = db.execute("SELECT body FROM runs WHERE id=?", (run_id,)).fetchone()
    return json.loads(row[0]) if row else None


def add_event(event):
    with db:
        db.execute("INSERT INTO events VALUES(?,?)", (event["seq"], json.dumps(event)))


def events():
    return [json.loads(r[0]) for r in db.execute("SELECT body FROM events ORDER BY seq")]
