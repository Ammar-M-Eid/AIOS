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
STARTUP = HISTORY / "startup"
TILES = HISTORY / "tiles"
ARMS = "BRT"


def read_tail(path, *, direct_peer=False, split_checks=False, startup=False, tiled=False, paced=False):
    return replay(
        path, peer_lane=True, reserve_peer=True, deadlines=True,
        tail=True, direct_peer=direct_peer, split_checks=split_checks, startup=startup, tiled=tiled, paced=paced,
    )


def boot_blocks(guest, *, direct_peer=False, split_checks=False, startup=False, tiled=False, paced=False):
    if guest.get("reservation") != RESERVATION:
        raise ValueError("missing reserved placement")
    trials = guest["trials"]
    validate(
        guest["seed"], trials, reclaim=True, ram_window=True,
        peer_lane=True, deadlines=True, tail=True, direct_peer=direct_peer, split_checks=split_checks, startup=startup, tiled=tiled, paced=paced,
    )
    if trials[0]["work"]["checksum"] != workload_digest():
        raise ValueError("unexpected scratch content")

    blocks = []
    for block in range(1, 4):
        cases = {t["arm"]: t for t in trials if t["block"] == block}
        data = {arm: row["work"] for arm, row in cases.items()}
        jobs = {arm: w["jobs"] for arm, w in data.items()}
        metrics = {}
        if startup:
            metrics.update(setup_ms={}, teardown_ms={}, first_ms={}, first_issue_ms={},
                           first_cpu_ms={}, first_helper_ms={}, miss_indices={})
            for key, window in data.items():
                issue, end, _ = window["timing_ns"][0]
                metrics["first_ms"][key] = round(end / 1e6, 6)
                metrics["first_issue_ms"][key] = round(issue / 1e6, 6)
                metrics["first_cpu_ms"][key] = round(window["thread_ns"][0] / 1e6, 6)
                metrics["first_helper_ms"][key] = round(sum(window["sibling_ns"][:1]) / 1e6, 6)
                metrics["setup_ms"][key] = round(window["startup_ns"] / 1e6, 6)
                metrics["teardown_ms"][key] = round(window["teardown_ns"] / 1e6, 6)
                metrics["miss_indices"][key] = [
                    i for i, (_, f, _) in enumerate(window["timing_ns"])
                    if f - i * 50_000_000 > 25_000_000
                ]
        if paced:
            metrics["front_wait_ns"] = {k: w["front_wait_ns"] for k, w in data.items()}
            metrics["peer_pauses"] = {k: w["peer_pauses"] for k, w in data.items()}
            metrics["first_500ms_max_issue_lag_ns"] = {
                k: max(row[0] - i * 50_000_000 for i, row in enumerate(w["timing_ns"][:10]))
                for k, w in data.items()
            }
        if tiled:
            metrics["clock_overlaps"] = {
                arm: [i for i, (triple, cpu) in enumerate(
                    zip(win["timing_ns"], win["thread_ns"])
                ) if cpu > triple[2] + 1_000_000]
                for arm, win in data.items()
            }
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


def study(boots, *, direct_peer=False, split_checks=False, startup=False, tiled=False, paced=False):
    if len(boots) != 3 or len({b["seed"] for b in boots}) != 3:
        raise ValueError("three distinct guest launches required")
    groups = [
        boot_blocks(b, direct_peer=direct_peer, split_checks=split_checks, startup=startup, tiled=tiled, paced=paced)
        for b in boots
    ]
    if paced:
        if [b["trials"][0]["arm"] for b in boots] != list("BRT"):
            raise ValueError("expected opening arms B, R, T in boot order")
        for directory in (STARTUP, TILES):
            if set(json.loads((directory / "summary.json").read_text())["seeds"]).intersection(
                    b["seed"] for b in boots):
                raise ValueError("reused startup boot")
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
    extra = {}
    if startup:
        archived = [
            read_tail(SPLIT / f"boot-{n}.txt", direct_peer=True, split_checks=True)
            for n in (1, 2, 3)
        ]
        if {g["seed"] for g in archived}.intersection(b["seed"] for b in boots):
            raise ValueError("prior split boot reused")
        old = [t["work"] for g in archived for t in g["trials"] if t["arm"] == "T"]
        prior = {k: sum(w[k] for w in old) for k in ("missed", "first_missed")}
        passed = (
            passed
            and totals["missed"]["T"] < prior["missed"]
            and totals["first_missed"]["T"] < min(
                prior["first_missed"], totals["first_missed"]["R"]
            )
        )
        extra = dict(
            startup=True, previous_split=prior,
            previous_first_ms=[round(w["timing_ns"][0][1] / 1e6, 6) for w in old],
            median_setup_ms={arm: median(row["setup_ms"][arm] for row in pairs) for arm in ARMS},
            median_first_ms={arm: median(row["first_ms"][arm] for row in pairs) for arm in ARMS},
            minimum_copies={k: min(row["jobs"][k] for row in pairs) for k in ARMS},
            after_30={k: totals["missed"][k] - totals["first_missed"][k] for k in ARMS},
            first_request_misses={
                k: sum(0 in row["miss_indices"][k] for row in pairs) for k in ARMS
            },
        )
    return dict(
        **extra,
        **({"paced": True} if paced else {}),
        **({"tiled": True} if tiled else {}),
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
    parser.add_argument("--startup", action="store_true", help="same gate vs the previous split worker")
    parser.add_argument("--tiled", action="store_true", help="production of full four-MiB hashes in tiles")
    parser.add_argument("--paced", action="store_true")
    parser.add_argument("boots", nargs=3, type=Path)
    args = parser.parse_args()
    options = dict(direct_peer=args.direct_peer, split_checks=args.split_checks, startup=args.startup, tiled=args.tiled, paced=args.paced)
    records = [read_tail(p, **options) for p in args.boots]
    print(json.dumps(study(records, **options), indent=2, allow_nan=False))
