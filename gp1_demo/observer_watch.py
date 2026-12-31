"""Read-only health checks for the installed observer. Never produces permits."""
import logging
import sqlite3
import time
from pathlib import Path

from . import runtime, storage
from .audit_ipc import LEDGER

STATE = Path("/var/lib/aios")


def inspect(home):
    frames = storage.window(home)
    run = frames[0]["run"] if frames else None
    state = "ready"
    if not storage.verify(LEDGER):
        state = "audit_failure"
    elif not frames or frames[0]["boot"] != runtime.BOOT.read_text().strip():
        state = "stale"
    elif storage.collector_state(home, run) != "running" or not runtime.collector_present(home, run):
        state = "collector_missing"
    elif not runtime.fresh(time.monotonic_ns(), frames[0]["mono_ns"]):
        state = "stale"
    return state, run


def main():
    previous = None
    while True:
        try:
            state, run = inspect(STATE)
        except (OSError, ValueError, RuntimeError, KeyError, TypeError, sqlite3.Error):
            state, run = "unavailable", None
        if state != previous:
            logging.info("observer health=%s", state)
            previous = state
        report = dict(state=state, run=run, boot=runtime.BOOT.read_text().strip(),
                      mono_ns=time.monotonic_ns())
        runtime.atomic(runtime.REPORT, storage.encode(report), 0o640)
        time.sleep(0.5)


if __name__ == "__main__":
    main()
