"""One-command, finite live defense session. Never connects an actuator."""
import argparse
import os
import socket
import subprocess
import sys
import tempfile
from pathlib import Path

from . import storage, telemetry


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--seconds", type=int, default=90)
    parser.add_argument("--cycle", action="store_true")
    args = parser.parse_args()
    if os.geteuid() == 0 or not 15 <= args.seconds <= 120 or not 1024 <= args.port <= 65535:
        parser.error("Use a regular account, 15–120 seconds and a port above 1023")
    if not os.access(Path(__file__).with_name("deadlock"), os.X_OK):
        parser.error("Build the Rust detector first. See gp1_demo/README.md")
    missing = [k for k, available in telemetry.capabilities()["psi"].items() if not available]
    if missing:
        parser.error("Pressure channels unavailable: " + ", ".join(missing))
    with socket.socket() as probe:
        try:
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            probe.bind(("127.0.0.1", args.port))
        except OSError:
            parser.error("The loopback port is unavailable. Choose another --port.")
    prefix = [sys.executable, "-B", "-m"]
    with tempfile.TemporaryDirectory(prefix="aios-defense-") as folder:
        snapshot = str(Path(folder) / "locks.json")
        home = Path(folder) / "state"
        publisher = prefix + ["gp1_demo.locks", snapshot, "--seconds", str(args.seconds - 9)]
        if args.cycle:
            publisher.append("--cycle")
        print(f"Live observer at http://127.0.0.1:{args.port}", flush=True)
        with subprocess.Popen(publisher) as app:
            subprocess.run(prefix + [
                "gp1_demo.service", "run", "--home", str(home), "--count", str(args.seconds),
                "--snapshot", snapshot, "--enrollment", "example", "--port", str(args.port),
                "--pid", str(app.pid),
            ], check=True, timeout=args.seconds + 30)
            if app.wait() != 0:
                raise RuntimeError("Lock publisher failed")
        frames = storage.window(home, args.seconds)
        states = [f["diagnostic"]["state"] for f in frames]
        expected = "observed_cycle" if args.cycle else "no_observed_cycle"
        if (len(frames) != args.seconds or expected not in states or states[-1] != "unknown"
                or (not args.cycle and "observed_cycle" in states)
                or not storage.verify(home) or (home/"permit").exists()
                or any(f["mode"] != "OBSERVE_ONLY" for f in frames)):
            raise RuntimeError("Unexpected session evidence")
        print(f"Verified {len(frames)} frames, {states.count(expected)} {expected}, "
              "expired evidence, audit chain intact, no permit")


if __name__ == "__main__":
    main()
