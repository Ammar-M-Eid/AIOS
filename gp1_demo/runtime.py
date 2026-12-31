"""Collection, external proposal adapter and independent fail-closed watchdog."""

import errno
import json
import logging
import os
import socket
import sqlite3
import tempfile
import time
import uuid
from pathlib import Path

from . import storage
from .diagnostics import TTL, diagnose, fresh, load_json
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


class ProposalError(ValueError):
    """Only fixed, public reason codes may be included in rejection evidence."""


def read_proposal(path, prior):
    if path is None:
        return None, "disconnected"
    try:
        data = load_json(path)
        return parse_proposal(data, prior, time.monotonic_ns()), "validated"
    except FileNotFoundError:
        return None, "missing"
    except OSError:
        return None, "unreadable"
    except ProposalError as exc:
        return None, str(exc)
    except (ValueError, KeyError, TypeError, RecursionError):
        return None, "malformed"


def parse_proposal(data, prior, now):
    keys = {"version", "run", "mono_ns", "pid", "start_ticks", "resource", "value"}
    if not isinstance(data, dict) or set(data) != keys or data["version"] != 1:
        raise ProposalError("malformed")
    if type(data["run"]) is not str:
        raise ProposalError("malformed")
    if any(
        type(data[k]) is not int
        for k in ("version", "pid", "start_ticks", "value", "mono_ns")
    ):
        raise ProposalError("malformed")
    if not prior:
        raise ProposalError("no_history")
    if not fresh(now, data["mono_ns"]):
        raise ProposalError("stale")
    if data["run"] != prior["run"] or data["mono_ns"] != prior["mono_ns"]:
        raise ProposalError("window_mismatch")
    if not any(
        (p["pid"], p["start_ticks"]) == (data["pid"], data["start_ticks"])
        for p in prior["processes"]
    ):
        raise ProposalError("target_changed")
    if not isinstance(data["resource"], str) or data["resource"] not in SOFT_LIMITS:
        raise ProposalError("unsupported_resource")
    lo, hi = SOFT_LIMITS[data["resource"]]
    if not lo <= data["value"] <= hi:
        raise ProposalError("out_of_bounds")
    return data


