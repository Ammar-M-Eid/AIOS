"""Offline disposable installed-guest proof for the audit-only lab profile."""
import json
import os
import platform
import subprocess
from contextlib import closing
from pathlib import Path

import controls as lab
import operators
import policy
from controls import require, until
from installed_audit import LEDGER, WATCH, UNIT, WRITER, reject_messages, supervisor
from gp1_demo import checkpoint, storage
from gp1_demo.audit_ipc import ENDPOINT


class Peers:
    @staticmethod
    def prepare(start, command, read, original):
        return command

    callers = staticmethod(policy.callers)
    @staticmethod
    def revoke():
        # The expiry scenario uses the full two-second lease.
        pass


def events():
    require(storage.verify(LEDGER), "invalid history")
    with closing(storage.connect(LEDGER, "audit", readonly=True)) as db:
        return [json.loads(row[0]) for row in db.execute("SELECT payload FROM events ORDER BY id")]


def compare(tag, expected):
    folder = lab.BASE / tag
    require(storage.verify(folder) == (expected != "fallback"), "wrong fault state")
    request = next(row["details"] for row in storage.events(folder) if row["event"] == "lease_request")
    key = request["incident_id"]
    rows = [r for r in events() if r["details"].get("incident_id") == key]
    require([r["event"] for r in rows if r["event"] != "action"][:2] == ["decision", "lease_request"],
            "missing decision or submission")
    actor = [r["details"] for r in rows if r["event"] == "action"]
    require(all(r["details"]["run"] == request["run"]
                and r["details"]["source_ns"] == request["source_ns"]
                and r["details"]["producer_uid"] == (lab.ACT if r["event"] == "action" else lab.POLICY)
                for r in rows), "correlation mismatch")
    local = (lab.BASE / (tag+"-actor") / "leases.log").read_text()
    pair = f'run={request["run"]} window={request["source_ns"]} '
    require(any("VERIFIED " + pair in row for row in local.splitlines()),
            "actor and policy evidence differ")
    require([r["stage"] for r in actor[:2]] == ["attempt", "verified"]
            and actor[1]["readback"] == "150" and actor[0]["prior"] == "100"
            and actor[-1]["readback"] == "100", "missing signed control readback")
    if expected == "review":
        require(len([r for r in actor if r["stage"] == "review_denied"]) >= 7
                and all(r["stage"] == "review_denied" for r in actor[2:-2])
                and [r["stage"] for r in actor[-2:]] == ["review", "reconciled"]
                and actor[-1]["owner_uid"] == 61110 and actor[-1]["reviewer_uid"] == 61111
                and actor[-1]["case"] == actor[-2]["case"]
                and actor[-1]["outcome"] == "restore"
                and any("RECONCILED " in row and pair in row and "readback=" in row
                        for row in local.splitlines()), "unconfirmed review")
        print("AIOS_ACTION_REVIEW denials linked distinct_approvers verified_readback receipt pending_clear")
    else:
        require(len(actor) == 3 and actor[-1]["stage"] == "restored"
                and actor[-1]["outcome"] == expected and "RESTORED " + pair in local
                and any(r["event"] == "lease_result" and r["details"]["outcome"] == "LEASED" for r in rows),
                "missing closure")
        print("AIOS_ACTION_JOIN candidate submitted attempt verified leased prior_verified", expected)
    return key


def main():
    require(os.getuid() == 0 and platform.freedesktop_os_release()["VERSION_ID"] == "26.10"
            and "VMware" in Path("/sys/class/dmi/id/sys_vendor").read_text()
            and set(os.listdir("/sys/class/net")) == {"lo"}
            and Path("/proc/self/cgroup").read_text().strip().endswith("/gp1-boot-probe.service")
            and Path("/var/lib/aios").is_mount()
            and subprocess.check_output(["findmnt", "-n", "-o", "FSTYPE", "/"], text=True).strip() == "ext4"
            and Path("/etc/aios/witness.pub").is_file()
            and Path("/etc/gp1-disposable-action").read_text().strip() == "cpu-only",
            "wrong fixture")
    device = subprocess.check_output(["findmnt", "-n", "-o", "SOURCE", "/var/lib/aios"], text=True).strip()
    require(os.environ.get("GP1_DISPOSABLE_CPU") == "authorized" and device in {"/dev/sda", "/dev/sdb"}
            and (Path("/sys/class/block") / Path(device).name / "size").read_text().strip() == "1048576"
            and not lab.BASE.exists() and not operators.LANE.exists(), "fixture already used or disabled")
    print("AIOS_ACTION_V1 installed offline cpu_only")
    until(ENDPOINT.exists, 30)
    supervisor("stop", UNIT, WATCH)
    reject_messages()
    rows = storage.events(LEDGER)[:6]
    require([r["details"]["reason"] for r in rows].count("wrong_peer") == 2
            and [r["details"]["reason"] for r in rows].count("invalid_packet") == 4,
            "wrong submission attribution")
    print("AIOS_ACTION_IPC two_wrong_peers four_invalid six_unique chain_verified")
    os.environ["AIOS_LAB_AUDIT"] = "required"
    parent = Path("/proc/self/cgroup").read_text().strip().split("::")[-1]
    lab.root = lab.CG / parent.lstrip("/")
    supervisor_leaf = lab.root / "supervisor"
    supervisor_leaf.mkdir()
    (supervisor_leaf / "cgroup.procs").write_text(str(os.getpid()))
    (lab.root / "cgroup.subtree_control").write_text("+cpu")
    lab.directory(lab.BASE, 0, 0o755)
    operators.LANE.mkdir(parents=True)
    start = len(events())
    lab.trial("cpu", False, enrollment=Peers)
    denied = [r["details"] for r in events()[start:] if r["event"] == "action"
              and r["details"]["stage"] in ("peer_denied", "invalid_request")]
    require(len(denied) == len({r["incident_id"] for r in denied}) == 5
            and {r["caller_uid"] for r in denied if r["stage"] == "peer_denied"} == {policy.OTHER, lab.ACT, 0}
            and all(r["producer_uid"] == lab.ACT and r["outcome"] == "DENY" for r in denied),
            "lost denials")
    print("AIOS_ACTION_AUTH shared_group wrong_uid actor root two_invalid no_write")
    keys = {compare("cpu-normal", "expired")}
    lab.trial("cpu", True)
    keys.add(compare("cpu-fault", "fallback"))
    lab.trial("cpu", False, incident="operator-restore",
              recovery=lambda *args: operators.incident(*args, phase="restore"))
    keys.add(compare("operator-restore", "review"))
    require(len(keys) == 3 and storage.verify(LEDGER), "mixed incidents")
    supervisor("restart", WRITER)
    until(ENDPOINT.exists, 15)
    checkpoint.Witness.installed().confirm(*checkpoint.head(LEDGER))
    require(storage.verify(LEDGER) and not (Path("/var/lib/aios") / "permit").exists(),
            "head or observer isolation")
    print("AIOS_ACTION_OFF writer_restart exact_head separate_ids observer_no_permit")
    os.sync()
    subprocess.run(["systemctl", "--no-block", "poweroff"], check=True)


if __name__ == "__main__":
    main()
