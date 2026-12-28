"""Bounded observation store and independent chained audit database."""

import hashlib
import json
import sqlite3
import time
from contextlib import closing
from pathlib import Path


def encode(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",", ":"))


def connect(home, name="samples", readonly=False, create=True):
    path = (Path(home) / (name + ".sqlite3")).resolve()
    if readonly:
        db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=2)
        db.execute("PRAGMA query_only=ON")
    else:
        db = (
            sqlite3.connect(path, timeout=3)
            if create
            else sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=3)
        )
        db.execute("PRAGMA synchronous=FULL")
    return db


def init(home):
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    if (home / "samples.sqlite3").exists() and not (home / "audit.sqlite3").exists():
        raise RuntimeError("Audit database missing")
    with closing(connect(home, "audit")) as db, db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS events (
              id INTEGER PRIMARY KEY, payload TEXT NOT NULL, hash TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS head (singleton INTEGER PRIMARY KEY CHECK(singleton=1),
              seq INTEGER, hash TEXT);
        """)
        if not (home / "samples.sqlite3").exists():
            db.execute("INSERT OR IGNORE INTO head VALUES(1,0,'')")
    if not verify(home):
        raise RuntimeError("Audit integrity failure")
    with closing(connect(home)) as db, db:
        # Rollback journal, not WAL, so readers require no shared-memory sidecar.
        db.execute("PRAGMA journal_mode=DELETE")
        db.execute(
            "CREATE TABLE IF NOT EXISTS frames(id INTEGER PRIMARY KEY, sample TEXT)"
        )
        db.execute(
            "CREATE TABLE IF NOT EXISTS health(id INTEGER PRIMARY KEY, value TEXT)"
        )


def save(home, sample, keep=600, mib=128):
    if type(keep) is not int or keep < 1 or type(mib) is not int or mib < 1:
        raise ValueError("invalid retention bounds")
    with closing(connect(home)) as db, db:
        pages = mib * 1024**2 // db.execute("PRAGMA page_size").fetchone()[0]
        if db.execute(f"PRAGMA max_page_count={pages}").fetchone()[0] > pages:
            raise ValueError("existing store exceeds configured size")
        db.execute("BEGIN IMMEDIATE")
        db.execute(
            "DELETE FROM frames WHERE id <= (SELECT id FROM frames ORDER BY id DESC LIMIT 1 OFFSET ?)",
            (keep - 1,),
        )
        db.execute("INSERT INTO frames(sample) VALUES(?)", (encode(sample),))


def window(home, count=1):
    if type(count) is not int or count < 1:
        raise ValueError("invalid window size")
    with closing(connect(home, readonly=True)) as db:
        rows = db.execute(
            "SELECT sample FROM frames ORDER BY id DESC LIMIT ?", (count,)
        )
        return [json.loads(row[0]) for row in rows][::-1]


def chain(prev, seq, payload):
    return hashlib.sha256(f"{prev}:{seq}:{payload}".encode()).hexdigest()


def verify(home):
    with closing(connect(home, "audit", True)) as db:
        db.execute("BEGIN")
        seq, prev = 0, ""
        for idx, payload, digest in db.execute(
            "SELECT id,payload,hash FROM events ORDER BY id"
        ):
            seq += 1
            if idx != seq or digest != chain(prev, seq, payload):
                return False
            prev = digest
        return db.execute("SELECT seq,hash FROM head WHERE singleton=1").fetchone() == (
            seq,
            prev,
        )


def audit(home, kind, **details):
    with closing(connect(home, "audit", create=False)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        head = db.execute("SELECT seq,hash FROM head WHERE singleton=1").fetchone()
        if head is None:
            raise RuntimeError("missing audit head")
        seq, prev = head
        tail = db.execute(
            "SELECT id,hash FROM events ORDER BY id DESC LIMIT 1"
        ).fetchone()
        if (tail or (0, "")) != (seq, prev):
            raise RuntimeError("broken audit tail")
        payload = encode(dict(at_ns=time.time_ns(), event=kind, details=details))
        digest = chain(prev, seq + 1, payload)
        db.execute("INSERT INTO events VALUES(?,?,?)", (seq + 1, payload, digest))
        db.execute("UPDATE head SET seq=?,hash=?", (seq + 1, digest))


def events(home):
    with closing(connect(home, "audit", True)) as db:
        return [
            json.loads(r[0])
            for r in db.execute("SELECT payload FROM events ORDER BY id DESC LIMIT 30")
        ]


def heartbeat(home, data=None):
    if data is not None:
        with closing(connect(home)) as db, db:
            db.execute("INSERT OR REPLACE INTO health VALUES(1,?)", (encode(data),))
    else:
        with closing(connect(home, readonly=True)) as db:
            row = db.execute("SELECT value FROM health WHERE id=1").fetchone()
            return json.loads(row[0]) if row else {}


def set_collector(home, run, state):
    """A separate slot keeps the independent watchdog from masking a stop."""
    with closing(connect(home)) as db, db:
        db.execute(
            "INSERT OR REPLACE INTO health VALUES(2,?)",
            (encode(dict(run=run, state=state)),),
        )


def collector_state(home, run):
    with closing(connect(home, readonly=True)) as db:
        row = db.execute("SELECT value FROM health WHERE id=2").fetchone()
        if not row:
            return "unknown"
        record = json.loads(row[0])
        return record["state"] if record["run"] == run else "unknown"
