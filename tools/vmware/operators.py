"""Offline lab only. Simulate two separate review principals on isolated leaves."""
import os
import platform
import subprocess
from pathlib import Path

import controls as lab
from controls import require, until

LANE = Path("/run/aios-review") / str(lab.ACT)


def deposit(role, proposal, owner):
    # Only the guest fixture provisions roles. The lab actor runs unprivileged.
    path = LANE / role
    path.unlink(missing_ok=True)
    with path.open("xb") as approval:
        approval.write(proposal)
        approval.flush()
        os.fchown(approval.fileno(), owner, lab.GID)
        os.fchmod(approval.fileno(), 0o440)


def incident(actor, collector, watcher, cmd, read, prior, leased, *, phase):
    private = cmd[2]
    permit = cmd[3]
    proof = private / "pending"
    log = private / "leases.log"
    ticket = "GP1-" + phase
    knob = cmd[5] / "cpu.weight"

    def review(verb, action, good, *, enroll=cmd[2:]):
        done = subprocess.run([cmd[0], verb, *enroll, action, ticket], timeout=5,
                              user=lab.ACT, group=lab.GID, extra_groups=lab.submit_groups(),
                              stdin=subprocess.DEVNULL, capture_output=True)
        require((done.returncode == 0) == good, f"{phase}: unexpected {verb} {action}")
        return done.stdout

    # Only the enrolled guest actor is interrupted. The sleep process stays alive.
    review("--review", "restore", False)
    actor.kill()
    require(actor.wait(timeout=3) == -9, "actor survived")
    data = proof.read_bytes()
    require(data and read() == str(leased), "lease lost")
    for child in (collector, watcher):
        if child.poll() is None:
            child.terminate()
        child.wait(timeout=5)
    permit.unlink(missing_ok=True)
    action = "restore"
    args = cmd[2:]
    if phase == "confirm":
        # Simulate a separately verified return to the captured prior.
        knob.write_text(prior)
        action = "confirm"
    elif phase == "retire":
        action = "retire"
        args = (private,)
    before = read()
    request = review("--review", action, True, enroll=args)
    require(proof.read_bytes() == data and read() == before, "review wrote control or evidence")
    if phase == "restore":
        stale = list(args)
        stale[5] = str(int(stale[5])+1)
        review("--review", action, False, enroll=stale)
        print("AIOS_REVIEW_DENY actor_busy stale_ticks no_write")
    for role in ("owner", "reviewer"):
        (LANE / role).unlink(missing_ok=True)
    review("--reconcile", action, False, enroll=args)
    deposit("owner", request, 61110)
    review("--reconcile", action, False, enroll=args)
    deposit("reviewer", request, 61110)
    review("--reconcile", action, False, enroll=args)
    deposit("reviewer", request + b"changed", 61111)
    review("--reconcile", action, False, enroll=args)
    require(read() == before and proof.read_bytes() == data, "denial altered state")
    if phase == "restore":
        deposit("reviewer", request, 61111)
        os.utime(LANE / "reviewer", (1, 1))
        review("--reconcile", action, False)
        deposit("reviewer", request, lab.ACT)
        review("--reconcile", action, False)
        deposit("reviewer", request, lab.POLICY)
        review("--reconcile", action, False)
        print("AIOS_AUTH_EXPIRED stale_actor_policy_denied")
    deposit("reviewer", request, 61111)
    if phase == "restore":
        knob.write_text("125")
        review("--reconcile", action, False)
        require(read() == "125" and proof.read_bytes() == data, "overwrote independent setting")
        # The fixture owns the whole leaf. Re-enact the verified lease for a new review.
        knob.write_text(str(leased))
        print("AIOS_REVIEW_AUTH missing_single_duplicate_mismatch competitor_denied")
        # Obtain new approvals after the independently injected write.
        ticket += "-NEW"
        request = review("--review", action, True)
        deposit("owner", request, 61110)
        deposit("reviewer", request, 61111)
    review("--reconcile", action, True, enroll=args)
    require(request in (private / ("review-" + ticket)).read_bytes(), "missing receipt")
    if phase == "retire":
        require(proof.read_bytes() == data and (private / "retired").exists()
                and read() == before and "QUARANTINED " in log.read_text(), "unsafe disposal")
        knob.write_text(prior)
        require(read() == prior, "supervised fixture restore")
        print("AIOS_RETIRE sealed no_actor_write pending_preserved supervised_cleanup")
    else:
        require(read() == prior and not proof.exists() and "RECONCILED " in log.read_text(),
                "unverified closure")
        print("AIOS_DECISION", action, "prior_verified receipt_synced pending_clear")
    review("--reconcile", action, False, enroll=args)
    require(read() == prior, "replay wrote control")
    print("AIOS_REPLAY_DENIED", phase)
    if phase in ("memory", "io"):
        print("AIOS_RESOURCE_REVIEW", phase, "target_prior_verified")


def main():
    import functools
    import persistence

    parent = Path("/proc/self/cgroup").read_text().strip().split("::")[-1]
    require(os.geteuid() == 0 and "aios.operators" in Path("/proc/cmdline").read_text().split()
            and parent.endswith("/aios-smoke.service")
            and platform.freedesktop_os_release()["VERSION_ID"] == "26.10"
            and "VMware" in Path("/sys/class/dmi/id/sys_vendor").read_text()
            and set(os.listdir("/sys/class/net")) == {"lo"}
            and Path("/sys/block/sda/size").read_text().strip() == "1048576", "wrong guest")
    base = lab.CG / parent.lstrip("/")
    lab.root = base
    supervisor = base / "supervisor"
    supervisor.mkdir()
    (supervisor / "cgroup.procs").write_text(str(os.getpid()))
    (base / "cgroup.subtree_control").write_text("+cpu +memory +io")
    lab.directory(lab.BASE, 0, 0o755)
    LANE.mkdir(parents=True)
    print("AIOS_OPERATORS_V2")
    for phase in ("restore", "confirm", "retire", "memory", "io"):
        resource = phase if phase in {"memory", "io"} else "cpu"
        lab.trial(resource, False, incident="operator-" + phase,
                  recovery=functools.partial(incident, phase=phase))
    persistence.journal_faults()
    print("AIOS_OPERATORS_PASS")


if __name__ == "__main__":
    main()
