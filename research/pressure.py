"""Private, offline comparison. Publish only aggregate rows."""
import csv
import io
import json
import math
import statistics
import sys
import zipfile
from pathlib import Path

from tools.validate_inventory import validate


def phase(rows, key, start, stop):
    counter = key + "_psi_some_total_us"
    values = []
    for left, right in zip(rows, rows[1:]):
        a = int(left["monotonic_timestamp_ns"])
        b = int(right["monotonic_timestamp_ns"])
        if a < start or b > stop:
            continue
        delta = int(right[counter]) - int(left[counter])
        if delta < 0 or not 0 < b - a <= 1_500_000_000:
            raise ValueError("counter reset or timing gap")
        sample = (float(right["cpu_busy_pct"]), float(right[key + "_psi_some_avg10"]),
                  100_000 * delta / (b - a))
        if not all(math.isfinite(v) and v >= 0 for v in sample) or max(sample[:2]) > 100:
            raise ValueError("invalid percentage")
        values.append(sample)
    if not values:
        raise ValueError("empty phase")
    return values


def compare(path):
    checks = validate(path, inspect=True)
    if not checks or not all(item["hash_ok"] for item in checks):
        raise ValueError("archive hash failure")
    groups = {}
    for trial in json.loads(path.read_text(encoding="utf8"))["trials"]:
        if trial["status"] != "complete":
            continue
        key = trial["resource"]
        with zipfile.ZipFile(path.parent / trial["archive"]) as z:
            events = json.loads(z.read("labels.json"))["events"]
            with z.open(next(n for n in z.namelist() if n.endswith(".csv"))) as f:
                rows = list(csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")))
        baseline, start, end = (events[k]["monotonic_timestamp_ns"]
                                for k in ("baseline_start", "load_start", "load_end"))
        if not baseline < start < end:
            raise ValueError("invalid phase order")
        group = groups.setdefault(key, {})
        if trial["condition"] in group:
            raise ValueError("this pilot expects one pair per resource")
        observed = events["probe_observed"]["monotonic_timestamp_ns"]
        finished = events["probe_completed"]["monotonic_timestamp_ns"]
        if not start + 24_000_000_000 <= observed <= start + 27_000_000_000 <= end:
            raise ValueError("probe outside pilot window")
        if not observed <= finished <= end or end < start + 66_000_000_000:
            raise ValueError("incomplete phase")
        group[trial["condition"]] = {
            "baseline": phase(rows, key, baseline, start),
            "load": phase(rows, key, start, end),
            "early": phase(rows, key, start, start + 24_000_000_000),
            "late": phase(rows, key, start + 27_000_000_000, start + 66_000_000_000),
        }
    results = []
    for key, pair in sorted(groups.items()):
        for i, metric in enumerate(["cpu_busy_pct", "psi_some_avg10", "psi_some_delta_pct"]):
            result = dict(resource=key, metric=metric)
            for name in ("baseline", "load", "early", "late"):
                control, stall = ([v[i] for v in pair[c][name]] for c in ("control", "stall"))
                result[name] = dict(control_n=len(control), stall_n=len(stall),
                                    control=round(statistics.median(control), 4),
                                    stall=round(statistics.median(stall), 4),
                                    rank_auc=round(rank_auc(control, stall), 4))
            if i == 2:
                totals = [x[i] for run in pair.values() for x in run["load"]]
                result["load_over_100"] = sum(x > 100 for x in totals)
                result["load_max"] = round(max(totals), 5)
                controls, stalls = ([min(v[i], 100) for v in pair[c]["load"]]
                                    for c in ("control", "stall"))
                result["capped_load_auc"] = round(rank_auc(controls, stalls), 4)
            results.append(result)
    return results


def rank_auc(control, stall):
    wins = sum((x > y) + .5 * (x == y) for x in stall for y in control)
    return wins / (len(control) * len(stall))


if __name__ == "__main__":
    print(json.dumps(compare(Path(sys.argv[1])), indent=2, allow_nan=False))
