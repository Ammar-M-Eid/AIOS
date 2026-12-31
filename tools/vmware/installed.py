"""Read-only assertions for the four-boot, offline installed Ubuntu fixture."""
import json
import os
import platform
import subprocess
from contextlib import closing
from pathlib import Path

from controls import require
from gp1_demo.audit_ipc import LEDGER
from lifecycle import STATE, prop, recover
from gp1_demo import storage

MOUNT = "var-lib-aios.mount"
CHECK = Path("/var/lib/gp1-boot-probe")


def show(field):
    return subprocess.check_output(
        ["systemctl", "show", "-p", field, "--value", MOUNT], text=True
    ).strip()


def probe():
    require(platform.freedesktop_os_release()["VERSION_ID"] == "26.10"
            and "VMware" in Path("/sys/class/dmi/id/sys_vendor").read_text()
            and set(os.listdir("/sys/class/net")) == {"lo"}
            and Path("/proc/self/cgroup").read_text().strip().endswith("/gp1-boot-probe.service")
            and subprocess.check_output(["findmnt", "-n", "-o", "FSTYPE", "/"],
                                        text=True).strip() == "ext4", "unexpected installation")
    boot = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    old = json.loads(CHECK.read_text()) if CHECK.exists() else {}
    require(boot != old.get("boot"), "same kernel")
    phase = old.get("next", "first")
    print("AIOS_INSTALLED_V1", phase)
    if phase == "missing":
        require(not STATE.is_mount() and not Path("/dev/sdb").exists(), "state disk attached")
        require(prop("ActiveState") != "active" and prop("MainPID") == "0" and
                prop("ExecMainStartTimestampMonotonic") == "0", "monitor launched")
        require(not STATE.exists() or not any(STATE.iterdir()), "fallback state created")
        print("AIOS_NO_VOLUME boot_continued no_process no_shadow_state")
        old.update(next="returned", boot=boot)
    else:
        require(phase in ("first", "again", "returned"), "finished or unknown phase")
        run = recover(old.get("run"))
        require(STATE.is_mount() and show("ActiveState") == "active", "mount inactive")
        mounted = int(show("ActiveEnterTimestampMonotonic"))
        started = int(prop("ExecMainStartTimestampMonotonic"))
        require(0 < mounted <= started and prop("NRestarts") == "0", "startup ordering")
        require(storage.window(STATE)[0]["boot"] == boot, "previous boot served")
        with closing(storage.connect(LEDGER, "audit", readonly=True)) as db:
            if old:
                require(db.execute("SELECT hash FROM events WHERE id=?", (old["seq"],)).fetchone()
                        == (old["hash"],), "lost audit checkpoint")
            seq, digest = db.execute("SELECT seq,hash FROM head").fetchone()
        print("AIOS_ORDER mount_then_monitor fresh_run observe_only audit_ok", phase)
        old = dict(next={"first":"again", "again":"missing", "returned":"done"}[phase],
                   boot=boot, run=run, seq=seq, hash=digest)
    temp = CHECK.with_suffix(".new")
    temp.write_text(json.dumps(old))
    temp.replace(CHECK)
    os.sync()
    print("AIOS_INSTALLED_OK", phase)
    subprocess.run(["systemctl", "--no-block", "poweroff"], check=True)


if __name__ == "__main__":
    probe()
