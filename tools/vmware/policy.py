"""Two cold boots, same offline ext4 scratch disk. No network or host service."""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import controls as lab
import persistence as disk
from controls import require, until
from lifecycle import ctl, recover

PROFILE = b"gp1-v1 aios-lab-policy uid=61001 cpu 90 160\n"
CONFIG = disk.ROOT / "policy"
OTHER = 61005
PROBE = """
import socket, sys
s = socket.socket(socket.AF_UNIX)
s.settimeout(2)
try:
    s.connect(sys.argv[1])
except PermissionError:
    sys.exit(13)
if len(sys.argv) > 2:
    s.sendall(sys.argv[2].encode())
    s.shutdown(socket.SHUT_WR)
assert s.recv(64) == b'DENIED\\n'
"""


def prepare(start, command, read, original):
    cmd = (command[0], "--reviewed-lab", command[6], command[7])
    print("AIOS_POLICY_CHECK enrollment")
    require(lab.root == lab.CG / "system.slice/aios-smoke.service", "unexpected cgroup")
    sock = disk.ACTOR / "actuator.sock"

    def deny():
        require(start(lab.ACT, *cmd).wait(timeout=4) != 0 and not sock.exists()
                and not (disk.ACTOR / "pending").exists() and read() == original,
                "invalid enrollment admitted")

    require(CONFIG.read_bytes() == PROFILE, "policy changed")
    saved = disk.ROOT / "reviewed"
    CONFIG.rename(saved)
    deny()
    CONFIG.symlink_to(saved)
    deny()
    CONFIG.unlink()
    for bad in (b"", PROFILE[:-1] + b" extra\n", PROFILE * 2,
                PROFILE.replace(b"61001", b"61002"), PROFILE.replace(b"160", b"999"),
                PROFILE.replace(b"cpu", b"io "), PROFILE.replace(b"v1", b"v2")):
        CONFIG.write_bytes(bad)
        deny()
    CONFIG.write_bytes(PROFILE)
    CONFIG.chmod(0o666)
    deny()
    CONFIG.chmod(0o644)
    os.chown(CONFIG, lab.POLICY, lab.GID)
    deny()
    CONFIG.unlink()
    saved.rename(CONFIG)
    print("AIOS_CONFIG_DENY absent symlink empty extra duplicate uid bounds resource version mode owner")
    return cmd


def callers(sock, journal, pending, read, original, pid, ticks):
    def probe(uid, gid, expected, *message):
        result = subprocess.run([sys.executable, "-B", "-c", PROBE, sock, *message],
                                user=uid, group=gid, extra_groups=[], timeout=4)
        require(result.returncode == expected and read() == original and not pending.exists(),
                "unexpected peer result")

    probe(OTHER, OTHER, 13)
    for uid in (OTHER, lab.ACT, 0):
        probe(uid, lab.GID, 0)
        until(lambda: f"DENIED peer=Ok({uid}) reason=unauthorized peer" in journal.read_text())
    print("AIOS_PEERS outsider_blocked shared_group_denied actor_denied root_denied")
    run = "a" * 32
    probe(lab.POLICY, lab.GID, 0, f"{run} 0 {pid} {ticks} cpu 150")
    until(lambda: "stale input" in journal.read_text())
    probe(lab.POLICY, lab.GID, 0, f"{run} {time.monotonic_ns()} {pid} {ticks} cpu 150")
    until(lambda: "No such file" in journal.read_text())
    require("BEGIN " not in journal.read_text(), "premature lease")
    print("AIOS_HEALTH_DENY stale_input missing_permit no_lease")


def revoke():
    CONFIG.chmod(0o666)


class Enrollment:
    prepare = staticmethod(prepare)
    callers = staticmethod(callers)
    revoke = staticmethod(revoke)


def main():
    require("aios.policy" in Path("/proc/cmdline").read_text().split(), "wrong profile")
    previous = disk.setup()
    ctl("start")
    if previous is None:
        run = recover(None)
        require(not CONFIG.exists(), "unexpected policy")
        print("AIOS_POLICY_V1 observe_only")
        CONFIG.write_bytes(PROFILE)
        CONFIG.chmod(0o644)
        disk.MARKER.write_text(json.dumps(dict(boot=disk.BOOT, run=run, stage="policy")))
        os.sync()
        print("AIOS_POLICY_SAVED ext4 clean_stop_requested")
    else:
        require(previous["stage"] == "policy" and previous["boot"] != disk.BOOT
                and CONFIG.read_bytes() == PROFILE, "no persisted enrollment")
        recover(previous["run"])
        print("AIOS_POLICY_REBOOT new_boot same_profile monitor_observe_only")
        lab.trial("cpu", False, incident="policy", actor_dir=disk.ACTOR,
                  enrollment=Enrollment)
        CONFIG.chmod(0o644)
        print("AIOS_POLICY_PASS")
    disk.shutdown("poweroff")


if __name__ == "__main__":
    main()
