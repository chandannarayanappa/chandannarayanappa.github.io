"""A durable source, HTTP relay and independent read replica."""
import json
import sqlite3
import sys
import time
import urllib.request
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SCHEMA = """
CREATE TABLE IF NOT EXISTS inventory(sku TEXT PRIMARY KEY, qty INTEGER, version INTEGER);
CREATE TABLE IF NOT EXISTS outbox(
 id TEXT PRIMARY KEY, sku TEXT, qty INTEGER, version INTEGER,
 lease INTEGER DEFAULT 0, state TEXT DEFAULT 'pending', attempts INTEGER DEFAULT 0,
 due REAL DEFAULT 0, error TEXT DEFAULT '');
CREATE INDEX IF NOT EXISTS ready ON outbox(state,due);
CREATE TABLE IF NOT EXISTS inbox(id TEXT PRIMARY KEY, sku TEXT, qty INTEGER, version INTEGER);
"""


@contextmanager
def transaction(path):
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    try:
        with db:
            db.execute("BEGIN IMMEDIATE")
            yield db
    finally:
        db.close()


def initialize(path):
    with transaction(path) as db:
        db.executescript(SCHEMA)


class Conflict(Exception):
    pass


def validate(event, replica):
    fields = {"id", "sku", "qty"} | ({"version"} if replica else set())
    if not isinstance(event, dict) or set(event) != fields:
        raise ValueError("Unexpected fields")
    for key in ("id", "sku"):
        if not isinstance(event[key], str) or not 1 <= len(event[key].strip()) <= 100:
            raise ValueError(key)
    for key in fields - {"id", "sku"}:
        if type(event[key]) != int or not int(key == "version") <= event[key] <= 2**63-1:
            raise ValueError(key)


def apply(path, event, replica=False):
    validate(event, replica)
    table = "inbox" if replica else "outbox"
    with transaction(path) as db:
        old = db.execute(f"SELECT * FROM {table} WHERE id=?", (event["id"],)).fetchone()
        if old:
            if any(old[k] != v for k, v in event.items()):
                raise Conflict("ID reused with different content")
            return {"result": "duplicate", "version": old["version"]}
        current = db.execute("SELECT version FROM inventory WHERE sku=?", (event["sku"],)).fetchone()
        previous = current[0] if current else 0
        version = event.get("version", previous + 1)
        values = (event["sku"], event["qty"], version)
        db.execute(f"INSERT INTO {table}(id,sku,qty,version) VALUES(?,?,?,?)",
                   (event["id"], *values))
        if version <= previous:
            return {"result": "stale", "version": version}
        db.execute("INSERT OR REPLACE INTO inventory VALUES(?,?,?)", values)
        return {"result": "applied", "version": version}


def post(url, event):
    req = urllib.request.Request(url, json.dumps(event).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=2) as response:
        return json.load(response)


def dispatch(path, url, now=time.time, send=post):
    # Claim with an expiring lease. Never hold a database lock over HTTP.
    with transaction(path) as db:
        row = db.execute("""SELECT * FROM outbox WHERE state='pending' AND due<=?
                            ORDER BY due,rowid LIMIT 1""", (now(),)).fetchone()
        if not row:
            return "idle"
        attempt = row["attempts"] + 1
        db.execute("UPDATE outbox SET lease=lease+1, attempts=?, due=? WHERE id=?",
                   (attempt, now()+10, row["id"]))
    event = {key: row[key] for key in ("id", "sku", "qty", "version")}
    state, error = "sent", ""
    try:
        ack = send(url, event)
        if not isinstance(ack, dict) or ack.get("version") != event["version"] or (
                ack.get("result") not in ("applied", "duplicate", "stale")):
            raise ValueError("Invalid acknowledgement")
    except (OSError, ValueError) as exc:
        state = "dead" if attempt >= 5 else "pending"
        error = str(exc)[:200]
    with transaction(path) as db:
        # A newer lease supersedes this worker.
        changed = db.execute("""UPDATE outbox SET state=?, error=?, due=?
                                WHERE id=? AND lease=? AND state='pending'""",
                             (state, error, now()+2**min(attempt, 5), row["id"], row["lease"]+1))
        return state if changed.rowcount else "superseded"


def replay(path):
    with transaction(path) as db:
        return db.execute("""UPDATE outbox SET state='pending',due=0,attempts=0,error=''
                             WHERE state='dead'""").rowcount


def snapshot(path):
    with transaction(path) as db:
        return {table: [dict(r) for r in db.execute(f"SELECT * FROM {table} ORDER BY rowid")]
                for table in ("inventory", "outbox", "inbox")}


def server(path, port, replica=False):
    initialize(path)

    class Handler(BaseHTTPRequestHandler):
        def reply(self, code, data):
            body = json.dumps(data).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/state":
                self.reply(200, snapshot(path))
            else:
                self.reply(404, {})

        def do_POST(self):
            if self.path != ("/events" if replica else "/inventory"):
                return self.reply(404, {})
            try:
                size = int(self.headers.get("Content-Length", 0))
                if not 0 < size <= 4096:
                    raise ValueError("Expected 1–4096 bytes")
                result = apply(path, json.loads(self.rfile.read(size)), replica)
            except Conflict as exc:
                return self.reply(409, {"error": str(exc)})
            except ValueError as exc:
                return self.reply(400, {"error": str(exc)})
            self.reply(200, result)
    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


if __name__ == "__main__":
    role = sys.argv[1]
    if role in ("source", "replica"):
        server(role+".db", 8100 if role == "source" else 8101, role == "replica").serve_forever()
    elif role in ("worker", "replay"):
        initialize("source.db")
        if role == "replay":
            print(replay("source.db"))
        else:
            while True:
                if dispatch("source.db", "http://127.0.0.1:8101/events") == "idle":
                    time.sleep(.2)
    else:
        sys.exit("Choose source, replica, worker or replay")
