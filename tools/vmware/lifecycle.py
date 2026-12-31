"""Faults for the offline Ubuntu live launcher. Never fill the root filesystem."""
import errno
import json
import os
import platform
import subprocess
import sys
from contextlib import closing
from pathlib import Path
from urllib.request import urlopen

from controls import require, until
from gp1_demo import storage
from gp1_demo.audit_ipc import LEDGER

UNIT = "aios-monitor.service"
STATE = Path("/var/lib/aios")


def install_observer():
    """Provision the installed role boundary inside the guarded live guest."""
    for group in ("aios-input", "aios-report", "aios-view", "aios-ledger", "aios-submit"):
        subprocess.run(["groupadd", "--system", group], check=True)
    for user, uid in (("aios", "61004"), ("aios-watch", "61006"), ("aios-dashboard", "61009"),
                       ("aios-audit", "61011")):
        subprocess.run(["useradd", "-M", "-U", "-u", uid, "-s", "/usr/sbin/nologin", user],
                       check=True)
    for conf in ("aios-view.conf", "aios-submit.conf"):
        subprocess.run(["systemd-tmpfiles", "--create", str(Path(conf).resolve())], check=True)
    subprocess.run(["install", "-m", "644", UNIT, "aios-watchdog.service", "aios-dashboard.service",
                    "aios-audit.service",
                    "/etc/systemd/system/"], check=True)
    subprocess.run(["systemctl", "daemon-reload"], check=True)


def provision_ledger(directory):
    """Exclusive to a newly created guest configuration, before service start."""
    import grp
    import pwd
    role = pwd.getpwnam("aios-audit")
    group = grp.getgrnam("aios-ledger")
    directory.mkdir(mode=0o750)
    os.chown(directory, role.pw_uid, group.gr_gid)
    directory.chmod(0o750)
    subprocess.run([sys.executable, "-B", "-c",
                    "import sys,os; from gp1_demo import storage; os.umask(0o027); "
                    "storage.init_ledger(sys.argv[1])", str(directory)],
                   user=role.pw_uid, group=group.gr_gid, extra_groups=[], check=True)


def ctl(action, *args):
    return subprocess.check_output(["systemctl", action, *args, UNIT], text=True,
                                   timeout=30).strip()


def prop(name):
    return ctl("show", "--value", "-p", name)


def ready(previous=None):
    try:
        with urlopen("http://127.0.0.1:8765/api/status", timeout=1) as response:
            frame = json.load(response)
    except OSError:
        return False
    require(frame["mode"] == "OBSERVE_ONLY", "unexpected mode")
    return frame["state"] == "ready" and frame["run"] != previous and frame["run"]


def check_state(run):
    require(prop("ActiveState") == "active" and storage.verify(LEDGER), "unit or audit")
    require(STATE.stat().st_uid == 61004 and STATE.stat().st_mode & 0o777 == 0o750, "owner")
    require(json.loads((STATE / "features.json").read_text())["run"] == run, "stale export")
    require(not (STATE / "permit").exists(), "observer permit")
    for name in ("audit", "samples"):
        with closing(storage.connect(LEDGER if name == "audit" else STATE, name, readonly=True)) as db:
            require(db.execute("PRAGMA integrity_check").fetchall() == [("ok",)], name)


def recover(previous):
    run = until(lambda: ready(previous), 35)
    until(lambda: json.loads((STATE / "features.json").read_text())["run"] == run)
    check_state(run)
    return run


def interrupt_writer():
    # Force a dirty page to spill before the guest writer dies. No commit.
    cmd = ["runuser", "-u", "aios-audit", "--", sys.executable, "-B", "-c", """
import os, signal, sqlite3
db = sqlite3.connect('file:/var/lib/aios-journal/audit.sqlite3?mode=rw', uri=True)
assert db.execute('PRAGMA journal_mode').fetchone()[0] == 'delete'
db.execute('PRAGMA cache_size=2')
db.execute('BEGIN IMMEDIATE')
db.execute('UPDATE events SET payload=zeroblob(262144) WHERE id=1')
os.kill(os.getpid(), signal.SIGKILL)
"""]
    writer = subprocess.run(cmd, timeout=12)
    require(writer.returncode in (-9, 137), "writer survived")
    journal = LEDGER / "audit.sqlite3-journal"
    require(journal.stat().st_size > 512 and any(journal.read_bytes()[:8]), "no hot journal")
    ctl("start")
    recover(None)
    require(not journal.exists(), "journal still hot")
    ctl("stop")
    print("AIOS_JOURNAL writer_killed rollback_verified chain_verified")


