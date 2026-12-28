"""Validate a complete private serial run before publishing numeric trial rows."""

import argparse
import json
import math
import random
import re
import statistics
from pathlib import Path

from .results import extract
from .study import SEED

RESOURCES = ("cpu", "memory", "io")


def validate(rows, *, incomplete_pilot=False):
    rng = random.Random(SEED)
    order = []
    for resource in RESOURCES:
        order.extend([(resource, 0, "solo"), (resource, 0, "delay")])
        for block in range(1, 4):
            order.extend((resource, block, arm) for arm in rng.sample("ABCD", 4))
        order.append((resource, 0, "F"))
    # The pilot stopped before the final loaded fault injection.
    if incomplete_pilot and order.pop() != ("io", 0, "F"):
        raise ValueError("unexpected pilot sequence")
    if type(rows) is not list or len(rows) != len(order):
        raise ValueError("incomplete experiment")
    for row, case in zip(rows, order):
        resource, block, arm = case
        fields = {
            "resource",
            "block",
            "arm",
            "prior",
            "pre",
            "gate",
            "applied",
            "setting",
            "work",
            "service_cpu_ms",
            "peak_kib",
            "high_events",
            "restored",
            "oom",
        }
        if resource == "io":
            fields.add("disk_ops")
        if (
            type(row) is not dict
            or set(row) != fields
            or (row["resource"], row["block"], row["arm"]) != case
        ):
            raise ValueError("unexpected arm, order or columns")
        if (
            type(row["block"]) is not int
            or type(row["pre"]) is not list
            or len(row["pre"]) != 2
        ):
            raise ValueError("invalid block or history")
        for key in fields - {
            "resource",
            "arm",
            "block",
            "pre",
            "prior",
            "restored",
            "setting",
            "gate",
            "applied",
            "work",
        }:
            nonnegative(row[key], key)
        if (
            any(type(row[k]) is not int for k in ("oom", "peak_kib", "high_events"))
            or type(row.get("disk_ops", 1)) is not int
        ):
            raise ValueError("invalid event counter")
        if row["oom"] or row.get("disk_ops", 1) <= 0 or row["peak_kib"] <= 0:
            raise ValueError("failed workload")
        for window, size in zip([*row["pre"], row["work"]], (8, 8, 30)):
            if type(window) is not dict or set(window) != {
                "n",
                "p50",
                "p95",
                "missed",
                "late",
                "queue_ms",
                "drained_ms",
                "jobs",
                "psi",
                "cpu",
            }:
                raise ValueError("wrong window schema")
            for key, val in window.items():
                nonnegative(val, key)
            if any(type(window[k]) is not int for k in ("n", "late", "missed", "jobs")):
                raise ValueError("non-integer counts")
            if (
                window["n"] != size
                or window["p50"] > window["p95"]
                or not window["p95"]
                or (window["p95"] > 25 and window["missed"] < (2 if size == 30 else 1))
                or (window["p95"] > 100 and window["late"] < (2 if size == 30 else 1))
                or (window["p50"] > 25 and window["missed"] <= size // 2)
                or (window["p50"] > 100 and window["late"] <= size // 2)
                or not window["late"] <= window["missed"] <= size
                or (arm == "solo" and window["jobs"])
                or (arm != "solo" and size == 30 and window["jobs"] == 0)
            ):
                raise ValueError("inconsistent window")
        eligible = all(w["missed"] >= 2 and w["psi"] >= 1 for w in row["pre"])
        active = arm in ("C", "F") or (arm == "D" and eligible)
        prior, new = (
            ("67108864", "134217728") if resource == "memory" else ("100", "150")
        )
        if (
            row["gate"] is not eligible
            or row["applied"] is not active
            or row["prior"] != prior
            or row["restored"] != prior
            or row["setting"] != (new if active else prior)
        ):
            raise ValueError("gate or recovery mismatch")


def nonnegative(value, field):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError("invalid measurement " + field)


def parse(text):
    # Plymouth can reset character sets or color mid-line on the serial TTY.
    text = re.sub(r"\x1b(?:\[[0-9;]*m|\(B)", "", text)
    controls = extract(text)
    if "Traceback (most recent call last)" in text or "FAILED (errors=" in text:
        raise ValueError("test exception in serial evidence")
    markers = (
        "AIOS_LAB_BEGIN",
        "AIOS_CONTROL_PASS",
        "AIOS_STUDY_PASS",
        "AIOS_LAB_PASS",
    )
    if any(text.count(m) != 1 for m in markers) or sorted(
        markers, key=text.index
    ) != list(markers):
        raise ValueError("missing or out-of-order guest evidence")
    if (
        not re.search(r"Ran 29 tests in [0-9.]+s", text)
        or "7 passed; 0 failed" not in text
    ):
        raise ValueError("missing guest suite counts")
    if text.count("AIOS_WORK ") != 45:
        raise ValueError("incomplete guest study")
    rows = [json.loads(line) for line in re.findall(r"AIOS_WORK (\{[^\r\n]+\})", text)]
    validate(rows)
    if (
        not text.index("AIOS_CONTROL_PASS")
        < text.index("AIOS_WORK ")
        <= text.rindex("AIOS_WORK ")
        < text.index("AIOS_STUDY_PASS")
    ):
        raise ValueError("misplaced workload measurements")
    return dict(controls=controls, trials=rows)


def summarize(rows):
    validate(rows)
    output = {}
    for resource in RESOURCES:
        group = [r for r in rows if r["resource"] == resource]
        blocks = [
            {r["arm"]: r["work"] for r in group if r["block"] == i} for i in range(1, 4)
        ]
        effects = {}
        for candidate, reference in ("BA", "CB", "DB", "DC"):
            change = []
            retained = []
            passes = []
            for block in blocks:
                x, y = block[candidate], block[reference]
                passes.append(
                    (
                        x["p95"] <= 0.9 * y["p95"],
                        y["jobs"] > 0 and x["jobs"] >= 0.8 * y["jobs"],
                    )
                )
                change.append(round(100 * (x["p95"] / y["p95"] - 1), 2))
                retained.append(
                    round(100 * x["jobs"] / y["jobs"], 2) if y["jobs"] else None
                )
            effects[candidate + "-" + reference] = dict(
                meets_budget=sum(v[0] for v in passes) >= 2
                and all(v[1] for v in passes),
                p95_change_pct=change,
                peer_retained_pct=retained,
            )
        arms = {}
        for arm in "ABCD":
            runs = [r for r in group if r["arm"] == arm]

            def median(key, runs=runs):
                return statistics.median(r["work"][key] for r in runs)

            arms[arm] = dict(
                p50_ms=median("p50"),
                p95_ms=median("p95"),
                peer_jobs=median("jobs"),
                psi_pct=median("psi"),
                misses=sum(r["work"]["missed"] for r in runs),
                late=sum(r["work"]["late"] for r in runs),
                changes=sum(r["applied"] for r in runs),
                service_ms=statistics.median(r["service_cpu_ms"] for r in runs),
            )
        for candidate in ("C", "D"):
            entry = effects[candidate + "-B"]
            entry["median_change_pct"] = statistics.median(entry["p95_change_pct"])
        output[resource] = dict(arms=arms, paired=effects)
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("serial", type=Path)
    args = parser.parse_args()
    data = parse(args.serial.read_text(errors="replace"))
    print(
        json.dumps(
            {**data, "summary": summarize(data["trials"])}, indent=2, allow_nan=False
        )
    )
