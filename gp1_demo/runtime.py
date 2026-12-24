"""Collection, external proposal adapter and independent fail-closed watchdog."""

import os
import socket
import sqlite3
import tempfile
import time
from pathlib import Path

from . import storage
from .diagnostics import diagnose, fresh, load_json
from .telemetry import Collector

BOOT = Path("/proc/sys/kernel/random/boot_id")
SOFT_LIMITS = {"cpu": (1, 10000), "memory": (4096, 2**60), "io": (1, 10000)}


def atomic(path, content, mode=0o600):
    fd, name = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "w") as f:
            f.write(content)
            f.flush()
            os.fchmod(f.fileno(), mode)
            os.fsync(f.fileno())
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def features(sample):
    return {
        k: sample[k]
        for k in (
            "version",
            "run",
            "boot",
            "mono_ns",
            "utc",
            "host",
            "quality",
            "processes",
            "omitted",
        )
    }


def parse_proposal(data, prior, now):
    keys = {"version", "run", "mono_ns", "pid", "start_ticks", "resource", "value"}
    if set(data) != keys or data["version"] != 1 or not prior:
        raise ValueError("schema")
    if (
        data["run"] != prior["run"]
        or data["mono_ns"] != prior["mono_ns"]
        or not fresh(now, data["mono_ns"])
    ):
        raise ValueError("expired or unmatched window")
    if any(
        type(data[k]) is not int
        for k in ("version", "pid", "start_ticks", "value", "mono_ns")
    ):
        raise ValueError("integer required")
    if not any(
        (p["pid"], p["start_ticks"]) == (data["pid"], data["start_ticks"])
        for p in prior["processes"]
    ):
        raise ValueError("identity")
    if not isinstance(data["resource"], str) or data["resource"] not in SOFT_LIMITS:
        raise ValueError("unsupported resource")
    lo, hi = SOFT_LIMITS[data["resource"]]
    if not lo <= data["value"] <= hi:
        raise ValueError("bounds")
    return data


def decide(sample, prior, proposal, active=False):
    result = []
    for p in sample["processes"]:
        target = p["pid"], p["start_ticks"]
        decision = dict(
            pid=target[0], start_ticks=target[1], outcome="LEAVE", reason="no proposal"
        )
        if proposal and (proposal["pid"], proposal["start_ticks"]) == target:
            resource = proposal["resource"]
            decision.update(
                resource=resource,
                value=proposal["value"],
                source_ns=proposal["mono_ns"],
            )
            if not active:
                decision.update(outcome="RECOMMEND", reason="OBSERVE_ONLY")
            elif any(
                f["host"]["psi"].get(resource) is None
                or f["host"]["cpu_pct"].get("cpu") is None
                or f["host"]["memory_bytes"] is None
                or not any(
                    (v["pid"], v["start_ticks"]) == target
                    and v["cpu_pct"] is not None
                    and (resource != "io" or v["io_rates"] is not None)
                    for v in f["processes"]
                )
                for f in (prior, sample)
            ):
                decision.update(outcome="DENY", reason="incomplete evidence")
            else:
                decision.update(outcome="CANDIDATE", reason="pending actuator gates")
        result.append(decision)
    return result


def watch_once(home, permit_dir=None):
    permit = (permit_dir or home) / "permit"
    frames = storage.window(home)
    now = time.monotonic_ns()
    status = "ready"
    if not storage.verify(home):
        status = "audit_failure"
    elif (
        not frames
        or frames[0]["boot"] != BOOT.read_text().strip()
        or not fresh(now, frames[0]["mono_ns"])
    ):
        status = "stale"
    previous = storage.heartbeat(home)
    if status != previous.get("state") and status != "audit_failure":
        storage.audit(home, "watchdog", state=status)
    state = dict(state=status, mono_ns=now, run=frames[0]["run"] if frames else None)
    storage.heartbeat(home, state)
    if status == "ready" and permit_dir is not None:
        atomic(permit, f"{state['run']} {now}\n", 0o640 if permit_dir else 0o600)
    elif permit_dir is not None:
        permit.unlink(missing_ok=True)
    return state


def watchdog(home, permit_dir=None):
    permit = (permit_dir or home) / "permit"
    while True:
        try:
            watch_once(home, permit_dir)
        except (OSError, ValueError, RuntimeError, KeyError, sqlite3.Error):
            if permit_dir is not None:
                permit.unlink(missing_ok=True)
        time.sleep(1)



def monitor_health(home, stop):
    while not stop.wait(0.5):
        try:
            watch_once(home)
        except (OSError, ValueError, KeyError, RuntimeError, sqlite3.Error):
            # A missing heartbeat expires independently in status().
            continue


