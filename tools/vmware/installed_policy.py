"""Offline installed-system qualification. Only the dedicated VMware smoke unit."""
import json
import os
import platform
import pwd
import subprocess
import sys
from pathlib import Path

import controls as lab
import persistence as disk
import policy
from controls import require
from lifecycle import STATE, recover

ROOT = Path("/var/lib/gp1-policy")
CHECK = ROOT / "checkpoint"
# rename(2) cannot cross from the runtime bind to the OS path, even on ext4.
REVOKED = disk.ROOT / "withdrawn"


def setup():
    require(os.geteuid() == 0 and platform.freedesktop_os_release()["VERSION_ID"] == "26.10"
            and "VMware" in Path("/sys/class/dmi/id/sys_vendor").read_text()
            and set(os.listdir("/sys/class/net")) == {"lo"}
            and Path("/proc/self/cgroup").read_text().strip()
            == "0::/system.slice/aios-smoke.service"
            and STATE.is_mount()
            and subprocess.check_output(["findmnt", "-n", "-o", "FSTYPE", "/"],
                                        text=True).strip() == "ext4"
            and ROOT.stat().st_dev == Path("/").stat().st_dev, "wrong installation")
    for uid, name in ((lab.POLICY, "gp1-policy"), (lab.ACT, "gp1-actor"),
                      (policy.OTHER, "gp1-outsider"), (61004, "aios")):
        require(pwd.getpwuid(uid).pw_name == name, "unexpected role")
    lab.root = lab.CG / "system.slice/aios-smoke.service"
    supervisor = lab.root / "supervisor"
    supervisor.mkdir()
    (supervisor / "cgroup.procs").write_text(str(os.getpid()))
    (lab.root / "cgroup.subtree_control").write_text("+cpu +memory +io")
    lab.directory(lab.BASE, 0, 0o755)
    disk.ROOT.mkdir()
    subprocess.run(["mount", "--bind", ROOT, disk.ROOT], check=True)


def withdraw():
    policy.CONFIG.rename(REVOKED)
    os.sync()


ACCESS = """
import os, sys
for path, allowed in zip(sys.argv[2:], sys.argv[1], strict=True):
    try:
        fd = os.open(path, os.O_WRONLY)
    except PermissionError:
        assert allowed == '0', path
    else:
        os.close(fd)
        assert allowed == '1', path
"""


def check_roles(sock, journal, pending, read, original, pid, ticks):
    leaf = lab.root / "aios-lab-policy"
    files = (leaf / "cpu.weight", leaf / "memory.high", leaf / "io.weight",
             lab.root / "cpu.weight", policy.CONFIG)
    for uid in (lab.POLICY, lab.ACT, 61004, policy.OTHER):
        expected = "10000" if uid == lab.ACT else "00000"
        subprocess.run([sys.executable, "-B", "-c", ACCESS, expected, *files],
                       user=uid, group=lab.GID, extra_groups=[], check=True, timeout=4)
    require(read() == original and not pending.exists(), "unexpected control change")
    print("AIOS_ROLE_ACCESS actor_cpu_only policy_monitor_outsider_blocked config_protected")
    policy.callers(sock, journal, pending, read, original, pid, ticks)


class Installed(policy.Enrollment):
    callers = staticmethod(check_roles)
    revoke = staticmethod(withdraw)


def disabled(start, cmd, read, original):
    actor = start(lab.ACT, cmd[0], "--reviewed-lab", cmd[6], cmd[7])
    require(actor.wait(timeout=4) != 0 and not (disk.ACTOR / "actuator.sock").exists()
            and not (disk.ACTOR / "pending").exists() and read() == original,
            "unapproved activation")
    print("AIOS_WITHDRAWN_DENY new_target no_socket no_write")
    return None


def main():
    setup()
    previous = json.loads(CHECK.read_text()) if CHECK.exists() else {}
    stage = previous.get("next", "save")
    require(stage in ("save", "activate", "withdrawn") and previous.get("boot") != disk.BOOT,
            "unexpected boot")
    run = recover(previous.get("run"))
    print("AIOS_INSTALLED_POLICY_V1", stage, "observer_only")
    if stage == "save":
        require(not policy.CONFIG.exists() and not REVOKED.exists(), "unexpected approval")
        lab.directory(disk.ACTOR, lab.ACT, 0o750)
        policy.CONFIG.write_bytes(policy.PROFILE)
        policy.CONFIG.chmod(0o644)
        following = "activate"
        print("AIOS_INSTALLED_SAVED root_ext4 separate_monitor_state")
    elif stage == "activate":
        require(policy.CONFIG.read_bytes() == policy.PROFILE, "lost profile")
        lab.trial("cpu", False, incident="policy", actor_dir=disk.ACTOR, enrollment=Installed)
        require(REVOKED.read_bytes() == policy.PROFILE and not policy.CONFIG.exists(),
                "withdrawal failed")
        following = "withdrawn"
        print("AIOS_WITHDRAWN archived active_lease_interrupted")
    else:
        require(REVOKED.read_bytes() == policy.PROFILE and not policy.CONFIG.exists(),
                "approval returned")
        journal = disk.ACTOR / "leases.log"
        prior = journal.read_bytes()
        require(b"RESTORED " in prior and b"completed=false" in prior, "lost prior outcome")
        socket = disk.ACTOR / "actuator.sock"
        if socket.is_socket():
            socket.unlink()
        lab.trial("cpu", False, incident="policy", actor_dir=disk.ACTOR, enrollment=Denied)
        require(journal.read_bytes() == prior, "changed prior evidence")
        following = "done"
        print("AIOS_INSTALLED_POLICY_PASS prior_preserved")
    CHECK.write_text(json.dumps(dict(boot=disk.BOOT, run=run, next=following)))
    disk.shutdown("poweroff")


class Denied:
    prepare = staticmethod(disabled)


if __name__ == "__main__":
    main()
