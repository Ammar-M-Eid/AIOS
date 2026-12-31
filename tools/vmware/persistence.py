"""Three-boot offline fixture. Only a dedicated, initially blank VMware disk."""
import json
import os
import platform
import sqlite3
import subprocess
import time
from contextlib import closing
from pathlib import Path

import controls as lab
from controls import require, until
from gp1_demo.audit_ipc import LEDGER
from lifecycle import UNIT, STATE, ctl, install_observer, prop, provision_ledger, recover
from gp1_demo import storage

DISK = Path("/dev/sda")
ROOT = Path("/run/aios-persistent")
BOOT = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
MARKER = ROOT / "checkpoint"
ACTOR = ROOT / "actor"


def setup():
    flags = Path("/proc/cmdline").read_text().split()
    rel = Path("/proc/self/cgroup").read_text().strip().split("::")[-1]
    require(os.geteuid() == 0 and {"aios.smoke", "aios.persistence"} <= set(flags)
            and rel.endswith("/aios-smoke.service")
            and platform.freedesktop_os_release()["VERSION_ID"] == "26.10"
            and "VMware" in Path("/sys/class/dmi/id/sys_vendor").read_text()
            and set(os.listdir("/sys/class/net")) == {"lo"}
            and Path("/sys/block/sda/size").read_text().strip() == "1048576"
            and list(Path("/sys/block").glob("sd*")) == [Path("/sys/block/sda")]
            and not list(Path("/sys/block/sda").glob("sda[0-9]*"))
            and subprocess.run(["findmnt", "-rn", "-S", DISK],
                               stdout=subprocess.DEVNULL).returncode == 1, "wrong fixture")
    root = lab.CG / rel.lstrip("/")
    lab.root = root
    supervisor = root / "supervisor"
    supervisor.mkdir()
    (supervisor / "cgroup.procs").write_text(str(os.getpid()))
    (root / "cgroup.subtree_control").write_text("+cpu +memory +io")
    lab.directory(lab.BASE, 0, 0o755)
    ROOT.mkdir()
    # Never format a nonblank disk. Recovery requires a known fixture.
    with DISK.open("rb") as disk:
        blank = all(chunk == bytes(len(chunk)) for chunk in iter(lambda: disk.read(1024**2), b""))
    if blank:
        subprocess.run(["mkfs.ext4", "-q", "-m", "0", "-L", "GP1-FAULT", DISK], check=True)
    require(subprocess.check_output(["blkid", "-s", "LABEL", "-o", "value", DISK],
                                    text=True).strip() == "GP1-FAULT", "unrecognized disk")
    subprocess.run(["mount", "-t", "ext4", "-o", "nodev,nosuid,noexec", DISK, ROOT], check=True)
    if blank:
        (ROOT / "state").mkdir(mode=0o700)
        lab.directory(ACTOR, lab.ACT, 0o750)
    else:
        require(MARKER.is_file() and ACTOR.is_dir(), "missing recovery evidence")
    install_observer()
    if blank:
        provision_ledger(ROOT / "journal")
    LEDGER.mkdir()
    subprocess.run(["mount", "--bind", ROOT / "journal", LEDGER], check=True)
    STATE.mkdir()
    subprocess.run(["mount", "--bind", ROOT / "state", STATE], check=True)
    return None if blank else json.loads(MARKER.read_text())


def checkpoint(stage, run):
    with closing(storage.connect(LEDGER, "audit", readonly=True)) as db:
        seq, digest = db.execute("SELECT seq,hash FROM head").fetchone()
    with closing(storage.connect(STATE, readonly=True)) as db:
        key, row = db.execute("SELECT id,sample FROM frames ORDER BY id DESC LIMIT 1").fetchone()
    require(json.loads(row)["run"] == run and storage.verify(LEDGER), "checkpoint invalid")
    tmp = MARKER.with_suffix(".new")
    tmp.write_text(json.dumps(dict(stage=stage, run=run, boot=BOOT, seq=seq, digest=digest,
                                   key=key, row=row)))
    tmp.replace(MARKER)
    os.sync()


