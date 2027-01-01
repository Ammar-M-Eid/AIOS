"""Sole installed writer with credential-scoped append profiles. No SQL, file paths or receipts from peers."""
import fcntl
import json
import logging
import os
import pwd
import re
import socket
import sqlite3
import stat
import uuid
from contextlib import closing

from . import checkpoint, storage
from .audit_ipc import ENDPOINT, LEDGER, LIMIT, peer

FIELDS = {
    "start": {"run", "mode"},
    "stop": {"run"},
    "state": {"run", "input", "diagnostic", "mode"},
    "watchdog": {"state"},
    "incident": {"run", "incident_id", "stage", "reason", "mode", "source_ns"},
}
REJECT = b'{"error":"denied"}'


def decode(packet):
    if not 0 < len(packet) <= LIMIT:
        raise ValueError("invalid length")
    msg = json.loads(packet)
    if not isinstance(msg, dict) or storage.encode(msg).encode() != packet:
        raise ValueError("expected canonical object")
    if msg == {"op": "check"} or msg == {"op": "recent"}:
        return msg
    if set(msg) != {"op", "event", "details"} or msg["op"] != "append":
        raise ValueError("unknown operation")
    details = msg["details"]
    if not isinstance(details, dict) or set(details) != FIELDS.get(msg["event"]):
        raise ValueError("wrong event fields")
    if not all(type(v) is str and re.fullmatch("[a-zA-Z0-9_]{1,64}", v)
               for v in details.values()):
        raise ValueError("invalid observation")
    if "run" in details and not re.fullmatch("[0-9a-f]{32}", details["run"]):
        raise ValueError("invalid run")
    if "mode" in details and details["mode"] != "OBSERVE_ONLY":
        raise ValueError("wrong profile")
    if msg["event"] == "incident":
        from .incident import validate_record

        validate_record(details)
    return msg


def validate(home):
    if (home / "audit.lockout").exists():
        raise storage.AuditLockout("review required")
    if not (home / "audit.sqlite3").is_file() or not storage.verify(home):
        storage.lock_audit(home)
        raise storage.AuditLockout("chain rejected")


def commit(home, witness, event, **fields):
    validate(home)
    if witness is not None:
        checkpoint.attest(home, witness)
    if event == "incident":
        from .incident import check_transition

        check_transition(home, fields)
    before = checkpoint.head(home)
    result = storage.audit(home, event, **fields)
    if witness is not None:
        if result != before[0] + 1 or checkpoint.attest(home, witness, before[1]) != result:
            raise storage.AuditLockout("unconfirmed append")
    return result


def handle(home, sock, allowed, witness=None, roles=None):
    sender = peer(sock)
    # Drain one bounded packet before replying: closing with unread data can
    # turn a credential denial into ECONNRESET on Linux. Decode only after UID.
    try:
        data = sock.recv(LIMIT + 1)
    except OSError as exc:
        raise ValueError("incomplete submission") from exc
    if (home / "audit.lockout").exists():
        raise storage.AuditLockout("review required")
    if sender != allowed and sender not in (roles or {}):
        commit(home, witness, "submission_denied", incident_id=uuid.uuid4().hex,
               reason="wrong_peer", caller_uid=sender, outcome="DENY")
        raise PermissionError("unapproved sender")
    try:
        if sender == allowed:
            message = decode(data)
        else:
            from .action_trace import actor, policy

            parser = {"actor": actor, "policy": policy}[roles[sender]]
            kind, fields = parser(home, data)
            if "owner_uid" in fields:
                protected = {0, sender, allowed, *roles, os.geteuid()}
                if protected.intersection((fields["owner_uid"], fields["reviewer_uid"])):
                    raise ValueError("service approval")
            message = dict(op="append", event=kind, details=fields)
    except (ValueError, TypeError, KeyError, RecursionError):
        commit(home, witness, "submission_denied", incident_id=uuid.uuid4().hex,
               reason="invalid_packet", caller_uid=sender, outcome="DENY")
        raise ValueError("bad packet") from None
    op = message["op"]
    if op == "append":
        result = commit(home, witness, message["event"], producer_uid=sender, **message["details"])
    else:
        if witness is not None:
            validate(home)
            checkpoint.attest(home, witness)
        if op == "recent":
            if witness is None:
                validate(home)
            result = storage.events(home)
        else:
            result = checkpoint.head(home)[0] > 0
    return storage.encode({"ok": result}).encode()


def serve(home, path, allowed, witness=None, roles=None):
    with (home / "writer.lock").open("a") as guard, socket.socket(
            socket.AF_UNIX, socket.SOCK_SEQPACKET) as listener:
        fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
        # Only the writer can create entries in the provisioned socket directory.
        meta = path.parent.lstat()
        if (meta.st_uid != os.geteuid() or not stat.S_ISDIR(meta.st_mode)
                or meta.st_mode & 0o7777 != 0o2750):
            raise PermissionError("unsafe socket directory")
        if path.is_socket() and not path.is_symlink() and path.lstat().st_uid == os.geteuid():
            path.unlink()
        if (home / "audit.lockout").exists():
            raise storage.AuditLockout("review required")
        # A normal writer open is needed for SQLite to roll a hot journal back.
        try:
            with closing(storage.connect(home, "audit", create=False)) as db:
                db.execute("SELECT seq FROM head").fetchone()
            validate(home)
        except sqlite3.DatabaseError as exc:
            if getattr(exc, "sqlite_errorcode", 0) in (
                sqlite3.SQLITE_NOTADB, sqlite3.SQLITE_CORRUPT, sqlite3.SQLITE_ERROR
            ) or not (home / "audit.sqlite3").is_file():
                storage.lock_audit(home)
                raise storage.AuditLockout("unverifiable history") from exc
            raise
        if witness is not None:
            checkpoint.attest(home, witness)
        listener.bind(str(path))
        path.chmod(0o660)
        listener.listen(16)
        while True:
            client, _ = listener.accept()
            with client:
                client.settimeout(0.75)
                try:
                    response = handle(home, client, allowed, witness, roles)
                except (ValueError, TypeError, KeyError, RecursionError, PermissionError):
                    logging.warning("invalid submission rejected")
                    response = REJECT
                try:
                    client.send(response)
                except OSError:
                    # The commit may have completed before the caller went away.
                    logging.warning("receipt unavailable")


def main():
    uid = os.geteuid()
    allowed = pwd.getpwnam("aios").pw_uid
    if uid != pwd.getpwnam("aios-audit").pw_uid or 0 in (allowed, uid) or uid == allowed:
        raise SystemExit("invalid audit roles")
    try:
        profile = os.environ.get("AIOS_WITNESS")
        if profile is not None and profile != "required":
            raise ValueError("invalid witness profile")
        witness = checkpoint.Witness.installed() if profile or checkpoint.KEY.exists() else None
        roles = {}
        if "AIOS_LAB_AUDIT" in os.environ:
            if os.environ["AIOS_LAB_AUDIT"] != "required" or witness is None:
                raise ValueError("invalid lab profile")
            actor = pwd.getpwnam("gp1-actor").pw_uid
            policy = pwd.getpwnam("gp1-policy").pw_uid
            if len({0, uid, allowed, policy, actor}) != 5:
                raise ValueError("overlapping trace roles")
            roles = {actor: "actor", policy: "policy"}
        serve(LEDGER, ENDPOINT, allowed, witness, roles)
    except storage.AuditLockout:
        logging.error("audit unavailable pending review")
        raise SystemExit(78) from None
    except (sqlite3.DatabaseError, RuntimeError, OSError, ValueError) as exc:
        logging.error("audit write failed: %s", type(exc).__name__)
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
