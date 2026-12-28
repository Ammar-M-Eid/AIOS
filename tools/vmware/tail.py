"""Replay the three reserved-CPU RAM tail boots and enforce both per-block floors."""

import argparse
import json
from pathlib import Path
from statistics import median

from gp1_demo.pressure_gate import eligible

from .deadlines import HISTORY, ROOT as PREVIOUS, read_boot, workload_digest
from .matched import RESERVATION, validate
from .ram_window import replay

ROOT = HISTORY / "tail"
DIRECT = HISTORY / "direct"
SPLIT = HISTORY / "split"
ARMS = "BRT"


def read_tail(path, *, direct_peer=False, split_checks=False):
    return replay(
        path, peer_lane=True, reserve_peer=True, deadlines=True,
        tail=True, direct_peer=direct_peer, split_checks=split_checks,
    )


def boot_blocks(guest, *, direct_peer=False, split_checks=False):
    if guest.get("reservation") != RESERVATION:
        raise ValueError("missing reserved placement")
    trials = guest["trials"]
    validate(
        guest["seed"], trials, reclaim=True, ram_window=True,
        peer_lane=True, deadlines=True, tail=True, direct_peer=direct_peer, split_checks=split_checks,
    )
    if trials[0]["work"]["checksum"] != workload_digest():
        raise ValueError("unexpected scratch content")

    blocks = []
    for block in range(1, 4):
        cases = {t["arm"]: t for t in trials if t["block"] == block}
        data = {arm: row["work"] for arm, row in cases.items()}
        jobs = {arm: w["jobs"] for arm, w in data.items()}
        metrics = {}
        if split_checks:
            metrics["helper_ms"] = {
                k: round(sum(w["sibling_ns"]) / 1e6, 3) for k, w in data.items()
            }
        blocks.append(dict(
            **metrics,
            block=block,
            order="".join(cases),
            applied={arm: row["applied"] for arm, row in cases.items()},
            extra_gate=cases["T"]["gate"] and not eligible("memory", cases["T"]["pre"]),
            decision_ms={arm: row["decision_ms"] for arm, row in cases.items()},
            jobs=jobs,
            retained={k: round(100 * jobs["T"] / jobs[k], 4) for k in "BR"},
            floor={k: 5 * jobs["T"] >= 4 * jobs[k] for k in "BR"},
            **{key: {arm: w[key] for arm, w in data.items()} for key in (
                "missed", "first_missed", "active_misses", "late", "p95", "queue_ms",
                "early_p95", "high_delta", "psi", "workspace",
            )},
            median_thread_ms={k: round(median(w["thread_ns"]) / 1e6, 3)
                              for k, w in data.items()},
            max_active_ms={k: round(max(t[2] for t in w["timing_ns"]) / 1e6, 3)
                           for k, w in data.items()},
        ))
    return blocks


def study(boots, *, direct_peer=False, split_checks=False):
    if len(boots) != 3 or len({b["seed"] for b in boots}) != 3:
        raise ValueError("three distinct guest launches required")
    groups = [boot_blocks(b, direct_peer=direct_peer, split_checks=split_checks) for b in boots]
    pairs = [row for group in groups for row in group]
    ref = [
        read_boot(PREVIOUS / f"boot-{i}.txt")
        for i in range(1, 4)
    ]
    if set(b["seed"] for b in ref).intersection(b["seed"] for b in boots):
        raise ValueError("historical launch reused")
    previous = sum(
        r["work"]["missed"] for b in ref for r in b["trials"] if r["arm"] == "R"
    )

    def change(p):
        return 100 * (p["p95"]["T"] / p["p95"]["B"] - 1)

    medians = [median(map(change, group)) for group in groups]
    pooled = median(map(change, pairs))
    totals = {
        key: {arm: sum(p[key][arm] for p in pairs) for arm in ARMS}
        for key in ("missed", "first_missed", "active_misses", "late", "applied")
    }
    counts = {k: sum(p["floor"][k] for p in pairs) for k in "BR"}
    minimum = {k: min(p["retained"][k] for p in pairs) for k in "BR"}
    passed = (
        totals["missed"]["T"] < min(120, previous, totals["missed"]["R"])
        and pooled <= -10 and max(medians) < 0
        and all(n == 9 for n in counts.values())
    )
    return dict(
        **({"split_checks": True} if split_checks else {}),
        direct_peer=direct_peer,
        seeds=[b["seed"] for b in boots],
        boots=groups,
        **totals,
        previous_misses=previous,
        new_admissions=sum(p["extra_gate"] for p in pairs),
        median_p95_ms={arm: median(p["p95"][arm] for p in pairs) for arm in ARMS},
        boot_changes_pct=[round(v, 3) for v in medians],
        median_change_pct=round(pooled, 3),
        min_retained_pct=minimum,
        peer_passes=counts,
        loaded_recovery_ms=[b["trials"][-1]["lease_ms"] for b in boots],
        loaded_revoke_lag_ms=[b["trials"][-1]["revoke_to_restore_ms"] for b in boots],
        passed=passed,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--direct-peer", action="store_true")
    parser.add_argument("--split-checks", action="store_true")
    parser.add_argument("boots", nargs=3, type=Path)
    args = parser.parse_args()
    options = dict(direct_peer=args.direct_peer, split_checks=args.split_checks)
    records = [read_tail(p, **options) for p in args.boots]
    print(json.dumps(study(records, **options), indent=2, allow_nan=False))
