"""Offline, supervisor-owned installed VMware audit boundary and fault tests."""
import hashlib
import json
import os
import platform
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path

from controls import require, until
from lifecycle import STATE, UNIT, ready
from installed_dashboard import DASH, MONITOR, REPORT, USER, WATCH, WATCHER, identity, pid
from gp1_demo import runtime, storage
from gp1_demo.audit_ipc import LEDGER, ENDPOINT

WRITER = "aios-audit.service"
ACCOUNT = 61011
CHECK = Path("/var/lib/gp1-audit-check")
DB = LEDGER / "audit.sqlite3"
LOCK = LEDGER / "audit.lockout"
BACKUP = Path("/var/lib/gp1-verified-checkpoint")


def supervisor(*args):
    subprocess.run(["systemctl", *args], check=True, timeout=35)


def head():
    with closing(storage.connect(LEDGER, "audit", readonly=True)) as db:
        return db.execute("SELECT seq,hash FROM head WHERE singleton=1").fetchone()


def anchor(seq, digest):
    with closing(storage.connect(LEDGER, "audit", readonly=True)) as db:
        require(db.execute("SELECT hash FROM events WHERE id=?", (seq,)).fetchone()
                == (digest,) and storage.verify(LEDGER), "lost anchor")


def access():
    for uid, group, extra in ((MONITOR, 61007, [61008, 61010, 61013]), (WATCHER, 61008, [61007, 61012]),
                              (USER, 61010, []), (ACCOUNT, 61012, [61013])):
        subprocess.run([sys.executable, "-B", "-c", PERMISSIONS, DB, STATE, ENDPOINT, REPORT,
                        str(ACCOUNT), str(WATCHER), str(MONITOR)], check=True, timeout=6,
                       user=uid, group=group, extra_groups=extra)
    print("AIOS_AUDIT_DAC one_writer monitor_ui_private watcher_read_only writer_no_samples cgroup_denied")


PERMISSIONS = """
import os, socket, sys
from pathlib import Path
db, samples, channel, report = map(Path, sys.argv[1:5])
writer, watcher, monitor = map(int, sys.argv[5:])
me = os.geteuid()

def check(path, flag, allowed):
    try:
        fd = os.open(path, flag)
    except PermissionError:
        assert not allowed
    else:
        os.close(fd)
        assert allowed

check(db, os.O_RDONLY, me in (writer, watcher))
check(db, os.O_WRONLY, me == writer)
assert os.access(db.parent, os.W_OK) == (me == writer)
check(samples / 'samples.sqlite3', os.O_WRONLY, me == monitor)
if me == writer:
    check(samples / 'samples.sqlite3', os.O_RDONLY, False)
    check(report, os.O_WRONLY, False)
    check('/sys/fs/cgroup/cgroup.procs', os.O_WRONLY, False)
if me not in (monitor, writer):
    with socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET) as s:
        try:
            s.connect(str(channel))
        except PermissionError:
            pass
        else:
            raise RuntimeError("unexpected socket access")
"""


def reject_messages():
    """Check credentials independently of directory permissions and frame validation."""
    before = head()
    script = """
import socket, sys
with socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET) as s:
    s.settimeout(3)
    s.connect(sys.argv[1])
    s.sendall(sys.argv[2].encode())
    assert s.recv(256) == b'{"error":"denied"}'
"""
    for uid, body in [(USER, '{"op":"check"}'), (WATCHER, '{"op":"check"}'),
                      (MONITOR, '{"op":"reset"}'), (MONITOR, '{}'), (MONITOR, 'x'*32769),
                      (MONITOR, '{"op":"append","op":"check"}')]:
        subprocess.run([sys.executable, "-B", "-c", script, ENDPOINT, body],
                       user=uid, group=61013, extra_groups=[], check=True, timeout=6)
    anchor(*before)
    denials = storage.events(LEDGER)[:6]
    require(head()[0] == before[0] + 6
            and all(r["event"] == "submission_denied" for r in denials)
            and len({r["details"]["incident_id"] for r in denials}) == 6,
            "denial audit not isolated")
    print("AIOS_AUDIT_IPC wrong_peer_shared_group malformed duplicate oversized reset_denied denials_only")


def disrupted(run, owner):
    seq, digest = head()
    supervisor("kill", "--kill-whom=main", "--signal=STOP", WRITER)
    until(lambda: not ready(), 9)
    require(pid(WRITER) == owner and head() == (seq, digest), "unconfirmed append")
    require(not (STATE / "audit.sqlite3").exists(), "shadow ledger")
    print("AIOS_AUDIT_STALL unavailable no_local_copy no_optimistic_success")
    supervisor("kill", "--kill-whom=main", "--signal=KILL", WRITER)
    updated = until(lambda: ready(run), 45)
    require(identity(WRITER, ACCOUNT) != owner, "writer not replaced")
    anchor(seq, digest)
    require(head()[0] > seq, "no recovered append")
    print("AIOS_AUDIT_RECOVER new_writer fresh_run prior_hash")
    return updated