def journal_faults():
    for phase in ("journal-before", "journal-active"):
        private = lab.BASE / (phase + "-journal")
        private.mkdir()
        opts = f"size=4M,mode=0750,uid={lab.ACT},gid={lab.GID}"
        subprocess.run(["mount", "-t", "tmpfs", "-o", opts, "tmpfs", private], check=True)
        try:
            lab.trial("cpu", False, incident=phase, actor_dir=private)
        finally:
            subprocess.run(["umount", private], check=True)


def cut(actor, read, value, private):
    import signal
    actor.send_signal(signal.SIGSTOP)
    until(lambda: Path(f"/proc/{actor.pid}/status").read_text().split("State:")[1].strip()[0] == "T", 1)
    require(read() == str(value) and (private / "pending").stat().st_size > 0, "no lease")
    # Keep the monitor alive and hold a separate uncommitted write across the cut.
    db = sqlite3.connect(STATE / "samples.sqlite3", timeout=3)
    db.execute("PRAGMA cache_size=2")
    db.execute("BEGIN IMMEDIATE")
    db.execute("UPDATE frames SET sample=zeroblob(262144) WHERE id=(SELECT max(id) FROM frames)")
    journal = STATE / "samples.sqlite3-journal"
    require(journal.stat().st_size > 512 and any(journal.read_bytes()[:8]), "journal not hot")
    require(read() == str(value) and prop("ActiveState") == "active", "cut window lost")
    print("AIOS_POWER_ARMED verified_lease frozen_actor hot_sqlite")
    time.sleep(45)
    raise TimeoutError("no hard cut observed")


def shutdown(action):
    ctl("stop")
    require(prop("ActiveState") == "inactive", "monitor still running")
    ctl("stop", "aios-audit.service", "aios-watchdog.service")
    subprocess.run(["umount", STATE], check=True)
    subprocess.run(["umount", LEDGER], check=True)
    subprocess.run(["umount", ROOT], check=True)
    print("AIOS_" + action.upper() + "_REQUEST")
    subprocess.run(["systemctl", "--no-block", action], check=True)


def exercise():
    prior = setup()
    print("AIOS_PERSIST_V1")
    if prior is None:
        ctl("start")
        run = recover(None)
        journal_faults()
        ctl("stop")
        require(storage.events(LEDGER)[0]["event"] == "stop", "no clean stop")
        checkpoint("clean", run)
        print("AIOS_PERSIST_STOP chain_sealed disk_synced")
        shutdown("reboot")
        return
    require(prior["boot"] != BOOT, "same boot")
    dirty = prior["stage"] == "cut"
    require(dirty or prior["stage"] == "clean", "unexpected phase")
    if dirty:
        require((STATE / "samples.sqlite3-journal").exists(), "missing rollback evidence")
        require((ACTOR / "pending").stat().st_size > 0 and
                "VERIFIED " in (ACTOR / "leases.log").read_text(), "missing pending or journal")
    ctl("start")
    run = recover(prior["run"])
    require(storage.window(STATE)[-1]["boot"] == BOOT, "old boot served")
    with closing(storage.connect(LEDGER, "audit", readonly=True)) as db:
        require(db.execute("SELECT hash FROM events WHERE id=?", (prior["seq"],)).fetchone()
                == (prior["digest"],), "lost history")
    with closing(storage.connect(STATE, readonly=True)) as db:
        require(db.execute("SELECT sample FROM frames WHERE id=?", (prior["key"],)).fetchone()
                == (prior["row"],), "committed frame changed")
    if not dirty:
        print("AIOS_REBOOT new_boot fresh_run observe_only same_history")
        checkpoint("cut", run)
        lab.trial("cpu", False, incident="power-cut", actor_dir=ACTOR, applied_hook=cut)
    else:
        print("AIOS_POWER_RECOVERY new_boot audit_ok frames_ok rollback_ok observe_only")
        lab.trial("cpu", False, incident="reboot-denial", actor_dir=ACTOR)
        ctl("stop")
        require(storage.verify(LEDGER), "final verification")
        checkpoint("complete", run)
        print("AIOS_PERSIST_PASS")
        shutdown("poweroff")


if __name__ == "__main__":
    exercise()
