"""Reconstruct the reserved-CPU RAM deadline comparison from three guest logs."""

import argparse
import json
from hashlib import sha256
from pathlib import Path
from statistics import median

from .matched import RESERVATION, validate
from .ram_window import replay

HISTORY = Path(__file__).resolve().parents[2] / "research" / "ram-window"
ROOT = HISTORY / "deadline"


def read_boot(path):
    return replay(path, peer_lane=True, reserve_peer=True, deadlines=True)


def workload_digest():
    # A fresh sparse guest disk returns zeros. Verify all 90 x 3 digests.
    part = sha256(bytes(4 * 1024 * 1024)).digest()
    return sha256(part * 270).hexdigest()


def compare(boot):
    if boot.get("reservation") != RESERVATION:
        raise ValueError("missing scheduler evidence")
    validate(boot["seed"], boot["trials"], reclaim=True, ram_window=True,
             peer_lane=True, deadlines=True)
    groups = []
    for block in range(1, 4):
        rows = [t for t in boot["trials"] if t["block"] == block]
        work = {t["arm"]: t["work"] for t in rows}
        b, d, r = (work[k] for k in "BDR")
        groups.append(dict(
            block=block,
            order="".join(t["arm"] for t in rows),
            applied={t["arm"]: t["applied"] for t in rows},
            history_misses={t["arm"]: [w["missed"] for w in t["pre"]] for t in rows},
            missed={k: w["missed"] for k, w in work.items()},
            active_misses={k: w["active_misses"] for k, w in work.items()},
            early_p95_ms={k: w["early_p95"] for k, w in work.items()},
            decision_ms={t["arm"]: t["decision_ms"] for t in rows},
            over_100_ms={k: w["late"] for k, w in work.items()},
            p95_ms={k: w["p95"] for k, w in work.items()},
            jobs={k: w["jobs"] for k, w in work.items()},
            peer_vs_b_pct=round(100 * r["jobs"] / b["jobs"], 3),
            peer_vs_d_pct=round(100 * r["jobs"] / d["jobs"], 3),
            floor=5 * r["jobs"] >= 4 * b["jobs"],
            floor_vs_d=5 * r["jobs"] >= 4 * d["jobs"],
        ))
    return groups


def evaluate(boots):
    if len(boots) != 3 or len({b["seed"] for b in boots}) != 3:
        raise ValueError("three independent boots required")
    groups = [compare(b) for b in boots]
    expected = workload_digest()
    if any(b["trials"][0]["work"]["checksum"] != expected for b in boots):
        raise ValueError("workload differs across boots")
    pairs = [p for group in groups for p in group]

    def effect(p):
        return 100 * (p["p95_ms"]["R"] / p["p95_ms"]["B"] - 1)

    changes = [median(map(effect, group)) for group in groups]
    overall = median(map(effect, pairs))
    totals = {key: {arm: sum(p[key][arm] for p in pairs) for arm in "BDR"}
              for key in ("missed", "active_misses", "applied", "over_100_ms")}
    previous = sum(
        row["work"]["missed"]
        for i in range(1, 4)
        for row in replay(HISTORY / "reserved" / f"boot-{i}.txt",
                          peer_lane=True, reserve_peer=True)["trials"]
        if row["arm"] == "D"
    )
    misses = totals["missed"]
    return dict(
        seeds=[b["seed"] for b in boots], boots=groups,
        **totals, previous_misses=previous,
        median_ms={k: median(p["p95_ms"][k] for p in pairs) for k in "BDR"},
        boot_medians_pct=[round(v, 3) for v in changes],
        median_pct=round(overall, 3),
        min_peer_pct=min(p["peer_vs_b_pct"] for p in pairs),
        min_peer_vs_d_pct=min(p["peer_vs_d_pct"] for p in pairs),
        peer_passes=sum(p["floor"] for p in pairs),
        peer_passes_vs_d=sum(p["floor_vs_d"] for p in pairs),
        loaded_revoke_lag_ms=[b["trials"][-1]["revoke_to_restore_ms"] for b in boots],
        loaded_recovery_ms=[b["trials"][-1]["lease_ms"] for b in boots],
        passed=(misses["R"] < min(235, previous, misses["D"])
                and overall <= -10 and max(changes) < 0
                and all(p["floor"] for p in pairs)),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("guests", nargs=3, type=Path)
    args = parser.parse_args()
    print(json.dumps(evaluate([read_boot(p) for p in args.guests]), indent=2, allow_nan=False))