def exercise():
    ctl("start")
    first = recover(None)
    require(prop("User") == "aios" and prop("NoNewPrivileges") == "yes", "unit profile")
    ctl("restart")
    second = recover(first)
    require(any(e["event"] == "stop" and e["details"]["run"] == first
                for e in storage.events(LEDGER)), "missing orderly stop")
    print("AIOS_RESTART fresh_run clean_stop observe_only")
    before = int(prop("NRestarts"))
    ctl("kill", "--kill-whom=main", "--signal=SIGKILL")
    third = recover(second)
    require(int(prop("NRestarts")) == before + 1, "restart count")
    print("AIOS_CRASH automatic_restart fresh_run audit_verified")

    # Use all free blocks of this guest-only 32 MiB mount. Keep the log outside.
    ballast = STATE / "ballast"
    require(STATE.is_mount() and subprocess.check_output(
        ["findmnt", "-no", "FSTYPE", "--mountpoint", STATE], text=True).strip() == "ext4"
        and 0 < os.statvfs(STATE).f_blocks * os.statvfs(STATE).f_frsize <= 32 * 1024**2,
        "wrong ext4 test mount")
    with closing(storage.connect(LEDGER, "audit", readonly=True)) as db:
        baseline = db.execute("SELECT seq,hash FROM head").fetchone()
    with ballast.open("xb") as out:
        info = os.statvfs(STATE)
        try:
            os.posix_fallocate(out.fileno(), 0, info.f_bavail * info.f_frsize)
        except OSError as exc:
            if exc.errno != errno.ENOSPC:
                raise
            # ext4 may reserve extra blocks for metadata on a large allocation.
            with ballast.open("ab", buffering=0) as tail:
                for _ in range(info.f_blocks):
                    if not os.statvfs(STATE).f_bavail:
                        break
                    tail.write(bytes(info.f_frsize))
                    os.fsync(tail.fileno())
        require(os.statvfs(STATE).f_bavail == 0, "free blocks remain")
    try:
        until(lambda: prop("ActiveState") in ("activating", "failed"), 12)
        require(prop("Result") == "exit-code", "expected failed write")
        require(prop("ExecMainStatus") == "75", "missing capacity diagnostic")
        until(lambda: int(prop("NRestarts")) >= before + 2, 15)
        until(lambda: prop("ActiveState") in ("activating", "failed"))
        require(prop("ExecMainStatus") == "75" and not ready(), "unexpected retry result")
        print("AIOS_FULL zero_free failed_write retry_denied")
    finally:
        ballast.unlink()
    recover(third)
    with closing(storage.connect(LEDGER, "audit", readonly=True)) as db:
        require(db.execute("SELECT hash FROM events WHERE id=?", (baseline[0],)).fetchone()
                == (baseline[1],), "audit history replaced")
    ctl("stop")
    require(prop("ActiveState") == "inactive" and storage.verify(LEDGER), "shutdown")
    print("AIOS_RECOVER fresh_run intact_chain clean_shutdown")


if __name__ == "__main__":
    require(os.geteuid() == 0 and "aios.smoke" in Path("/proc/cmdline").read_text().split()
            and platform.freedesktop_os_release()["VERSION_ID"] == "26.10"
            and "VMware" in Path("/sys/class/dmi/id/sys_vendor").read_text()
            and set(os.listdir("/sys/class/net")) == {"lo"}
            and Path("/sys/block/sda/size").read_text().strip() == "1048576"
            and Path("/proc/self/cgroup").read_text().strip().endswith("/aios-smoke.service"),
            "wrong guest")
    install_observer()
    provision_ledger(LEDGER)
    STATE.mkdir()
    image = Path("/run/aios-lifecycle.ext4")
    with image.open("xb") as out:
        os.posix_fallocate(out.fileno(), 0, 32 * 1024**2)
    subprocess.run(["mkfs.ext4", "-q", "-m", "0", image], check=True)
    subprocess.run(["mount", "-o", "loop,nodev,nosuid,noexec", image, STATE], check=True)
    import grp
    os.chown(STATE, 61004, grp.getgrnam("aios-input").gr_gid)
    STATE.chmod(0o750)
    try:
        exercise()
        interrupt_writer()
    finally:
        ctl("stop")
        subprocess.run(["journalctl", "-u", UNIT, "-n", "60", "--no-pager", "-o", "cat"])
