"""Bounded observation store and independent chained audit database."""

import hashlib
import json
import os
import sqlite3
import time
from contextlib import closing
from pathlib import Path


def encode(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",", ":"))


def connect(home, name="samples", readonly=False, create=True):
    path = Path(home) / (name + ".sqlite3")
    if path.is_symlink():
        raise RuntimeError("linked database requires review")
    path = path.resolve()
    if readonly:
        db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=2)
    else:
        db = (
            sqlite3.connect(path, timeout=3)
            if create
            else sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=3)
        )
    try:
        db.execute("PRAGMA query_only=ON" if readonly else "PRAGMA synchronous=FULL")
        if db.execute("PRAGMA user_version").fetchone()[0] not in (0, 1):
            raise RuntimeError("unsupported database version")
        if name == "audit" and not readonly:
            # Preserve all events. Reaching the cap must fail admission, never trim history.
            pages = 128 * 1024**2 // db.execute("PRAGMA page_size").fetchone()[0]
            if db.execute(f"PRAGMA max_page_count={pages}").fetchone()[0] > pages:
                raise RuntimeError("audit store exceeds 128 MiB")
    except Exception:
        db.close()
        raise
    return db


def schema(db):
    # Existing, unversioned GP1 stores use the same tables. Adopt them in place.
    version = db.execute("PRAGMA user_version").fetchone()[0]
    if version == 0:
        db.execute("PRAGMA user_version=1")
    elif version != 1:
        raise RuntimeError("unsupported database version")


def init_ledger(home):
    home = Path(home)
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    if (home / "audit.lockout").exists():
        raise AuditLockout("audit lockout requires review")
    existing = (home / "audit.sqlite3").exists()
    with closing(connect(home, "audit")) as db, db:
        if existing:
            db.execute("SELECT id,payload,hash FROM events LIMIT 0")
            db.execute("SELECT singleton,seq,hash FROM head LIMIT 0")
        schema(db)
        db.executescript("""
            CREATE TABLE IF NOT EXISTS events (
              id INTEGER PRIMARY KEY, payload TEXT NOT NULL, hash TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS head (singleton INTEGER PRIMARY KEY CHECK(singleton=1),
              seq INTEGER, hash TEXT);
        """)
        if not existing:
            db.execute("INSERT OR IGNORE INTO head VALUES(1,0,'')")
    if not verify(home):
        lock_audit(home)
        raise RuntimeError("Audit integrity failure")


def init(home):
    home = Path(home)
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    existing = (home / "samples.sqlite3").exists()
    if external(home):
        if (home / "audit.sqlite3").exists() or (home / "audit.lockout").exists():
            raise AuditLockout("legacy audit requires offline migration")
        from . import audit_ipc

        if audit_ipc.request("check") != existing:
            raise AuditLockout("review installed database pair")
    else:
        if existing != (home / "audit.sqlite3").exists():
            raise RuntimeError("Incomplete database pair")
        init_ledger(home)
    with closing(connect(home)) as db, db:
        if existing:
            db.execute("SELECT id,sample FROM frames LIMIT 0")
            db.execute("SELECT id,value FROM health LIMIT 0")
        schema(db)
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
    with closing(connect(home, create=False)) as db, db:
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


class AuditLockout(RuntimeError):
    """Review is required before this state directory may issue permits."""


def lock_audit(home):
    """Keep observed corruption latched across service restarts and file swaps."""
    (Path(home) / "audit.lockout").touch(mode=0o600, exist_ok=True)


def verify(home):
    if external(home):
        from . import audit_ipc

        return audit_ipc.request("check")
    if (Path(home) / "audit.lockout").exists():
        return False
    with closing(connect(home, "audit", True)) as db:
        db.execute("BEGIN")
        seq, prev = 0, ""
        for idx, payload, digest in db.execute(
            "SELECT id,payload,hash FROM events ORDER BY id"
        ):
            seq += 1
            if idx != seq or type(payload) is not str or digest != chain(prev, seq, payload):
                return False
            prev = digest
        return db.execute("SELECT seq,hash FROM head WHERE singleton=1").fetchone() == (
            seq,
            prev,
        )


# Only the installed supervisor selects this profile. Never fall back to a
# writable private journal on missing sockets, timeouts or partial replies.
EXTERNAL_HOME = None


def external(home):
    return EXTERNAL_HOME is not None and Path(home) == EXTERNAL_HOME


def audit(home, kind, **details):
    if "AIOS_LAB_AUDIT" in os.environ and not external(home):
        from .action_trace import POLICY_EVENTS, publish

        if os.environ["AIOS_LAB_AUDIT"] != "required":
            raise AuditLockout("invalid lab audit profile")
        from .audit_ipc import LEDGER

        if Path(home) != LEDGER and kind in POLICY_EVENTS:
            publish(kind, details)
    if external(home):
        from . import audit_ipc

        return audit_ipc.request("append", event=kind, details=details)
    if (Path(home) / "audit.lockout").exists():
        raise AuditLockout("audit lockout requires review")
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
    return seq + 1


def events(home):
    if external(home):
        from . import audit_ipc

        return audit_ipc.request("recent")
    with closing(connect(home, "audit", True)) as db:
        return [
            dict(json.loads(payload), audit_seq=seq, audit_hash=digest)
            for seq, payload, digest in db.execute(
                "SELECT id,payload,hash FROM events ORDER BY id DESC LIMIT 30"
            )
        ]


def heartbeat(home, data=None):
    if data is not None:
        with closing(connect(home, create=False)) as db, db:
            db.execute("INSERT OR REPLACE INTO health VALUES(1,?)", (encode(data),))
    else:
        with closing(connect(home, readonly=True)) as db:
            row = db.execute("SELECT value FROM health WHERE id=1").fetchone()
            return json.loads(row[0]) if row else {}


def set_collector(home, run, state):
    """A separate slot keeps the independent watchdog from masking a stop."""
    with closing(connect(home, create=False)) as db, db:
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
