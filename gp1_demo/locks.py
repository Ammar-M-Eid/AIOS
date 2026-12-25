"""A finite, opt-in application. Run from the repository root via python3 -m gp1_demo.locks."""

import argparse
import threading
import time
from pathlib import Path

from .diagnostics import Registry


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--cycle", action="store_true")
    parser.add_argument("--seconds", type=int, default=30)
    args = parser.parse_args()
    if not 1 <= args.seconds <= 120 or args.snapshot.exists():
        parser.error("use 1-120 seconds and a new snapshot path")
    reg = Registry("example")
    a, b = reg.mutex(), reg.mutex()
    ready = threading.Barrier(2)

    def worker(first, second):
        with first:
            ready.wait(timeout=3)
            if args.cycle:
                with second:
                    pass
            else:
                time.sleep(0.5)

    for pair in ((a, b), (b, a)):
        threading.Thread(target=worker, args=pair, daemon=True).start()
    for _ in range(args.seconds * 4):
        reg.publish(args.snapshot)
        time.sleep(0.25)


if __name__ == "__main__":
    main()
