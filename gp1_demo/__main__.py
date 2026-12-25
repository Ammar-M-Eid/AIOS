"""Bounded, read-only summary of Linux telemetry. No control interfaces."""
import argparse
import json
import os
import time

from .telemetry import Collector, capabilities


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--samples", type=int, default=3)
    parser.add_argument("--interval", type=float, default=0.5)
    args = parser.parse_args()
    if not 2 <= args.samples <= 30 or not 0.2 <= args.interval <= 3:
        parser.error("samples must be 2–30 and interval 0.2–3 seconds")
    if os.name != "posix" or not os.path.exists("/proc/stat"):
        parser.error("Linux procfs required")
    caps = capabilities()
    collector = Collector([os.getpid()], limit=1)
    rows = []
    for i in range(args.samples):
        if i:
            time.sleep(args.interval)
        frame = collector.sample()
        host = frame["host"]
        rows.append({
            "cpu_util_pct": host["cpu_pct"]["cpu"],
            "psi_some_avg10_pct": {
                k: v["some"]["avg10_pct"] if v else None
                for k, v in host["psi"].items()
            },
            "quality_flags": sorted(set(frame["quality"].values())),
            "own_process_readable": bool(frame["processes"]),
        })
    print(json.dumps({
        "mode": "OBSERVE_ONLY", "scope": "host PSI and own process only",
        "environment": caps, "samples": rows,
        "limitations": ["No labels, model, policy or control evaluated",
                        "PSI averages describe past pressure"],
    }, indent=2))


if __name__ == "__main__":
    main()