def decide(sample, prior, proposal, active=False, reason="no proposal"):
    result = []
    for p in sample["processes"]:
        target = p["pid"], p["start_ticks"]
        decision = dict(
            pid=target[0], start_ticks=target[1], outcome="LEAVE", reason=reason
        )
        if proposal and (proposal["pid"], proposal["start_ticks"]) == target:
            resource = proposal["resource"]
            decision.update(
                incident_id=uuid.uuid4().hex,
                resource=resource,
                value=proposal["value"],
                source_ns=proposal["mono_ns"],
            )
            if not active:
                decision.update(outcome="RECOMMEND", reason="OBSERVE_ONLY")
            elif target[0] in (1, os.getpid()):
                decision.update(outcome="DENY", reason="protected process")
            elif (
                not prior
                or sample["run"] != prior["run"]
                or sample["boot"] != prior["boot"]
                or sample["mono_ns"] <= prior["mono_ns"]
                or proposal["mono_ns"] != prior["mono_ns"]
                or not fresh(sample["mono_ns"], prior["mono_ns"])
            ):
                decision.update(outcome="DENY", reason="discontinuous evidence")
            elif any(
                f["host"]["psi"].get(resource) is None
                or f["host"]["cpu_pct"].get("cpu") is None
                or f["host"]["memory_bytes"] is None
                or f["host"]["interval_ns"] is None
                or f["host"]["psi"][resource].get("some") is None
                or f["host"]["psi"][resource]["some"].get("avg10_pct") is None
                or (resource == "io" and not any(f["host"]["disk_rates"].values()))
                or not any(
                    (v["pid"], v["start_ticks"]) == target
                    and v["state"] not in ("Z", "X")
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


def collector_present(home, run):
    """Check the CLI collector's exclusive lock, even while a dead run is fresh."""
    import fcntl

    try:
        with (home / "collector.lock").open("rb") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
            except BlockingIOError:
                return lock.read(128) == run.encode("ascii")
    except FileNotFoundError:
        pass
    return False


def watch_once(home, permit_dir=None):
    permit = permit_dir / "permit" if permit_dir is not None else None
    issued = False
    try:
        frames = storage.window(home)
        status = "ready"
        if not storage.verify(home):
            status = "audit_failure"
            if permit is not None:
                permit.unlink(missing_ok=True)
            storage.lock_audit(home)
        elif (
            not frames
            or frames[0]["boot"] != BOOT.read_text().strip()
            or not fresh(time.monotonic_ns(), frames[0]["mono_ns"])
        ):
            status = "stale"
        elif (phase := storage.collector_state(home, frames[0]["run"])) != "running":
            status = "collector_" + phase
        if status != "ready" and permit is not None:
            permit.unlink(missing_ok=True)
        previous = storage.heartbeat(home)
        initial_status = status
        if status != previous.get("state") and status != "audit_failure":
            storage.audit(home, "watchdog", state=status)
        # Verification and audit I/O can block. Never renew an expired frame.
        now = time.monotonic_ns()
        if status == "ready" and not fresh(now, frames[0]["mono_ns"]):
            status = "stale"
            if permit is not None:
                permit.unlink(missing_ok=True)
        state = dict(state=status, mono_ns=now, run=frames[0]["run"] if frames else None)
        storage.heartbeat(home, state)
        if status == "ready":
            phase = storage.collector_state(home, frames[0]["run"])
            if phase != "running":
                status = "collector_" + phase
            elif not fresh(time.monotonic_ns(), frames[0]["mono_ns"]):
                status = "stale"
            elif permit is not None and not collector_present(home, frames[0]["run"]):
                status = "collector_missing"
        if status != state["state"]:
            state["state"] = status
            storage.heartbeat(home, state)
        if status == "ready" and permit is not None:
            atomic(permit, f"{state['run']} {now}\n", 0o640)
            issued = True
        elif status == "stale" or status.startswith("collector_"):
            if permit is not None:
                permit.unlink(missing_ok=True)
            if initial_status != status:
                storage.audit(home, "watchdog", state=status)
        return state
    finally:
        if not issued and permit is not None:
            permit.unlink(missing_ok=True)


def check_watchdog(home, permit_dir, last_warning):
    try:
        watch_once(home, permit_dir)
    except (OSError, ValueError, RuntimeError, KeyError, TypeError, sqlite3.Error) as exc:
        if permit_dir is not None:
            (permit_dir / "permit").unlink(missing_ok=True)
        now = time.monotonic()
        if last_warning is None or now - last_warning >= 30:
            code = (
                "storage"
                if isinstance(exc, sqlite3.Error)
                else "io"
                if isinstance(exc, OSError)
                else "invalid_state"
            )
            logging.warning("watchdog unavailable cause=%s", code)
            return now
    return last_warning


def watchdog(home, permit_dir=None):
    last_warning = None
    while True:
        last_warning = check_watchdog(home, permit_dir, last_warning)
        time.sleep(1)


def monitor_health(home, stop):
    last_warning = None
    while not stop.wait(0.5):
        last_warning = check_watchdog(home, None, last_warning)


REPORT = Path("/run/aios-watch/health.json")


def observer_health(home):
    if os.environ.get("AIOS_EXTERNAL_WATCHDOG") != "1":
        return storage.heartbeat(home)
    try:
        with REPORT.open("rb") as stream:
            reply = json.loads(stream.read(1025))
        if (isinstance(reply, dict) and reply.get("boot") == BOOT.read_text().strip()
                and type(reply.get("mono_ns")) is int and reply.get("state") in
                ("ready", "stale", "collector_missing", "audit_failure", "unavailable")):
            return reply
    except (OSError, ValueError, TypeError):
        pass
    return {}


def status(home):
    frames = storage.window(home)
    watch = observer_health(home)
    if not frames:
        return dict(state="starting", mode="OBSERVE_ONLY")
    f = frames[0]
    f["collector"] = storage.collector_state(home, f["run"])
    now = time.monotonic_ns()
    heartbeat_ttl = 3_000_000_000
    f["sample_fresh"] = f["boot"] == BOOT.read_text().strip() and fresh(
        now, f["mono_ns"]
    )
    if not f["sample_fresh"]:
        state = "stale"
    elif f["collector"] != "running":
        state = "collector_" + f["collector"]
    elif (
        not fresh(now, watch.get("mono_ns"), heartbeat_ttl)
        or watch.get("run") != f["run"]
    ):
        state = "watchdog_missing"
    else:
        state = watch["state"]
    if f["diagnostic"]["state"] != "disabled" and (
        state != "ready" or not fresh(now, f["diagnostic"].get("mono_ns"))
    ):
        f["diagnostic"] = {"state": "unknown", "reason": "no current evidence"}
    f["state"] = state
    if state != "ready":
        f["mode"] = "OBSERVE_ONLY"
    else:
        # The client subtracts the entire request duration before rendering.
        expires = min(f["mono_ns"] + TTL, watch["mono_ns"] + heartbeat_ttl)
        f["valid_ms"] = (expires - now) // 1_000_000
        if "mono_ns" in f["diagnostic"]:
            f["diagnostic"]["valid_ms"] = (
                f["diagnostic"]["mono_ns"] + TTL - now
            ) // 1_000_000
    return f


def submit(home, sock, frame, decision):
    if "incident_id" not in decision:
        decision["incident_id"] = uuid.uuid4().hex
    context = dict(run=frame["run"], incident_id=decision["incident_id"], source_ns=decision["source_ns"])
    watch = storage.heartbeat(home)
    phase = storage.collector_state(home, frame["run"])
    now = time.monotonic_ns()
    if (
        watch.get("state") != "ready"
        or phase != "running"
        or watch.get("run") != frame["run"]
        or not fresh(now, watch.get("mono_ns"), 3_000_000_000)
        or not fresh(now, decision.get("source_ns"))
        or not storage.verify(home)
    ):
        decision.update(outcome="DENY", reason="health lockout")
        if storage.verify(home):
            storage.audit(home, "lease_result", **context, outcome="DENY", reason=decision["reason"])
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
    storage.audit(home, "lease_request", **context, request=msg)
    # Audit verification and recording may outlast the proposal/heartbeat TTL.
    watch = storage.heartbeat(home)
    phase = storage.collector_state(home, frame["run"])
    now = time.monotonic_ns()
    if (
        watch.get("state") != "ready"
        or phase != "running"
        or watch.get("run") != frame["run"]
        or (home / "audit.lockout").exists()
        or not fresh(now, decision["source_ns"])
        or not fresh(now, watch.get("mono_ns"), 3_000_000_000)
    ):
        decision.update(outcome="DENY", reason="authorization expired")
        storage.audit(home, "lease_result", **context, request=msg, outcome="DENY")
        return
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
        home, "lease_result", **context, request=msg, outcome=decision["outcome"]
    )


def storage_full(exc):
    if isinstance(exc, OSError):
        return exc.errno in (errno.ENOSPC, errno.EDQUOT)
    return getattr(exc, "sqlite_errorcode", 0) & 0xff == sqlite3.SQLITE_FULL


def collect(args, lock=None):
    home = args.home
    source = Collector(args.pid or [os.getpid()], args.limit)
    if lock is not None:
        lock.truncate(0)
        lock.write(source.run)
        lock.flush()
    storage.set_collector(home, source.run, "running")
    try:
        storage.audit(home, "start", run=source.run, mode="OBSERVE_ONLY")
        collect_frames(args, home, source)
    except storage.AuditLockout:
        storage.set_collector(home, source.run, "failed")
        logging.error("collector halted: latched audit failure requires review")
        raise SystemExit(1) from None
    except KeyboardInterrupt:
        storage.set_collector(home, source.run, "stopped")
        if not (home / "audit.lockout").exists():
            storage.audit(home, "stop", run=source.run)
        raise
    except Exception as exc:
        # A full database cannot reliably record the failure that stopped us.
        if not storage_full(exc):
            try:
                storage.set_collector(home, source.run, "failed")
            except (sqlite3.Error, OSError, RuntimeError):
                logging.error("collector failure state could not be persisted")
        raise
    storage.set_collector(home, source.run, "stopped")
    storage.audit(home, "stop", run=source.run)


def collect_frames(args, home, source):
    prior = None
    previous = None
    from .incident import Episode

    episode = Episode(source.run)
    previous_health = None
    for index in range(args.count or 2**62):
        if any(not child.is_alive() for child in args.children):
            raise RuntimeError("A companion service exited")
        start = time.monotonic()
        f = source.sample()
        f["diagnostic"] = diagnose(args.snapshot, source.boot, args.enrollment)
        watch = observer_health(home)
        mode = (
            args.actuator
            and prior
            and watch.get("run") == source.run
            and watch.get("state") == "ready"
            and fresh(time.monotonic_ns(), watch.get("mono_ns"), 3_000_000_000)
        )
        f["mode"] = "LAB" if mode else "OBSERVE_ONLY"
        proposed, reason = read_proposal(args.proposal, prior)
        if proposed and not any(
            (p["pid"], p["start_ticks"]) == (proposed["pid"], proposed["start_ticks"])
            for p in f["processes"]
        ):
            proposed, reason = None, "target_changed"
        f["input_reason"] = reason
        if reason in ("disconnected", "validated", "target_changed"):
            f["input"] = reason
        else:
            f["input"] = "unavailable_or_invalid"
        if reason not in ("disconnected", "validated"):
            storage.audit(
                home,
                "proposal_rejected",
                incident_id=uuid.uuid4().hex,
                run=f["run"],
                window_ns=f["mono_ns"],
                prior_ns=prior["mono_ns"] if prior else None,
                reason=reason,
            )
        inactive = {"disconnected": "no proposal", "validated": "different target"}
        f["decisions"] = decide(
            f, prior, proposed, bool(mode), inactive.get(reason, reason)
        )
        for d in f["decisions"]:
            if d["outcome"] != "LEAVE":
                storage.audit(home, "decision", run=f["run"], incident_id=d["incident_id"], decision=d)
            if d["outcome"] == "CANDIDATE":
                try:
                    submit(home, args.actuator, f, d)
                except (OSError, UnicodeError):
                    d.update(outcome="UNCONFIRMED", reason="transport failure")
                    storage.audit(
                        home,
                        "transport_failure",
                        incident_id=d["incident_id"],
                        run=f["run"],
                        source_ns=d["source_ns"],
                    )
        if os.environ.get("AIOS_EXTERNAL_WATCHDOG") == "1":
            health = watch.get("state") if watch.get("run") == source.run and fresh(
                time.monotonic_ns(), watch.get("mono_ns"), 3_000_000_000
            ) else "watchdog_missing"
            if storage.external(home):
                episode.update(home, f, health)
            if health != previous_health:
                storage.audit(home, "watchdog", state=health)
                previous_health = health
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
        if storage.external(home) and not storage.verify(home):
            raise storage.AuditLockout("audit admission unavailable")
        storage.save(home, f, args.keep, args.mib)
        if args.export:
            atomic(home / "features.json", storage.encode(features(f)))
        if getattr(args, "external_dashboard", False):
            from . import projection

            projection.publish(home)
        prior = f
        if args.count and index + 1 >= args.count:
            break
        time.sleep(max(0, args.interval - (time.monotonic() - start)))
