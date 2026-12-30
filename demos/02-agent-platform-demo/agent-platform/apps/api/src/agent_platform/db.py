import json, os, sqlite3

db = sqlite3.connect(os.getenv("DB_PATH", "data/demo.db"), check_same_thread=False)
db.execute("CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY, body TEXT)")
db.execute("CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY, body TEXT)")
