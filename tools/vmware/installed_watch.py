"""Two cold boots of the offline installed VMware observation profile."""
import json
import os
import platform
import subprocess
import sys
from contextlib import closing
from pathlib import Path
from urllib.request import urlopen

from controls import require, until
from gp1_demo.audit_ipc import LEDGER
from lifecycle import STATE, UNIT, ready
from gp1_demo import runtime, storage

WATCH = "aios-watchdog.service"
CHECK = Path("/var/lib/gp1-watch-check")
REPORT = runtime.REPORT
MONITOR, WATCHER = 61004, 61006


def pid(unit):
    return int(subprocess.check_output(["systemctl", "show", "-p", "MainPID", "--value", unit]))


def identity(unit, uid):
    current = pid(unit)
    fields = Path(f"/proc/{current}/status").read_text().splitlines()
    require(current > 1 and Path(f"/proc/{current}").stat().st_uid == uid
            and "CapEff:\t0000000000000000" in fields and "NoNewPrivs:\t1" in fields,
            "unexpected service credentials")
    return current


def probe(user, group, extra, paths):
    subprocess.run([sys.executable, "-B", "-c", """
import os, sys
for path in sys.argv[1:]:
    try:
        fd = os.open(path, os.O_WRONLY)
    except PermissionError:
        continue
    os.close(fd)
    raise SystemExit("write access granted")
""", *paths], user=user, group=group, extra_groups=[extra], check=True, timeout=5)


def state():
    with urlopen("http://127.0.0.1:8765/api/status", timeout=2) as response:
        data = json.load(response)
    require(data["mode"] == "OBSERVE_ONLY", "mode changed")
    return data["state"]


def fault(unit, signal):
    subprocess.run(["systemctl", "kill", "--kill-whom=main", "--signal=" + signal, unit],
                   check=True, timeout=6)


def main():
    require(os.geteuid() == 0 and platform.freedesktop_os_release()["VERSION_ID"] == "26.10"
            and "VMware" in Path("/sys/class/dmi/id/sys_vendor").read_text()
            and set(os.listdir("/sys/class/net")) == {"lo"}
            and Path("/proc/self/cgroup").read_text().strip().endswith("/gp1-boot-probe.service")
            and STATE.is_mount()
            and subprocess.check_output(["findmnt", "-n", "-o", "FSTYPE", "/"],
                                        text=True).strip() == "ext4", "wrong fixture")
    boot = runtime.BOOT.read_text().strip()
    prior = json.loads(CHECK.read_text()) if CHECK.exists() else None
    require(not prior or (prior["boot"] != boot and not prior["done"]), "unexpected boot")
    run = until(lambda: ready(prior["run"] if prior else None), 45)
    require(storage.window(STATE)[0]["boot"] == boot and storage.verify(LEDGER), "bad startup")
    collector = identity(UNIT, MONITOR)
    watcher = identity(WATCH, WATCHER)
    print("AIOS_WATCH_V1", "return" if prior else "first", "distinct_uids no_caps observer_only")
    require(REPORT.stat().st_uid == WATCHER and STATE.stat().st_uid == MONITOR, "role owner")
    probe(WATCHER, 61008, 61007, [STATE / n for n in
          ("samples.sqlite3", "collector.lock")] + [LEDGER / "audit.sqlite3"] + ["/sys/fs/cgroup/cgroup.procs"])
    probe(MONITOR, 61007, 61008, [REPORT, "/sys/fs/cgroup/cgroup.procs"])
    for folder, user, group, extra in ((STATE, WATCHER, 61008, 61007),
                                       (REPORT.parent, MONITOR, 61007, 61008)):
        result = subprocess.run([sys.executable, "-B", "-c",
                                 "import os,sys;sys.exit(os.access(sys.argv[1],os.W_OK))", folder],
                                user=user, group=group, extra_groups=[extra])
        require(result.returncode == 0, "cross-role directory writable")
    print("AIOS_WATCH_ACCESS stores_lock_read_only heartbeat_protected cgroup_denied")
    if not prior:
        fault(WATCH, "STOP")
        until(lambda: state() == "watchdog_missing", 8)
        require(pid(UNIT) == collector and pid(WATCH) == watcher, "unexpected restart")
        print("AIOS_WATCH_STALL expired observer_only collector_alive")
        fault(WATCH, "KILL")
        until(lambda: ready() == run, 22)
        watcher2 = identity(WATCH, WATCHER)
        require(watcher2 != watcher and pid(UNIT) == collector, "watchdog recovery")
        print("AIOS_WATCH_RECOVER new_watcher same_run fresh_health")
        fault(UNIT, "KILL")
        until(lambda: json.loads(REPORT.read_text())["state"] != "ready", 4)
        run = until(lambda: ready(run), 40)
        require(identity(UNIT, MONITOR) != collector and identity(WATCH, WATCHER) == watcher2
                and json.loads(REPORT.read_text())["run"] == run, "collector recovery")
        print("AIOS_COLLECT_RECOVER dead_run_rejected new_run same_watcher")
    with closing(storage.connect(LEDGER, "audit", readonly=True)) as db:
        if prior:
            require(db.execute("SELECT hash FROM events WHERE id=?", (prior["seq"],)).fetchone()
                    == (prior["digest"],), "audit anchor lost")
            print("AIOS_WATCH_REBOOT fresh_boot fresh_run prior_anchor")
        seq, digest = db.execute("SELECT seq,hash FROM head").fetchone()
    require(storage.verify(LEDGER) and not (STATE / "permit").exists()
            and not (REPORT.parent / "permit").exists(), "audit or permit")
    CHECK.write_text(json.dumps(dict(seq=seq, digest=digest, boot=boot, run=run, done=bool(prior))))
    os.sync()
    print("AIOS_WATCH_OK audit_valid no_permit")
    subprocess.run(["systemctl", "--no-block", "poweroff"], check=True)


if __name__ == "__main__":
    main()
