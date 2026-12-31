"""Cold-boot probe for a disposable, serial-witnessed installed VMware observer."""
import json
import os
import platform
import shutil
import subprocess
import time
from pathlib import Path

from controls import require, until
from lifecycle import STATE, UNIT, ready
from installed_audit import (ACCOUNT, BACKUP, CHECK, DB, ENDPOINT, LEDGER, LOCK,
                             WATCH, WRITER, anchor, head, supervisor)
from installed_dashboard import MONITOR, REPORT, get
from gp1_demo import checkpoint, runtime, storage
from gp1_demo.incident import STEPS

OLDER = CHECK.with_suffix(".older")


def trace(run):
    until(lambda: storage.window(STATE)[0].get("incident") is None)
    supervisor("kill", "--kill-whom=main", "--signal=STOP", WATCH)
    try:
        def exposed():
            code, data = get("/api/status")
            if code == 200:
                frame = json.loads(data)
                if frame.get("incident", {}).get("stage") == "fallback":
                    require(frame["state"] == "watchdog_missing" and frame["mode"] == "OBSERVE_ONLY",
                            "wrong fallback")
                    return frame["incident"]

        event = until(exposed)
        require(event["run"] == run and event["reason"] == "watchdog_missing", "unrelated cause")
    finally:
        supervisor("kill", "--kill-whom=main", "--signal=CONT", WATCH)
    until(ready)
    key = event["incident_id"]

    def recovered():
        code, data = get("/api/audit")
        if code == 200:
            rows = [r for r in reversed(json.loads(data))
                    if r["details"].get("incident_id") == key]
            if len(rows) == 4:
                return rows

    rows = until(recovered)
    require([r["details"]["stage"] for r in rows] == list(STEPS)
            and rows[2]["audit_seq"] == event["audit_seq"], "incomplete trace")
    for row in rows:
        fields = row["details"]
        require(fields["run"] == run and fields["producer_uid"] == MONITOR
                and fields["reason"] == event["reason"] and fields["mode"] == "OBSERVE_ONLY",
                "wrong attribution")
        anchor(row["audit_seq"], row["audit_hash"])
    for row in (rows[2], rows[3]):
        require(any(str(f["mono_ns"]) == row["details"]["source_ns"]
                    and f.get("incident", {}).get("audit_seq") == row["audit_seq"]
                    for f in storage.window(STATE, 30)), "lost evidence")
    print("AIOS_INC_TRACE watchdog_missing detected denied fallback recovered same_id samples status audit hashes")


def stop():
    supervisor("stop", UNIT, WATCH, WRITER)
    until(lambda: not ready(), 7)
    require(not (STATE / "audit.sqlite3").exists(), "shadow ledger")


def rollback():
    stop()
    require(storage.verify(LEDGER) and head()[0] > 0, "backup rejected")
    verified = head()
    shutil.copyfile(DB, BACKUP)
    BACKUP.chmod(0o600)
    DB.write_bytes(OLDER.read_bytes())
    require(storage.verify(LEDGER), "rollback is not internally consistent")
    supervisor("start", WRITER)
    until(LOCK.exists)
    require(not ENDPOINT.exists(), "admitted old ledger")
    print("AIOS_INC_ROLLBACK valid_prefix rejected latched no_listener")
    return verified


def review():
    require(LOCK.exists() and not ENDPOINT.exists() and not ready(), "lost latch")
    stop()
    LOCK.rename(CHECK.with_suffix(".first"))
    require(storage.verify(LEDGER), "prefix rejected locally")
    supervisor("reset-failed", WRITER)
    supervisor("start", WRITER)
    until(LOCK.exists)
    require(not ENDPOINT.exists(), "lost independent lockout")
    print("AIOS_INC_RECHECK cold_boot latch_removed external_rejection")
    stop()
    DB.rename(CHECK.with_suffix(".suspect"))
    shutil.copyfile(BACKUP, DB)
    os.chown(DB, ACCOUNT, LEDGER.stat().st_gid)
    DB.chmod(0o640)
    require(LOCK.exists() and DB.read_bytes() == BACKUP.read_bytes(), "backup mismatch")
    checkpoint.Witness.installed().confirm(*head())
    LOCK.rename(CHECK.with_suffix(".reviewed"))
    require(storage.verify(LEDGER), "bad restored chain")
    supervisor("reset-failed", WRITER, UNIT)
    supervisor("start", UNIT)
    print("AIOS_INC_REVIEW evidence_saved exact_host_head restored")


def main():
    require(os.geteuid() == 0 and platform.freedesktop_os_release()["VERSION_ID"] == "26.10"
            and "VMware" in Path("/sys/class/dmi/id/sys_vendor").read_text()
            and set(os.listdir("/sys/class/net")) == {"lo"}
            and Path("/proc/self/cgroup").read_text().strip().endswith("/gp1-boot-probe.service")
            and STATE.is_mount() and checkpoint.KEY.is_file()
            and subprocess.check_output(["findmnt", "-n", "-o", "FSTYPE", "/"],
                                        text=True).strip() == "ext4", "wrong fixture")
    boot = runtime.BOOT.read_text().strip()
    old = json.loads(CHECK.read_text()) if CHECK.exists() else {}
    phase = old.get("next", "trace")
    phases = ["trace", "offline", "resume", "review", "done"]
    require(old.get("boot") != boot and phase in phases[:-1], "wrong phase")
    print("AIOS_INC_V1", phase)
    if phase == "offline":
        time.sleep(12)
        require(not ready() and not ENDPOINT.exists(), "listener while offline")
        require(not LOCK.exists() and storage.verify(LEDGER), "timeout treated as conflict")
        require(list(head()) == old["head"], "offline head changed")
        stop()
        print("AIOS_INC_OUTAGE no_receipt no_listener unchanged no_local_fallback")
    else:
        if phase == "review":
            review()
        run = until(lambda: ready(old.get("run")), 52)
        require(storage.window(STATE)[0]["boot"] == boot and storage.verify(LEDGER)
                and not (STATE / "permit").exists() and not (REPORT.parent / "permit").exists(),
                "unsafe admission")
        if old:
            anchor(*old["head"])
            until(lambda: head()[0] > old["head"][0])
            print("AIOS_INC_LIVE new_run prior_hash verified no_permit", phase)
        if phase == "trace":
            stop()
            shutil.copyfile(DB, OLDER)
            OLDER.chmod(0o600)
            supervisor("start", UNIT)
            prior = run
            run = until(lambda: ready(prior), 45)
            trace(run)
            # Quiesce producers before saving the comparison point. Shutdown
            # can otherwise append a final, legitimately witnessed stop.
            stop()
            checkpoint.Witness.installed().confirm(*head())
        if phase == "resume":
            old.update(head=rollback())
        old.update(run=run)
    if phase != "resume":
        old.update(head=head())
    old.update(boot=boot, next=phases[phases.index(phase)+1])
    CHECK.write_text(json.dumps(old))
    os.sync()
    print("AIOS_INC_OFF", phase)
    subprocess.run(["systemctl", "--no-block", "poweroff"], check=True)


if __name__ == "__main__":
    main()
