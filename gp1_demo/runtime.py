"""Independent observation health checks. No control permits."""
import sqlite3
import time
from pathlib import Path
from . import storage
from .diagnostics import fresh

BOOT = Path("/proc/sys/kernel/random/boot_id")


def watch_once(home):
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
    return state


def watchdog(home, stop):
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
