"""Guest-only, bounded cgroup v2 integration test for the diskless VMware launcher."""
import json
import os
import platform
import sqlite3
import subprocess
import sys
import time
import traceback
from pathlib import Path

CG = Path("/sys/fs/cgroup")
APP = Path("/opt/aios")
POLICY, ACT, GID = 61001, 61002, 61003
BASE = Path("/run/aios-validation")


def require(ok, why):
    if not ok:
        raise RuntimeError(why)


def until(fn, timeout=16):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if result := fn():
            return result
        time.sleep(.025)
    raise TimeoutError(str(fn))


def directory(path, uid, mode):
    path.mkdir()
    os.chown(path, uid, GID)
    path.chmod(mode)
    return path


def trial(resource, fault):
    tag = resource + ("-fault" if fault else "-normal")
    group = root / ("aios-lab-" + tag)
    group.mkdir()
    state = directory(BASE / tag, POLICY, 0o700)
    permits = directory(BASE / (tag+"-health"), POLICY, 0o750)
    private = directory(BASE / (tag+"-actor"), ACT, 0o750)
    permit = permits / "permit"
    sock = private / "actuator.sock"
    journal = private / "leases.log"
    pending = private / "pending"
    children = []

    def start(uid, *cmd):
        p = subprocess.Popen(cmd, user=uid, group=GID, extra_groups=[], env=dict(os.environ, HOME=str(state if uid==POLICY else private)), stdin=subprocess.DEVNULL)
        children.append(p)
        return p

    try:
        target = start(POLICY, "/bin/sleep", "70")
        (group / "cgroup.procs").write_text(str(target.pid))
        ticks = Path(f"/proc/{target.pid}/stat").read_text().rsplit(")",1)[1].split()[19]
        name, value, lo, hi = {
            "cpu": ("cpu.weight", 150, 90, 160),
            "memory": ("memory.high", 134217728, 67108864, 268435456),
            "io": ("io.weight", 150, 90, 160),
        }[resource]
        control = group / name
        device = "-"
        if resource == "io":
            device = Path("/sys/block/sda/dev").read_text().strip()
            print("AIOS_IO_DEFAULT",control.read_text().strip(), device)
            (CG / "io.cost.qos").write_text(f"{device} enable=1\n")
            print("AIOS_COST", (CG / "io.cost.qos").read_text().strip())
            control.write_text(f"{device} 100\n")
        def read():
            if resource == "io":
                return next(line.split()[1] for line in control.read_text().splitlines()
                            if line.split()[0] == device)
            return control.read_text().strip()
        original = read()
        print("AIOS_START", tag, name, original)
        require(original != str(value), "unchanged target")
        os.chown(control, ACT, GID)
        actor = start(ACT, "./aios-actuator", "--lab", private, permit, str(POLICY), group,
                      str(target.pid), ticks, resource, str(lo), str(hi), device)
        until(sock.exists)
        svc = [sys.executable, "-B", "-m", "gp1_demo.service"]
        proposal = state / "proposal.json"
        collector = start(POLICY, *svc, "collect", "--home", state, "--export", "--pid",
                          str(target.pid), "--proposal", proposal, "--actuator", sock,
                          "--interval", "0.4", "--count", "30")
        features = state / "features.json"
        until(features.exists)
        watcher = start(POLICY, *svc, "watch", "--home", state, "--permit-dir", permits)
        until(permit.exists)
        old = features.read_bytes()
        until(lambda: features.read_bytes() != old)
        sample = json.loads(features.read_bytes())
        request = {k:sample[k] for k in ("version","run","mono_ns")}
        request.update(resource=resource, value=value, pid=target.pid, start_ticks=int(ticks))
        proposal.write_text(json.dumps(request))
        until(lambda: read() == str(value), 4)
        seen = time.monotonic_ns()
        print("AIOS_APPLIED",tag,read())
        if fault:
            # Damage only the audit fixture in this new guest trial.
            with sqlite3.connect(state/"audit.sqlite3") as db:
                require(db.execute("UPDATE events SET payload='{}' WHERE id=1").rowcount == 1,"fault")
            until(lambda: not permit.exists(), 1.7)
            revoked = time.monotonic_ns()
        until(lambda: read() == original and not pending.exists(), 4)
        restored = time.monotonic_ns()
        log = journal.read_text()
        require("VERIFIED " in log and "RESTORED " in log and
                ("completed=false" if fault else "completed=true") in log, log)
        require(not fault or restored-seen < 2_000_000_000, "late recovery")
        result = dict(resource=resource, control=name, device=device, initial=original,
                      applied=str(value), restored=read(), fault=fault,
                      observed_ms=round((restored-seen)/1e6,1),
                      revoke_to_restore_ms=round((restored-revoked)/1e6,1) if fault else None,
                      journal_clear=not pending.exists())
        print("AIOS_RESULT", json.dumps(result,separators=(",",":")))
    finally:
        for proc in reversed(children):
            if proc.poll() is None:
                proc.terminate()
            proc.wait(timeout=5)
        group.rmdir()


if __name__ == "__main__":
    require(os.geteuid()==0 and "aios.smoke" in Path("/proc/cmdline").read_text().split()
            and platform.freedesktop_os_release()["VERSION_ID"]=="26.10"
            and "VMware" in Path("/sys/class/dmi/id/sys_vendor").read_text()
            and set(os.listdir("/sys/class/net"))=={"lo"}
            and Path("/sys/block/sda/size").read_text().strip()=="1048576", "wrong guest")
    rel = Path("/proc/self/cgroup").read_text().strip().split("::")[1]
    require(rel.endswith("/aios-smoke.service"),"wrong unit")
    root = CG / rel.lstrip("/")
    directory(BASE, 0, 0o755)
    supervisor = root / "supervisor"
    supervisor.mkdir()
    (supervisor / "cgroup.procs").write_text(str(os.getppid()))
    (supervisor / "cgroup.procs").write_text(str(os.getpid()))
    print("AIOS_CONTROLLERS",(root/"cgroup.controllers").read_text().strip())
    (root/"cgroup.subtree_control").write_text("+cpu +memory +io")
    failures = []
    for resource in ["cpu","memory","io"]:
        for fault in [False,True]:
            try:
                trial(resource, fault)
            except Exception:
                traceback.print_exc()
                failures.append([resource, fault])
    require(not failures, str(failures))
    print("AIOS_CONTROL_PASS")

    if "aios.study" in Path("/proc/cmdline").read_text().split():
        import study
        study.suite(sys.modules[__name__])
