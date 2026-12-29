"""Offline WSL/Linux instrumentation with private temporary storage and aggregate output."""

import json
import math
import os
import platform
import resource
import statistics
import subprocess
import tempfile
import time
from collections import defaultdict
from pathlib import Path

from gp1_demo import runtime, storage, telemetry, web


def summarize(values):
    ordered = sorted(values)
    return dict(n=len(values), mean=statistics.mean(values), median=statistics.median(values),
                p95=ordered[math.ceil(0.95 * len(values)) - 1],
                p99=ordered[math.ceil(0.99 * len(values)) - 1], maximum=ordered[-1])


def main():
    if os.geteuid() == 0:
        raise SystemExit("Run as an ordinary account")
    times = defaultdict(list)

    def measure(name, call, *args):
        start = time.perf_counter_ns()
        result = call(*args)
        times[name].append((time.perf_counter_ns() - start) / 1e6)
        return result

    with tempfile.TemporaryDirectory() as folder:
        home = Path(folder) / "state"
        measure("init_ms", storage.init, home)
        source = telemetry.Collector([os.getpid()])
        storage.set_collector(home, source.run, "running")
        previous = None
        period = 200_000_000
        detector = Path("gp1_demo/deadlock")
        origin = time.monotonic_ns()
        for i in range(30):
            due = origin + period * i
            time.sleep(max(0, due - time.monotonic_ns()) / 1e9)
            start = time.monotonic_ns()
            times["release_lag_ms"].append((start - due) / 1e6)
            cpu = time.process_time_ns()
            frame = measure("collection_ms", source.sample)
            times["collection_cpu_ms"].append((time.process_time_ns() - cpu) / 1e6)
            frame.update(mode="OBSERVE_ONLY", diagnostic={"state": "disabled"}, input="disconnected")
            frame["decisions"] = measure("decision_ms", runtime.decide, frame, previous, None)
            measure("save_ms", storage.save, home, frame)
            measure("watch_ms", runtime.watch_once, home)
            result = measure("status_ms", runtime.status, home)
            if result["state"] != "ready":
                raise RuntimeError(result["state"])
            times["issue_to_status_ms"].append((time.monotonic_ns() - start) / 1e6)
            measure("history_ms", web.history, home)
            if detector.is_file():
                tick = time.perf_counter_ns()
                reply = subprocess.run([str(detector)], input=b"a x b\nb y a\n",
                                       capture_output=True, timeout=1, check=True)
                if reply.stdout.splitlines()[0] != b"1":
                    raise RuntimeError("missing fixture cycle")
                times["detector_ms"].append((time.perf_counter_ns() - tick) / 1e6)
            previous = frame

        for size in (10, 100, 1000, 5000):
            store = Path(folder) / str(size)
            storage.init(store)
            for i in range(size):
                storage.audit(store, "fixture", ordinal=i)
            for _ in range(21):
                if not measure(f"verify_{size}_ms", storage.verify, store):
                    raise RuntimeError("audit failure")
            times["audit_bytes"].append((store / "audit.sqlite3").stat().st_size)
        print(json.dumps(dict(
            python=platform.python_version(), kernel=platform.release(),
            peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            store_bytes=sum(p.stat().st_size for p in home.glob("*.sqlite3")),
            audit_bytes=times.pop("audit_bytes"),
            stats={k: summarize(v) for k, v in times.items()},
        ), indent=2))


if __name__ == "__main__":
    main()
