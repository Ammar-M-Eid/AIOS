"""An opt-in, single-process mutex evidence contract. No inference from PSI."""

import subprocess
import json
import os
import re
import stat
import threading
import time
import uuid
from pathlib import Path

TOKEN = re.compile(r"[a-zA-Z0-9_-]{1,48}")
TTL = 5_000_000_000


def fresh(now, then, ttl=TTL):
    return type(then) is int and 0 <= now - then <= ttl


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def invalid_constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


def load_json(path, limit=262144):
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as f:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError("regular files required")
        data = f.read(limit + 1)
    if len(data) > limit:
        raise ValueError("oversized input")
    obj = json.loads(data, object_pairs_hook=unique_object, parse_constant=invalid_constant)
    if not isinstance(obj, dict):
        raise ValueError("expected object")
    return obj


def evaluate(snapshot, now, boot, enrollment):
    if (
        type(snapshot["version"]) is not int or snapshot["version"] != 1
        or snapshot["boot"] != boot
        or not fresh(now, snapshot["mono_ns"])
        or snapshot["complete"] is not True
        or not isinstance(enrollment, str)
        or not TOKEN.fullmatch(enrollment)
        or snapshot["enrollment"] != enrollment
        or not TOKEN.fullmatch(snapshot["run"])
        or snapshot["kind"] != "exclusive-blocking"
        or not isinstance(snapshot["waits"], list)
    ):
        raise ValueError("unsupported snapshot")
    graph = {}
    lines = []
    for row in snapshot["waits"]:
        if (not isinstance(row, list) or len(row) != 3
                or not all(isinstance(x, str) and TOKEN.fullmatch(x) for x in row)):
            raise ValueError("invalid wait")
        waiter, mutex, owner = row
        if waiter in graph:
            raise ValueError("duplicate waiter")
        graph[waiter] = dict(waiter=waiter, mutex=mutex, owner=owner)
        lines.append(" ".join(row))
    try:
        result = subprocess.run(
            [str(Path(__file__).with_name("deadlock"))],
            input="\n".join(lines), capture_output=True, text=True, check=True, timeout=1,
        )
    except subprocess.SubprocessError as exc:
        raise ValueError("detector failed") from exc
    count, *paths = result.stdout.splitlines()
    if int(count) != len(paths):
        raise ValueError("incomplete detector result")
    cycles = []
    seen = set()
    for path in paths:
        nodes = path.split()
        if not nodes or not set(nodes).issubset(graph) or len(set(nodes)) != len(nodes) or not seen.isdisjoint(nodes):
            raise ValueError("invalid cycle")
        edges = [graph[node] for node in nodes]
        if any(edge["owner"] != successor for edge, successor in zip(edges, nodes[1:] + nodes[:1])):
            raise ValueError("detector path does not close")
        seen.update(nodes)
        cycles.append(edges)
    return dict(
        state="observed_cycle" if cycles else "no_observed_cycle",
        cycles=cycles,
        run=snapshot["run"],
        mono_ns=snapshot["mono_ns"],
    )


def diagnose(path, boot, enrollment):
    if not path:
        return {"state": "disabled"}
    try:
        result = evaluate(load_json(path), time.monotonic_ns(), boot, enrollment)
        if not fresh(time.monotonic_ns(), result["mono_ns"]):
            raise ValueError("expired during analysis")
        return result
    except (subprocess.SubprocessError, ValueError, OSError, TypeError, KeyError, RecursionError):
        return {"state": "unknown", "reason": "missing, stale or inconsistent snapshot"}


class Registry:
    """Cooperative Python adapter. One registry per application, one independent publisher."""

    def __init__(self, enrollment):
        if not TOKEN.fullmatch(enrollment):
            raise ValueError("use opaque enrollment ID")
        self.enrollment = enrollment
        self.run = uuid.uuid4().hex
        self.boot = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
        self.condition = threading.Condition()
        self.owners, self.waits = {}, {}
        self.local = threading.local()

    def mutex(self):
        return Mutex(self)

    def identity(self):
        if not hasattr(self.local, "uid"):
            self.local.uid = uuid.uuid4().hex
        return self.local.uid

    def snapshot(self):
        with self.condition:
            waits = [
                [w, m, self.owners[m]]
                for w, m in self.waits.items()
                if m in self.owners
            ]
            return dict(
                version=1,
                boot=self.boot,
                enrollment=self.enrollment,
                run=self.run,
                mono_ns=time.monotonic_ns(),
                kind="exclusive-blocking",
                complete=True,
                waits=waits,
            )

    def publish(self, path):
        path = Path(path)
        temp = path.with_name(uuid.uuid4().hex + ".tmp")
        with temp.open("x") as f:
            os.fchmod(f.fileno(), 0o600)
            json.dump(self.snapshot(), f)
        os.replace(temp, path)


class Mutex:
    def __init__(self, registry):
        self.r = registry
        self.uid = uuid.uuid4().hex

    def __enter__(self):
        r, tid = self.r, self.r.identity()
        with r.condition:
            try:
                while self.uid in r.owners:
                    r.waits[tid] = self.uid
                    r.condition.wait()
                r.owners[self.uid] = tid
            finally:
                r.waits.pop(tid, None)
        return self

    def __exit__(self, *exc):
        with self.r.condition:
            if self.r.owners.get(self.uid) != self.r.identity():
                raise RuntimeError("not mutex owner")
            del self.r.owners[self.uid]
            self.r.condition.notify_all()
