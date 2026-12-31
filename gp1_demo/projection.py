"""Atomic read model for the installed dashboard. No control proposals or permits."""
import json
import logging
import time
from pathlib import Path

from . import runtime, storage, web

VIEW = Path("/run/aios-view")
LIMIT = 4 * 1024 * 1024
TTL = 3_000_000_000


def publish(home):
    stamp = time.monotonic_ns()
    try:
        record = {
            "boot": runtime.BOOT.read_text().strip(),
            "stamp": stamp,
            "/api/status": runtime.status(home),
            "/api/history": web.history(home),
            "/api/audit": storage.events(home),
            "/api/capabilities": web.capabilities(),
        }
        data = storage.encode(record)
        if len(data.encode()) > LIMIT:
            raise ValueError("view exceeded size limit")
        runtime.atomic(VIEW / "view.json", data, 0o640)
    except (OSError, ValueError) as error:
        logging.warning("dashboard publication unavailable: %s", type(error).__name__)


def read(folder, route):
    with (folder / "view.json").open("rb") as stream:
        data = stream.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError("oversized projection")
    record = json.loads(data)
    now = time.monotonic_ns()
    stamp = record["stamp"]
    if record["boot"] != runtime.BOOT.read_text().strip() or not runtime.fresh(now, stamp, TTL):
        raise ValueError("expired projection")
    status = record["/api/status"]
    if status["mode"] != "OBSERVE_ONLY":
        raise ValueError("unexpected observer mode")
    # A fresh envelope cannot extend a shorter sample or watchdog deadline.
    # Apply the same deadline even when a client skips /api/status.
    if status["state"] == "ready":
        age = (now - stamp + 999999) // 1000000
        remaining = min(status["valid_ms"], TTL // 1000000) - age
        if remaining <= 0:
            raise ValueError("expired health")
        status["valid_ms"] = remaining
        diagnostic = status["diagnostic"]
        if "valid_ms" in diagnostic:
            diagnostic["valid_ms"] = max(0, diagnostic["valid_ms"] - age)
    return record[route]
