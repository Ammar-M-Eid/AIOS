"""Two cold boots of the offline installed VMware observation profile."""
import json
import os
import platform
import socket
import subprocess
import sys
from contextlib import closing
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from controls import require, until
from gp1_demo.audit_ipc import LEDGER
from lifecycle import STATE, UNIT, ready
from gp1_demo import runtime, storage

WATCH = "aios-watchdog.service"
CHECK = Path("/var/lib/gp1-dashboard-check")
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



DASH = "aios-dashboard.service"
VIEW = Path("/run/aios-view")
USER, GROUP = 61009, 61010
READ_ONLY = """
import os, signal, socket, sys
from pathlib import Path

def denied(action, *args):
    try:
        action(*args)
    except PermissionError:
        return
    raise RuntimeError("permission granted")

view, state, report, sock, *other = sys.argv[1:]
assert Path(view).read_bytes()
denied(os.open, view, os.O_WRONLY)
assert not os.access(Path(view).parent, os.W_OK)
for filename in ("audit.sqlite3", "samples.sqlite3", "collector.lock", "features.json"):
    for flag in (os.O_RDONLY, os.O_WRONLY):
        denied(os.open, Path(state) / filename, flag)
denied(os.open, "/var/lib/aios-journal/audit.sqlite3", os.O_RDONLY)
denied(os.open, "/var/lib/aios-journal/audit.sqlite3", os.O_WRONLY)
denied(os.open, report, os.O_WRONLY)
denied(os.open, report, os.O_RDONLY)
denied(os.open, "/sys/fs/cgroup/cgroup.procs", os.O_WRONLY)
for pid in other:
    denied(os.kill, int(pid), 0)
with socket.socket(socket.AF_UNIX) as s:
    denied(s.connect, sock)
"""


def fault(unit, signal):
    require(unit in (DASH, UNIT, WATCH) and signal in ("STOP", "KILL"), "unexpected fault")
    subprocess.run(["systemctl", "kill", "--kill-whom=main", "--signal=" + signal, unit],
                   check=True, timeout=6)


def check_access(collector, watcher):
    fixture = Path("/run/gp1-control-probe")
    fixture.mkdir(mode=0o700)
    with socket.socket(socket.AF_UNIX) as listener:
        sock = fixture / "control.sock"
        listener.bind(str(sock))
        listener.listen(1)
        subprocess.run([sys.executable, "-B", "-c", READ_ONLY, VIEW / "view.json", STATE, REPORT,
                        sock, str(collector), str(watcher)], user=USER, group=GROUP,
                       extra_groups=[], check=True, timeout=5)
    for uid, gid, memberships in ((USER, GROUP, []), (WATCHER, 61008, [61007])):
        subprocess.run([sys.executable, "-B", "-c",
                        "import os;assert not os.access('/run/aios-view', os.W_OK)"],
                       user=uid, group=gid, extra_groups=memberships, check=True, timeout=4)
    print("AIOS_VIEW_ACCESS snapshot_read_only stores_private report_private signal_denied cgroup_denied socket_denied")


def get(route, method="GET"):
    try:
        with urlopen(Request("http://127.0.0.1:8765" + route, method=method), timeout=2) as reply:
            return reply.status, reply.read()
    except HTTPError as exc:
        exc.close()
        return exc.code, b""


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
    dashboard = identity(DASH, USER)
    require(len({MONITOR, WATCHER, USER}) == 3 and VIEW.stat().st_uid == MONITOR
            and (VIEW / "view.json").stat().st_gid == GROUP, "wrong roles")
    print("AIOS_DASH_V1", "return" if prior else "first", "three_uids no_caps observe_only")
    check_access(collector, watcher)
    for path in ("/", "/api/status", "/api/history", "/api/audit", "/api/capabilities"):
        code, payload = get(path)
        require(code == 200 and payload, "missing public route")
        if path.startswith("/api/"):
            require(json.loads(payload) is not None, "invalid projection")
        for method in ("POST", "PUT", "DELETE"):
            require(get(path, method)[0] in (405, 501), "write method admitted")
    require(get("/api/approve")[0] == 404 and get("/api/control")[0] == 404, "action route")
    print("AIOS_VIEW_ROUTES five_reads fifteen_writes_denied no_control")
    if not prior:
        fault(DASH, "KILL")
        until(lambda: ready() == run, 30)
        require(identity(DASH, USER) != dashboard and pid(UNIT) == collector
                and pid(WATCH) == watcher, "dashboard exit propagated")
        print("AIOS_VIEW_RECOVER new_dashboard collector_and_watch_unchanged")
        dashboard = pid(DASH)
        fault(UNIT, "STOP")
        until(lambda: get("/api/status")[0] == 503, 9)
        for route in ("/api/history", "/api/audit", "/api/capabilities"):
            require(get(route)[0] == 503, "expired view served")
        require(get("/")[0] == 200, "lost offline UI")
        print("AIOS_VIEW_STALE all_data_closed ui_alive")
        fault(UNIT, "KILL")
        run = until(lambda: ready(run), 40)
        require(pid(DASH) == dashboard and pid(WATCH) == watcher
                and identity(UNIT, MONITOR) != collector, "collector recovery")
        print("AIOS_VIEW_FRESH new_collector same_dashboard same_watcher")
        fault(WATCH, "KILL")
        until(lambda: json.loads(get("/api/status")[1])["state"] == "watchdog_missing", 6)
        until(lambda: ready() == run, 22)
        require(identity(WATCH, WATCHER) != watcher and pid(DASH) == dashboard,
                "watchdog recovery")
        print("AIOS_VIEW_HEALTH expired recovered same_dashboard")
    with closing(storage.connect(LEDGER, "audit", readonly=True)) as db:
        if prior:
            require(db.execute("SELECT hash FROM events WHERE id=?", (prior["seq"],)).fetchone()
                    == (prior["digest"],), "audit anchor lost")
            print("AIOS_VIEW_REBOOT fresh_boot fresh_run prior_anchor")
        seq, digest = db.execute("SELECT seq,hash FROM head").fetchone()
    require(storage.verify(LEDGER) and not (STATE / "permit").exists()
            and not (REPORT.parent / "permit").exists(), "audit or permit")
    CHECK.write_text(json.dumps(dict(seq=seq, digest=digest, boot=boot, run=run, done=bool(prior))))
    os.sync()
    print("AIOS_VIEW_OK audit_valid no_permit")
    subprocess.run(["systemctl", "--no-block", "poweroff"], check=True)


if __name__ == "__main__":
    main()
