"""Finite, unprivileged Linux observer with local dashboard."""
import argparse
import os
import threading
import time
from pathlib import Path

from . import runtime, storage, web
from .diagnostics import TOKEN, diagnose
from .telemetry import Collector


def observe(args):
    home = args.home
    if os.geteuid() == 0:
        raise ValueError("use an unprivileged account")
    home.mkdir(mode=0o700, parents=True, exist_ok=False)
    storage.init(home)
    source = Collector(args.pid or [os.getpid()], limit=64)
    stop = threading.Event()
    with web.server(home, args.port) as http:
        threads = [
            threading.Thread(target=http.serve_forever, daemon=True),
            threading.Thread(target=runtime.monitor_health, args=(home, stop), daemon=True),
        ]
        for thread in threads:
            thread.start()
        print(f"http://127.0.0.1:{http.server_port}", flush=True)
        previous = None
        try:
            storage.audit(home, "start", run=source.run, mode="OBSERVE_ONLY")
            for i in range(args.count):
                if i:
                    time.sleep(1)
                frame = source.sample()
                diagnostic = diagnose(args.snapshot, source.boot, args.enrollment)
                frame.update(mode="OBSERVE_ONLY", diagnostic=diagnostic, input="deferred",
                             decisions=[dict(pid=p["pid"], outcome="OBSERVE", reason="read only")
                                        for p in frame["processes"]])
                if diagnostic["state"] != previous:
                    previous = diagnostic["state"]
                    storage.audit(home, "diagnostic", state=previous, run=source.run)
                storage.save(home, frame)
                print(i + 1, previous, flush=True)
        finally:
            stop.set()
            http.shutdown()
            for thread in threads:
                thread.join()
            storage.audit(home, "stop", run=source.run)
    if not storage.verify(home):
        raise RuntimeError("audit verification failed")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--home", required=True, type=Path)
    parser.add_argument("--count", type=int, default=60)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--pid", type=int, action="append")
    parser.add_argument("--snapshot", type=Path)
    parser.add_argument("--enrollment")
    args = parser.parse_args()
    if (not 1 <= args.count <= 600 or not 1024 <= args.port <= 65535
            or bool(args.snapshot) != bool(args.enrollment)
            or args.enrollment and not TOKEN.fullmatch(args.enrollment)
            or args.pid and (len(args.pid) > 64 or min(args.pid) < 1)):
        parser.error("check sample count, port, PID list and snapshot enrollment")
    os.umask(0o077)
    try:
        observe(args)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
