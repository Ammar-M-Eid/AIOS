"""Linux procfs capture. No names, command lines, environments or paths exported."""

import os
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .diagnostics import TTL

PROC = Path("/proc")
CGROUP = Path("/sys/fs/cgroup")


def natural(text):
    n = int(text)
    if n < 0:
        raise ValueError("negative counter")
    return n


def counters(path):
    data = {}
    for line in path.read_text().splitlines():
        name, _, value = line.partition(":")
        if value.strip().split() and value.split()[0].isdigit():
            data[name] = natural(value.split()[0])
    return data


def psi(path):
    result = {}
    for line in path.read_text().splitlines():
        kind, *fields = line.split()
        if path.name == "cpu" and kind == "full":
            continue
        vals = dict(field.split("=") for field in fields)
        if len(fields) != len(vals):
            raise ValueError("invalid pressure fields")
        row = {"total_us": natural(vals["total"])}
        for key in ("avg10", "avg60", "avg300"):
            pct = float(vals[key])
            if not 0 <= pct <= 100:
                raise ValueError("invalid pressure")
            row[key + "_pct"] = pct
        if kind in result or kind not in ("some", "full"):
            raise ValueError("invalid PSI channel")
        result[kind] = row
    if "some" not in result:
        raise ValueError("missing pressure")
    if path.name == "cpu":
        result.update(full=None, full_status="undefined_scope")
    elif "full" not in result:
        result.update(full=None, full_status="unavailable")
    return result


def process_stat(path):
    # comm can legally contain spaces and closing parentheses.
    f = path.read_bytes().rsplit(b") ", 1)[1].split()
    return (
        natural(f[19]),
        f[0].decode(),
        natural(f[11]) + natural(f[12]),
        natural(f[21]),
    )


def io_totals(path):
    c = counters(path)
    return {"read_bytes": c["read_bytes"], "write_bytes": c["write_bytes"]}


def reason(exc):
    if isinstance(exc, PermissionError):
        return "denied"
    if isinstance(exc, FileNotFoundError):
        return "unavailable"
    return "read_error" if isinstance(exc, OSError) else "invalid"


ERRORS = (OSError, ValueError, KeyError, IndexError)


def read(fn, quality, name):
    try:
        return fn()
    except ERRORS as exc:
        quality[name] = reason(exc)
        return None


def rates(now, old, elapsed, quality, name):
    if now is None:
        quality.setdefault(name, "unavailable")
        return None
    if old is None:
        quality[name] = "warmup"
        return None
    if elapsed <= 0 or now.keys() != old.keys() or any(now[k] < old[k] for k in now):
        quality[name] = "reset"
        return None
    return {k + "_s": (v - old[k]) / elapsed for k, v in now.items()}


def disk_stats(path):
    result = {}
    for line in path.read_text().splitlines():
        f = line.split()
        if len(f) < 10:
            raise ValueError("truncated disk counters")
        if not f[2].startswith(("loop", "ram")):
            result[f[0] + ":" + f[1]] = {
                "read_bytes": natural(f[5]) * 512,
                "write_bytes": natural(f[9]) * 512,
            }
    return result


def memory(path):
    m = {}
    for line in path.read_text().splitlines():
        name, _, value = line.partition(":")
        if name in ("MemTotal", "MemAvailable", "SwapTotal", "SwapFree"):
            amount, unit = value.split()
            if unit != "kB" or name in m:
                raise ValueError("invalid meminfo field")
            m[name] = natural(amount)
    if not 0 <= m["MemAvailable"] <= m["MemTotal"] or not m["MemTotal"]:
        raise ValueError("memory")
    if "SwapTotal" in m and "SwapFree" in m and m["SwapFree"] > m["SwapTotal"]:
        raise ValueError("invalid swap")
    return {
        k: m[k] * 1024 if k in m else None
        for k in ("MemTotal", "MemAvailable", "SwapTotal", "SwapFree")
    }


def capabilities():
    q = {}
    values = {
        "controllers": read(
            lambda: (CGROUP / "cgroup.controllers").read_text().split(),
            q,
            "controllers",
        ),
        "psi": {
            k: read(lambda: psi(PROC / "pressure" / k), q, "psi."+k) is not None
            for k in ("cpu", "memory", "io")
        },
        "kernel": os.uname().release,
        "systemd": Path("/run/systemd/system").exists(),
        "ebpf": "disabled",
        "quality": q,
    }
    values["os"] = read(
        lambda: next(
            (
                x.split("=", 1)[1].strip('"')
                for x in Path("/etc/os-release").read_text().splitlines()
                if x.startswith("PRETTY_NAME=")
            ),
            "unknown",
        ),
        q,
        "os",
    )
    values["project_target"] = "Ubuntu 26.10"
    values["target_release"] = (
        values["os"].split()[:2] == ["Ubuntu", "26.10"] if values["os"] else None
    )
    return values