def corrupt():
    supervisor("stop", UNIT, WATCH, WRITER)
    require(storage.verify(LEDGER), "invalid backup")
    BACKUP.write_bytes(DB.read_bytes())
    BACKUP.chmod(0o600)
    with closing(sqlite3.connect(DB)) as db, db:
        require(db.execute("UPDATE events SET payload='{}' WHERE id=1").rowcount == 1, "no event")
    supervisor("start", WRITER)
    until(LOCK.exists, 15)
    require(not storage.verify(LEDGER) and not ENDPOINT.exists(), "corrupt history admitted")
    print("AIOS_AUDIT_TAMPER modified_event latched no_listener")


def restore():
    require(LOCK.exists() and not ENDPOINT.exists() and not ready(), "lockout lost")
    require(not storage.verify(LEDGER), "lockout ignored")
    print("AIOS_AUDIT_LOCK new_boot still_blocked")
    supervisor("stop", UNIT, WATCH, WRITER)
    proof = DB.with_name("suspect.sqlite3")
    require(not proof.exists(), "evidence collision")
    DB.rename(proof)
    DB.write_bytes(BACKUP.read_bytes())
    os.chown(DB, ACCOUNT, 61012)
    DB.chmod(0o640)
    require(hashlib.sha256(DB.read_bytes()).digest() == hashlib.sha256(BACKUP.read_bytes()).digest()
            and LOCK.exists() and not storage.verify(LEDGER), "review gate lost")
    LOCK.rename(CHECK.with_suffix(".reviewed"))
    require(storage.verify(LEDGER), "recovered chain invalid")
    supervisor("reset-failed", WRITER, UNIT)
    supervisor("start", UNIT)
    print("AIOS_AUDIT_REVIEW backup_checked evidence_saved manual_reopen")


def main():
    require(os.geteuid() == 0 and platform.freedesktop_os_release()["VERSION_ID"] == "26.10"
            and "VMware" in Path("/sys/class/dmi/id/sys_vendor").read_text()
            and set(os.listdir("/sys/class/net")) == {"lo"}
            and Path("/proc/self/cgroup").read_text().strip().endswith("/gp1-boot-probe.service")
            and STATE.is_mount()
            and subprocess.check_output(["findmnt", "-n", "-o", "FSTYPE", "/"],
                                        text=True).strip() == "ext4", "wrong fixture")
    boot = runtime.BOOT.read_text().strip()
    old = json.loads(CHECK.read_text()) if CHECK.exists() else {}
    phase = old.get("next", "initial")
    require(old.get("boot") != boot and phase in ("initial", "verify", "locked"), "unexpected phase")
    print("AIOS_AUDIT_V1", phase)
    if phase == "locked":
        restore()
    run = until(lambda: ready(old.get("run")), 55)
    require(storage.window(STATE)[0]["boot"] == boot and not (STATE / "audit.sqlite3").exists(),
            "bad startup")
    ids = [identity(unit, uid) for unit, uid in ((UNIT, MONITOR), (WATCH, WATCHER),
                                                 (DASH, USER), (WRITER, ACCOUNT))]
    require(len(set(ids)) == 4 and DB.stat().st_uid == ACCOUNT
            and DB.stat().st_mode & 0o777 == 0o640 and LEDGER.stat().st_uid == ACCOUNT,
            "roles or database")
    print("AIOS_AUDIT_ROLES four_uids no_caps no_new_privileges observer_only")
    access()
    if old:
        anchor(old["seq"], old["digest"])
        print("AIOS_AUDIT_BOOT fresh_run prior_anchor")
    if phase == "initial":
        reject_messages()
        run = disrupted(run, ids[-1])
    records = storage.events(LEDGER)
    require(any(row["event"] == "start" and row["details"]["run"] == run
                and row["details"]["producer_uid"] == MONITOR for row in records)
            and storage.verify(LEDGER) and not (STATE / "permit").exists()
            and not (REPORT.parent / "permit").exists(), "admission evidence")
    print("AIOS_AUDIT_OK verified attributed no_permit")
    if phase == "verify":
        corrupt()
    seq, digest = head()
    CHECK.write_text(json.dumps(dict(boot=boot, seq=seq, digest=digest, run=run,
                                    next={"initial":"verify","verify":"locked","locked":"done"}[phase])))
    os.sync()
    print("AIOS_AUDIT_OFF", phase)
    subprocess.run(["systemctl", "--no-block", "poweroff"], check=True)


if __name__ == "__main__":
    main()
