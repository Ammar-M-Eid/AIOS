"""Replay the paired memory window using only redacted guest records."""

import argparse
import json
from pathlib import Path
from statistics import median

from .matched import RESERVATION, parse


def replay(path, *, peer_lane=False, reserve_peer=False, deadlines=False, tail=False, direct_peer=False, split_checks=False, startup=False, tiled=False, paced=False):
    return parse(
        path.read_text(encoding="utf8", errors="replace"),
        reclaim=True,
        ram_window=True,
        peer_lane=peer_lane,
        reserve_peer=reserve_peer,
        deadlines=deadlines,
        tail=tail,
        direct_peer=direct_peer,
        split_checks=split_checks,
        startup=startup,
        tiled=tiled, paced=paced,
    )


def compare(boot):
    pairs = []
    for block in (1, 2, 3):
        rows = {r["arm"]: r for r in boot["trials"] if r["block"] == block}
        baseline, candidate = rows["B"], rows["D"]
        b, d = baseline["work"], candidate["work"]
        change = 100 * (d["p95"] / b["p95"] - 1)
        retained = 100 * d["jobs"] / b["jobs"]
        pairs.append(
            dict(
                block=block,
                applied=candidate["applied"],
                b_ms=b["p95"],
                d_ms=d["p95"],
                change_pct=round(change, 3),
                b_jobs=b["jobs"],
                d_jobs=d["jobs"],
                peer_pct=round(retained, 3),
                faster=d["p95"] < b["p95"],
                floor=5 * d["jobs"] >= 4 * b["jobs"],
                b_missed=b["missed"],
                d_missed=d["missed"],
                b_high=b["high_delta"],
                d_high=d["high_delta"],
                b_early_ms=b["early_p95"],
                d_early_ms=d["early_p95"],
                b_high_count=baseline["high_events"],
                d_high_count=candidate["high_events"],
                b_peak_kib=baseline["peak_kib"],
                d_peak_kib=candidate["peak_kib"],
                b_ready_ms=baseline["decision_ms"],
                d_ready_ms=candidate["decision_ms"],
                # Charge the one-off decision to every response as a sensitivity check.
                with_setup_pct=round(
                    100
                    * (
                        (d["p95"] + candidate["decision_ms"])
                        / (b["p95"] + baseline["decision_ms"])
                        - 1
                    ),
                    3,
                ),
                lease_ms=candidate["lease_ms"],
            )
        )
    return pairs


def evaluate(boots):
    """Use one vote per block, with an independent peer floor in each block."""
    if len(boots) != 3 or len({q["seed"] for q in boots}) != 3:
        raise ValueError("need three distinct starts")
    if any(len(b["trials"]) != 7 for b in boots):
        raise ValueError("use deadline replay for three-arm blocks")
    profiles = {"peer_cpu" in t for boot in boots for t in boot["trials"]}
    if len(profiles) != 1:
        raise ValueError("mixed scheduling profiles")
    enrolled = {"reservation" in b for b in boots}
    if any(b.get("reservation", RESERVATION) != RESERVATION for b in boots):
        raise ValueError("unverified kernel reservation")
    if len(enrolled) != 1 or (True in enrolled and False in profiles):
        raise ValueError("cannot mix reserved and affinity-only guests")
    groups = [compare(q) for q in boots]
    pairs = [p for group in groups for p in group]

    def effect(row):
        return 100 * (row["d_ms"] / row["b_ms"] - 1)

    changes = [median(map(effect, group)) for group in groups]
    retained = min(100 * p["d_jobs"] / p["b_jobs"] for p in pairs)
    overall = median(map(effect, pairs))
    result = dict(
        peer_lane=profiles.pop(),
        seeds=[b["seed"] for b in boots],
        boots=groups,
        boot_medians=[round(n, 3) for n in changes],
        median_pct=round(overall, 3),
        min_peer_pct=round(retained, 3),
        wins=sum(p["faster"] for p in pairs),
        all_pairs_faster=all(p["faster"] for p in pairs),
        full_b_ms=median(p["b_ms"] for p in pairs),
        full_d_ms=median(p["d_ms"] for p in pairs),
        applied=sum(p["applied"] for p in pairs),
        peer_passes=sum(p["floor"] for p in pairs),
        b_missed=sum(p["b_missed"] for p in pairs),
        d_missed=sum(p["d_missed"] for p in pairs),
        loaded_recovery_ms=[b["trials"][-1]["lease_ms"] for b in boots],
        passed=(
            all(n < 0 for n in changes)
            and all(p["floor"] for p in pairs)
            and overall <= -10
        ),
    )
    if enrolled.pop():
        result["reserve_peer"] = True
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--peer-lane",
        action="store_true",
        help="require an affinity marker and both worker assignments",
    )
    cli.add_argument(
        "--reserve-peer",
        action="store_true",
        help="require both live isolation reports",
    )
    cli.add_argument("guests", nargs=3, type=Path)
    args = cli.parse_args()
    if args.reserve_peer and not args.peer_lane:
        cli.error("--reserve-peer requires --peer-lane")
    print(
        json.dumps(
            evaluate(
                [
                    replay(
                        path, peer_lane=args.peer_lane, reserve_peer=args.reserve_peer
                    )
                    for path in args.guests
                ]
            ),
            indent=2,
            allow_nan=False,
        )
    )