class Collector:
    def __init__(self, pids=(), limit=128, proc=PROC):
        self.proc, self.pids, self.limit = proc, sorted(set(pids)), limit
        self.hz = os.sysconf("SC_CLK_TCK")
        self.page = os.sysconf("SC_PAGE_SIZE")
        self.run = uuid.uuid4().hex
        self.boot = (proc / "sys/kernel/random/boot_id").read_text().strip()
        self.last = None
        self.cpu = {}
        self.procs = {}

    def host(self, elapsed, q):
        host = {"cpu_pct": {}, "psi": {}}
        current = {}
        stat = read(lambda: (self.proc / "stat").read_text(), q, "stat")
        for line in (stat or "").splitlines():
            if not line.strip():
                continue
            key, *parts = line.split()
            if key in ("procs_running", "procs_blocked"):
                if len(parts) != 1:
                    q[key] = "invalid"
                    host[key] = None
                else:
                    host[key] = read(lambda: natural(parts[0]), q, key)
            if not key.startswith("cpu"):
                continue
            if key != "cpu" and not key[3:].isdecimal():
                continue
            if key in host["cpu_pct"]:
                host["cpu_pct"][key] = None
                current.pop(key, None)
                q[key] = "duplicate"
                continue
            # Guest ticks are already included in user and nice.
            vals = read(lambda: list(map(natural, parts[:8])), q, key)
            if not vals or len(vals) != 8:
                q[key] = "invalid"
                host["cpu_pct"][key] = None
                continue
            current[key] = vals
            value = None
            if key in self.cpu and elapsed <= 0:
                q[key] = "invalid_interval"
            elif key in self.cpu:
                # A decreasing iowait can be hidden by rising idle ticks.
                previous = self.cpu[key]
                delta = [a - b for a, b in zip(vals, previous)]
                if len(delta) == 8 and min(delta) >= 0 and sum(delta):
                    value = 100 * (1 - (delta[3] + delta[4]) / sum(delta))
                else:
                    q[key] = "reset_or_no_ticks"
            else:
                q[key] = "warmup"
            host["cpu_pct"][key] = value
        self.cpu = current
        if "cpu" not in host["cpu_pct"]:
            host["cpu_pct"]["cpu"] = None
            q["cpu"] = q.get("stat", "unavailable")
        for k in ("cpu", "memory", "io"):
            host["psi"][k] = read(
                lambda: psi(self.proc / "pressure" / k), q, "psi." + k
            )
        host["memory_bytes"] = read(lambda: memory(self.proc / "meminfo"), q, "memory")
        for name, value in (host["memory_bytes"] or {}).items():
            if value is None:
                q["memory." + name] = "unavailable"
        vm = read(lambda: dict(
            (key, natural(value)) for key, value in
            (line.split() for line in (self.proc / "vmstat").read_text().splitlines())
            if key in {"pgfault", "pgmajfault", "pgscan_direct", "pgscan_kswapd",
                       "pgsteal_direct", "pgsteal_kswapd"}
        ), q, "vmstat")
        if vm == {}:
            vm = None
            q["vmstat"] = "unavailable"
        host["vmstat"] = vm
        previous = (self.last or {}).get("host", {}).get("vmstat")
        host["vmstat_rates"] = rates(
            vm, previous if previous and vm and previous.keys() == vm.keys() else None,
            elapsed, q, "vmstat_rates"
        )
        disks = read(lambda: disk_stats(self.proc / "diskstats"), q, "disks")
        if disks == {}:
            disks = None
            q["disks"] = "unavailable"
        old = (self.last or {}).get("host", {}).get("disk_bytes") or {}
        host["disk_bytes"] = disks
        host["disk_rates"] = {
            k: rates(v, old.get(k), elapsed, q, "disk." + k)
            for k, v in (disks or {}).items()
        }
        return host

    def sample(self):
        ts = time.monotonic_ns()
        interval = ts - self.last["mono_ns"] if self.last else 0
        usable = 0 < interval <= TTL
        elapsed = interval / 1e9 if usable else 0
        data = dict(
            version=1,
            run=self.run,
            boot=self.boot,
            mono_ns=ts,
            utc=datetime.now(timezone.utc).isoformat(),
            quality={},
            processes=[],
        )
        data["host"] = self.host(elapsed, data["quality"])
        data["host"]["interval_ns"] = interval if usable else None
        if not usable:
            data["quality"]["interval"] = "invalid_interval" if self.last else "warmup"
        targets = self.pids or sorted(
            int(p.name) for p in self.proc.iterdir() if p.name.isdecimal()
        )
        data["omitted"] = max(0, len(targets) - self.limit)
        current = {}
        for pid in targets[: self.limit]:
            folder = self.proc / str(pid)
            q = {}
            try:
                start, state, ticks, rss = process_stat(folder / "stat")
                io = read(lambda: io_totals(folder / "io"), q, "io")
                if process_stat(folder / "stat")[0] != start:
                    raise ValueError("identity changed")
            except ERRORS as exc:
                data["quality"][str(pid)] = reason(exc)
                continue
            key = pid, start
            prev = self.procs.get(key, {})
            cpu = rates({"ticks": ticks}, prev.get("cpu"), elapsed, q, "cpu")
            item = dict(
                pid=pid,
                start_ticks=start,
                state=state,
                rss_bytes=rss * self.page,
                cpu_pct=100 * cpu["ticks_s"] / self.hz if cpu else None,
                io=io,
                io_rates=rates(io, prev.get("io"), elapsed, q, "io_rates"),
                quality=q,
            )
            current[key] = {"cpu": {"ticks": ticks}, "io": io}
            data["processes"].append(item)
        self.last, self.procs = data, current
        return data