def status(home):
    frames = storage.window(home)
    now = time.monotonic_ns()
    watch = storage.heartbeat(home)
    if not frames:
        return dict(state="starting", mode="OBSERVE_ONLY")
    f = frames[0]
    if f["boot"] != BOOT.read_text().strip() or not fresh(now, f["mono_ns"]):
        state = "stale"
    elif (
        not fresh(now, watch.get("mono_ns"), 3_000_000_000)
        or watch.get("run") != f["run"]
    ):
        state = "watchdog_missing"
    else:
        state = watch["state"]
    if f["diagnostic"]["state"] != "disabled" and (
        state == "stale" or not fresh(now, f["diagnostic"].get("mono_ns"))
    ):
        f["diagnostic"] = {"state": "unknown", "reason": "no current evidence"}
    f["state"] = state
    if state != "ready":
        f["mode"] = "OBSERVE_ONLY"
    return f


def submit(home, sock, frame, decision):
    watch = storage.heartbeat(home)
    now = time.monotonic_ns()
    if (
        watch.get("state") != "ready"
        or watch["run"] != frame["run"]
        or not fresh(now, watch["mono_ns"], 3_000_000_000)
        or not storage.verify(home)
    ):
        decision.update(outcome="DENY", reason="health lockout")
        return
    msg = " ".join(
        map(
            str,
            (
                frame["run"],
                decision["source_ns"],
                decision["pid"],
                decision["start_ticks"],
                decision["resource"],
                decision["value"],
            ),
        )
    )
    storage.audit(home, "lease_request", run=frame["run"], request=msg)
    with socket.socket(socket.AF_UNIX) as s:
        s.settimeout(0.6)
        s.connect(str(sock))
        s.sendall(msg.encode() + b"\n")
        s.shutdown(socket.SHUT_WR)
        with s.makefile("rb") as reader:
            reply = reader.readline(80).decode("ascii").strip()
    if reply == "VERIFIED":
        decision.update(outcome="LEASED", reason="temporary limit verified")
    else:
        decision.update(outcome="DENY", reason="actuator refused or unconfirmed")
    storage.audit(
        home, "lease_result", run=frame["run"], request=msg, outcome=decision["outcome"]
    )


def collect(args):
    home = args.home
    source = Collector(args.pid or [os.getpid()], args.limit)
    storage.audit(home, "start", run=source.run, mode="OBSERVE_ONLY")
    prior = None
    previous = None
    for _ in range(args.count or 2**62):
        if any(not child.is_alive() for child in args.children):
            raise RuntimeError("A companion service exited")
        start = time.monotonic()
        f = source.sample()
        f["diagnostic"] = diagnose(args.snapshot, source.boot, args.enrollment)
        watch = storage.heartbeat(home)
        mode = (
            args.actuator
            and prior
            and watch.get("run") == source.run
            and watch.get("state") == "ready"
            and fresh(time.monotonic_ns(), watch.get("mono_ns"), 3_000_000_000)
        )
        f["mode"] = "LAB" if mode else "OBSERVE_ONLY"
        f["input"] = "disconnected"
        proposed = None
        if args.proposal:
            try:
                proposed = parse_proposal(
                    load_json(args.proposal), prior, time.monotonic_ns()
                )
                f["input"] = "validated"
            except (ValueError, KeyError, TypeError, OSError, RecursionError):
                f["input"] = "unavailable_or_invalid"
        f["decisions"] = decide(f, prior, proposed, bool(mode))
        if proposed and not any(d["outcome"] != "LEAVE" for d in f["decisions"]):
            f["input"] = "target_changed"
        for d in f["decisions"]:
            if d["outcome"] != "LEAVE":
                storage.audit(home, "decision", run=f["run"], decision=d)
            if d["outcome"] == "CANDIDATE":
                try:
                    submit(home, args.actuator, f, d)
                except (OSError, UnicodeError):
                    d.update(outcome="UNCONFIRMED", reason="transport failure")
                    storage.audit(
                        home,
                        "transport_failure",
                        run=f["run"],
                        source_ns=d["source_ns"],
                    )
        current = f["input"], f["diagnostic"]["state"], f["mode"]
        if current != previous:
            storage.audit(
                home,
                "state",
                run=f["run"],
                input=current[0],
                diagnostic=current[1],
                mode=current[2],
            )
            previous = current
        storage.save(home, f, args.keep, args.mib)
        if args.export:
            atomic(home / "features.json", storage.encode(features(f)))
        prior = f
        if args.count and _ + 1 >= args.count:
            break
        time.sleep(max(0, args.interval - (time.monotonic() - start)))
    storage.audit(home, "stop", run=source.run)
