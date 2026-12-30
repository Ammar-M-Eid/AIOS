"""Recheck fresh-boot observations and compute paired latency and peer outcomes."""

import argparse
import json
import math
import random
import re
import statistics
from pathlib import Path

from gp1_demo.pressure_gate import eligible
from .results import extract
from .study_results import nonnegative

RESOURCES = ("cpu", "memory", "io")
ARMS = "ABCD"
HOME = Path(__file__).resolve().parents[2] / "research" / "matched"


def order(seed, *, reclaim=False, ram_window=False, deadlines=False, tail=False, opening=None):
    if type(seed) is not int or not 0 <= seed < 2**31:
        raise ValueError("bad experiment seed")
    rng = random.Random(seed)
    sequence = rng.sample(list(RESOURCES), 3)
    if ram_window:
        for block in range(1, 4):
            if opening:
                first = ("BRT".index(opening) + block - 1) % 3
                for j in range(3):
                    yield "memory", block, "BRT"[(first + j) % 3]
                continue
            for arm in (rng.sample("BRT" if tail else "BDR", 3) if deadlines else rng.sample("BD", 2)):
                yield "memory", block, arm
        yield "memory", 0, "F"
        return
    for r in ["memory"] if reclaim else sequence:
        yield r, 0, "solo"
        yield r, 0, "delay"
        for block in range(1, 4):
            for arm in rng.sample(ARMS, 4):
                yield r, block, arm
        yield r, 0, "F"


def check_window(w, n, solo):
    fields = {
        "n",
        "p50",
        "p95",
        "high_delta",
        "active_misses",
        "early_p95",
        "missed",
        "late",
        "queue_ms",
        "drained_ms",
        "jobs",
        "psi",
        "cpu",
    }
    if type(w) is not dict or set(w) != fields:
        raise ValueError("unknown window")
    for k, v in w.items():
        nonnegative(v, k)
    if any(
        type(w[k]) is not int
        for k in ("n", "high_delta", "active_misses", "missed", "late", "jobs")
    ):
        raise ValueError("noninteger counters")
    if (
        w["n"] != n
        or not 0 < w["p50"] <= w["p95"]
        or w["early_p95"] <= 0
        or not 0 <= w["late"] <= w["missed"] <= n
        or w["active_misses"] > w["missed"]
        or (solo and w["jobs"])
        or (not solo and n == 90 and not w["jobs"])
    ):
        raise ValueError("inconsistent window")
    for percent, metric in [(50, "p50"), (95, "p95")]:
        rank = math.ceil(percent * n / 100)
        for budget, count in [(25, "missed"), (100, "late")]:
            if w[metric] > budget and w[count] <= n - rank:
                raise ValueError("incompatible percentile")


def check_copies(win, direct):
    view = win.pop("peer_view", None)
    copied = win.pop("copied_bytes", None)
    verified = win.pop("verified_bytes", None)
    jobs = win.get("jobs")
    if (any(type(v) is not int for v in (jobs, view, copied, verified))
            or view != int(direct) or jobs < 24 or verified != 96 * 2**20
            or copied != jobs * 4 * 2**20):
        raise ValueError("inconsistent background work")


def check_startup(win, enabled):
    """Validate synchronous construction and teardown inside measured jobs."""
    init = win.pop("startup_ns", None)
    close = win.pop("teardown_ns", None)
    if (type(init) is not int or type(close) is not int
            or min(init, close) < 0 or enabled and min(init, close) == 0
            or not enabled and (init or close)):
        raise ValueError("invalid workspace lifetime")
    t = win.get("timing_ns")
    if (type(t) is not list or len(t) != 90
            or any(type(t[i]) is not list or len(t[i]) != 3
                   or type(t[i][2]) is not int or cost > t[i][2]
                   for i, cost in [(0, init), (-1, close)])):
        raise ValueError("setup or teardown outside active service")


def check_samples(win, expected, *, tiled=False):
    """Verify every arrival from the guest monotonic clock before aggregating."""
    mode = win.pop("workspace", None)
    if type(mode) is not int or mode != expected:
        raise ValueError("incorrect scratch profile")
    timing = win.pop("timing_ns", None)
    thread = win.pop("thread_ns", None)
    if (type(timing) is not list or type(thread) is not list
            or len(timing) != 90 or len(thread) != 90):
        raise ValueError("incomplete request samples")
    previous = 0
    elapsed = []
    start_lags = []
    active_count = 0
    for i, (sample, cpu) in enumerate(zip(timing, thread)):
        if (type(sample) is not list or len(sample) != 3
                or any(type(v) is not int for v in sample)
                or type(cpu) is not int or cpu <= 0):
            raise ValueError("bad time sample")
        issue, finish, active = sample
        release = i * 50_000_000
        # Thread CPU stops just AFTER the wall-clock finish. New guest
        # recordings therefore bound it by the next issue, when available.
        # Keep the historical check for older profiles and the last job.
        limit = active
        if tiled and i + 1 < len(timing):
            nxt = timing[i + 1]
            if type(nxt) is not list or len(nxt) != 3 or type(nxt[0]) is not int:
                raise ValueError("invalid successor")
            limit = nxt[0] - issue
        if (issue < max(previous, release) or not 0 < active <= finish - issue
                or cpu > limit + 1_000_000):
            raise ValueError("invalid request clocks")
        previous = finish
        elapsed.append(finish - release)
        start_lags.append(issue - release)
        active_count += active > 25_000_000
    # Include a whole-burst check so gaps between requests cannot inflate
    # the total primary CPU budget. The helper has its own thread clock.
    if tiled and sum(thread) > sum(row[2] for row in timing) + 1_000_000:
        raise ValueError("thread CPU exceeds burst service")
    first = win.pop("first_missed", None)
    if type(first) is not int or first != sum(v > 25_000_000 for v in elapsed[:30]):
        raise ValueError("wrong first-window count")
    ordered = sorted(elapsed)
    derived = dict(
        active_misses=active_count,
        missed=sum(v > 25_000_000 for v in elapsed),
        late=sum(v > 100_000_000 for v in elapsed),
        p50=round(ordered[44] / 1e6, 3),
        p95=round(ordered[85] / 1e6, 3),
        early_p95=round(sorted(elapsed[:30])[28] / 1e6, 3),
        queue_ms=round(max(start_lags) / 1e6, 3),
        drained_ms=round(max(0, previous - 4_500_000_000) / 1e6, 3),
    )
    if any(win.get(key) != value for key, value in derived.items()):
        raise ValueError("scored timings disagree")


def matrix_size(reclaim, ram_window, deadlines):
    if ram_window:
        return 10 if deadlines else 7
    return 15 if reclaim else 45


def validate(
    seed, trials, *, reclaim=False, ram_window=False, peer_lane=False, deadlines=False, tail=False, direct_peer=False, split_checks=False, startup=False, tiled=False, paced=False
):
    if tiled and not startup:
        raise ValueError("tiled replay requires startup mode")
    if startup and not split_checks:
        raise ValueError("startup requires enrolled helper")
    if split_checks and not direct_peer:
        raise ValueError("split treatment needs direct peer")
    if direct_peer and not tail:
        raise ValueError("peer views require tail timing")
    if tail and not deadlines:
        raise ValueError("tail study requires burst evidence")
    if deadlines and not peer_lane:
        raise ValueError("deadlines require peer placement")
    digest = None
    if peer_lane and not ram_window:
        raise ValueError("peer placement requires RAM window")
    if not isinstance(trials, list) or len(trials) != matrix_size(reclaim, ram_window, deadlines):
        raise ValueError("unexpected matrix size")
    opening = None
    if paced:
        if not tiled or not isinstance(trials[0], dict) or trials[0].get("arm") not in ("B", "R", "T"):
            raise ValueError("invalid paced opening")
        opening = trials[0]["arm"]
    for r, (kind, block, arm) in zip(
        trials, order(seed, reclaim=reclaim, ram_window=ram_window, deadlines=deadlines, tail=tail, opening=opening)
    ):
        keys = {
            "resource",
            "block",
            "arm",
            "prior",
            "pre",
            "gate",
            "legacy",
            "applied",
            "setting",
            "work",
            "service_cpu_ms",
            "peak_kib",
            "high_events",
            "restored",
            "oom",
        }
        if not isinstance(r, dict):
            raise ValueError("invalid experiment row")
        if ram_window:
            keys.update(("end_setting", "end_ms", "lease_ms", "decision_ms"))
            if arm == "F":
                keys.add("revoke_to_restore_ms")
            if peer_lane:
                keys.update(("front_cpu", "peer_cpu"))
                if (
                    type(r.get("front_cpu")) is not int
                    or r["front_cpu"] != 0
                    or type(r.get("peer_cpu")) is not int
                    or r["peer_cpu"] != 1
                ):
                    raise ValueError("invalid guest placement")
        if kind == "io":
            keys.add("disk_ops")
        if set(r) != keys or (r["resource"], r["block"], r["arm"]) != (
            kind,
            block,
            arm,
        ):
            raise ValueError("case, schema or randomized order changed")
        if (
            type(r["block"]) is not int
            or type(r["pre"]) is not list
            or len(r["pre"]) != 2
        ):
            raise ValueError("invalid block")
        for k in ("oom", "high_events", "peak_kib", "disk_ops"):
            if type(r.get(k, 1)) is not int or r.get(k, 1) < 0:
                raise ValueError("invalid kernel counter")
        nonnegative(r["service_cpu_ms"], "service time")
        if r["oom"] or not r["peak_kib"] or not r.get("disk_ops", 1):
            raise ValueError("workload failed")
        for win, count in zip([*r["pre"], r["work"]], (8, 8, 90)):
            if deadlines and count == 90:
                if not isinstance(win, dict):
                    raise ValueError("missing scored burst")
                win = win.copy()
                proof = win.pop("checksum", None)
                maps = win.pop("mappings", None)
                uses_buffer = arm in ("R", "T", "F") and r["applied"]
                if paced:
                    wait = win.pop("front_wait_ns", -1)
                    if wait is not None and (type(wait) is not int or wait <= 0):
                        raise ValueError("invalid run-queue wait")
                    pauses = win.pop("peer_pauses", None)
                    enabled = uses_buffer and arm in ("T", "F")
                    if (type(pauses) is not int or type(win.get("jobs")) is not int
                            or not 0 <= pauses <= win["jobs"] // 4
                            or bool(pauses) != enabled):
                        raise ValueError("invalid peer pacing evidence")
                if tail:
                    mode = 1 if direct_peer or arm == "R" else 2
                    split = split_checks and uses_buffer and (startup or arm in ("T", "F"))
                    if split_checks:
                        sibling = win.pop("sibling_ns", None)
                        if (type(sibling) is not list or len(sibling) != (90 if split else 0)
                                or any(type(c) is not int or c <= 0 for c in sibling)):
                            raise ValueError("unverified helper accounting")
                        mode = 4 if split else mode
                    if startup:
                        if split and arm != "R":
                            mode = 6 if tiled else 5
                        check_startup(win, uses_buffer)
                    check_samples(win, mode if uses_buffer else 0, tiled=tiled)
                    if paced and wait is not None:
                        times = r["work"]["timing_ns"]
                        if wait > times[9][1] - times[0][0]:
                            raise ValueError("run-queue wait exceeds elapsed time")
                    if direct_peer:
                        check_copies(win, arm in ("T", "F") or startup and arm == "R")
                expected_maps = 1 if uses_buffer else 270
                if tail and split:
                    expected_maps = 2
                if type(maps) is not int or maps != expected_maps:
                    raise ValueError("wrong mapping count")
                if not isinstance(proof, str) or not re.fullmatch("[0-9a-f]{64}", proof):
                    raise ValueError("missing workload digest")
                if digest is not None and proof != digest:
                    raise ValueError("unequal work")
                digest = proof
            check_window(win, count, arm == "solo")
        old = all(x["missed"] >= 2 and x["psi"] >= 1 for x in r["pre"])
        rule = eligible(kind, r["pre"], near_budget=tail and (arm == "T" or startup and arm == "R"))
        changed = arm in ("C", "F") or (arm in ("D", "R", "T") and rule) or (arm == "A" and old)
        before, after = (
            ("67108864", "167772160" if ram_window else "134217728")
            if kind == "memory"
            else ("100", "150")
        )
        if ram_window:
            check_recovery(r, changed, before, after)
        if (
            r["gate"] is not rule
            or r["legacy"] is not old
            or r["applied"] is not changed
            or r["setting"] != (after if changed else before)
            or r["prior"] != before
            or r["restored"] != before
        ):
            raise ValueError("decision, setting or rollback discrepancy")


def check_recovery(row, changed, prior, leased):
    for field in ("decision_ms", "end_ms"):
        nonnegative(row[field], field)
    if row["end_ms"] - row["decision_ms"] < 4400:
        raise ValueError("short burst")
    duration = row["lease_ms"]
    if changed:
        nonnegative(duration, "lease")
        if row["arm"] == "F":
            nonnegative(row["revoke_to_restore_ms"], "lag")
            if not 0 <= row["revoke_to_restore_ms"] <= duration < 2000:
                raise ValueError("late loaded rollback")
        elif (
            not 5800 <= duration < 7000 or duration < row["end_ms"] - row["decision_ms"]
        ):
            raise ValueError("lease failed to cover burst or expire")
    elif duration is not None:
        raise ValueError("unrequested lease")
    expected = leased if changed and row["arm"] in ("D", "R", "T") else prior
    if row["end_setting"] != expected:
        raise ValueError("wrong value at burst end")


RESERVATION = "AIOS_PEER_RESERVE isolated=1 nohz_full=1"


def parse(
    text, *, reclaim=False, ram_window=False, peer_lane=False, reserve_peer=False, deadlines=False, tail=False, direct_peer=False, split_checks=False, startup=False, tiled=False, paced=False
):
    text = re.sub(r"\x1b(?:\[[0-9;]*m|\(B)", "", text)
    if text.count("AIOS_RECLAIM_CHECK") != int(reclaim):
        raise ValueError("unexpected memory qualification mode")
    if text.count("AIOS_RAM_WINDOW") != int(ram_window) or (ram_window and not reclaim):
        raise ValueError("unexpected window mode")
    if text.count("AIOS_PEER_LANE") != int(peer_lane) or (peer_lane and not ram_window):
        raise ValueError("unexpected peer mode")
    if peer_lane and not text.index("AIOS_RECLAIM_CHECK") < text.index(
        "AIOS_PEER_LANE"
    ) < text.index("AIOS_RAM_WINDOW"):
        raise ValueError("misordered peer marker")
    if text.count("AIOS_PEER_RESERVE") != int(reserve_peer) or (
        reserve_peer and not peer_lane
    ):
        raise ValueError("mixed reservation settings")
    if reserve_peer and (
        RESERVATION not in text.splitlines()
        or not text.index("AIOS_PEER_LANE")
        < text.index(RESERVATION)
        < text.index("AIOS_RAM_WINDOW")
    ):
        raise ValueError("unverified scheduling domain or tick enrollment")
    if text.count("AIOS_DEADLINE_BURST") != int(deadlines) or (
        deadlines and (
            not reserve_peer
            or not text.index(RESERVATION)
            < text.index("AIOS_DEADLINE_BURST")
            < text.index("AIOS_RAM_WINDOW")
        )
    ):
        raise ValueError("unexpected deadline mode")
    if text.count("AIOS_TAIL_CHECK") != int(tail) or (
        tail and (
            not deadlines
            or not text.index("AIOS_DEADLINE_BURST")
            < text.index("AIOS_TAIL_CHECK")
            < text.index("AIOS_RAM_WINDOW")
        )
    ):
        raise ValueError("unexpected tail profile")
    if text.count("AIOS_DIRECT_PEER") != int(direct_peer) or (
        direct_peer and (
            not tail
            or not text.index("AIOS_TAIL_CHECK")
            < text.index("AIOS_DIRECT_PEER")
            < text.index("AIOS_RAM_WINDOW")
        )
    ):
        raise ValueError("unexpected direct peer mode")
    if text.count("AIOS_SPLIT_CHECKS") != int(split_checks) or (
        split_checks and (
            not direct_peer
            or not text.index("AIOS_DIRECT_PEER")
            < text.index("AIOS_SPLIT_CHECKS")
            < text.index("AIOS_RAM_WINDOW")
        )
    ):
        raise ValueError("unexpected split profile")
    if text.count("AIOS_STARTUP_CHECK") != int(startup) or (
        startup and (
            not split_checks or not text.index("AIOS_SPLIT_CHECKS")
            < text.index("AIOS_STARTUP_CHECK") < text.index("AIOS_RAM_WINDOW")
        )
    ):
        raise ValueError("unexpected startup profile")
    if text.count("AIOS_TILED_CHECK") != int(tiled) or (
        tiled and (
            not startup or not text.index("AIOS_STARTUP_CHECK")
            < text.index("AIOS_TILED_CHECK") < text.index("AIOS_RAM_WINDOW")
        )
    ):
        raise ValueError("unexpected half-MiB profile")
    markers = re.findall(r"^AIOS_PACED ([BRT])\r?$", text, re.MULTILINE)
    if (text.count("AIOS_PACED") != int(paced) or len(markers) != int(paced)
            or paced and (not tiled or not text.index("AIOS_TILED_CHECK")
                          < text.index("AIOS_PACED") < text.index("AIOS_RAM_WINDOW"))):
        raise ValueError("unexpected paced profile")
    controls = extract(text)
    labels = (
        "AIOS_LAB_BEGIN",
        "AIOS_CONTROL_PASS",
        "AIOS_MATCHED ",
        "AIOS_MATCH_PASS",
        "AIOS_LAB_PASS",
    )
    if any(text.count(t) != 1 for t in labels) or sorted(
        labels, key=text.index
    ) != list(labels):
        raise ValueError("missing or out-of-order evidence")
    revised = "AIOS_SUITE closeout-v3" in text.splitlines()
    latest = revised or "AIOS_SUITE closeout-v2" in text.splitlines()
    current = latest or "AIOS_SUITE closeout-v1" in text.splitlines()
    if text.count("AIOS_SUITE") != int(current):
        raise ValueError("invalid suite marker")
    if current and not (
        text.index("AIOS_LAB_BEGIN") < text.index("AIOS_SUITE") < text.index("AIOS_CONTROL_PASS")
    ):
        raise ValueError("unexpected suite placement")
    rust_counts = ("17" if revised else "15" if latest else "14") if current else ("[89]" if ram_window else "7")
    python_count = ("56" if latest else "55") if current else ("41" if paced else "31")
    rust_success = re.search(
        rf"^test result: ok\. ({rust_counts}) passed; 0 failed", text, re.MULTILINE
    ) if ram_window or current else "7 passed; 0 failed" in text
    if (
        "Traceback (most recent" in text
        or len(re.findall(r"^OK\s*$", text, re.MULTILINE)) != 1
        or len(re.findall(r"^Ran \d+ tests in ", text, re.MULTILINE)) != 1
        or not rust_success
        or not re.search(rf"Ran {python_count} tests in [0-9.]+s", text)
        or text.count("AIOS_MATCH ") != matrix_size(reclaim, ram_window, deadlines)
    ):
        raise ValueError("incomplete guest tests")
    if reclaim and not text.index("AIOS_MATCHED ") < text.index(
        "AIOS_RECLAIM_CHECK"
    ) < text.index("AIOS_MATCH "):
        raise ValueError("misplaced mode marker")
    if ram_window and not text.index("AIOS_RECLAIM_CHECK") < text.index(
        "AIOS_RAM_WINDOW"
    ) < text.index("AIOS_MATCH "):
        raise ValueError("misplaced window marker")
    if ram_window and (
        text.count("AIOS_RESULT ") != 6
        or any(c["observed_ms"] >= 2000 for c in controls if c["fault"])
    ):
        raise ValueError("unqualified watchdog evidence")
    if (
        ram_window
        and len(
            re.findall(rf"^test result: ok\. {rust_counts} passed; 0 failed", text, re.MULTILINE)
        )
        != 1
    ):
        raise ValueError("missing actuator test verdict")
    if ram_window and (
        (
            "tests::refuse_live_or_ambiguous_socket_and_allow_clean_restart ... ok"
            in text
        )
        != (rust_success.group(1) in ("9", "14", "15", "17"))
    ):
        raise ValueError("restart test and suite version disagree")
    if deadlines and rust_success.group(1) not in ("9", "14", "15", "17"):
        raise ValueError("expected restart coverage")
    seed = int(text.split("AIOS_MATCHED ")[1].splitlines()[0])
    trial_text = text.split("AIOS_MATCHED ")[1].split("AIOS_MATCH_PASS")[0]
    trials = [
        json.loads(row) for row in re.findall(r"AIOS_MATCH (\{[^\r\n]+\})", trial_text)
    ]
    if ram_window and any(
        not 1800 <= c["observed_ms"] < 2500 for c in controls if not c["fault"]
    ):
        raise ValueError("default lease outside lab band")
    validate(
        seed, trials, reclaim=reclaim, ram_window=ram_window,
        peer_lane=peer_lane, deadlines=deadlines, tail=tail, direct_peer=direct_peer, split_checks=split_checks, startup=startup, tiled=tiled, paced=paced,
    )
    if paced and trials[0]["arm"] != markers[0]:
        raise ValueError("wrong opening arm")
    record = dict(seed=seed, controls=controls, trials=trials)
    if reserve_peer:
        record["reservation"] = RESERVATION
    return record


def score(records):
    if type(records) is not list or any(
        type(b) is not dict or set(b) != {"seed", "controls", "trials"} for b in records
    ):
        raise ValueError("invalid experiment envelope")
    if len(records) != 3 or len({b["seed"] for b in records}) != 3:
        raise ValueError("three distinct guest orders required")
    for boot in records:
        validate(boot["seed"], boot["trials"])
        if not isinstance(boot["controls"], list):
            raise ValueError("invalid recovery evidence")
        controls = "\n".join(
            "AIOS_RESULT " + json.dumps(r, allow_nan=False) for r in boot["controls"]
        )
        extract(
            'AIOS_LAB_BEGIN\nVERSION_ID="26.10"\n'
            + controls
            + "\nAIOS_CONTROL_PASS\nAIOS_LAB_PASS"
        )
    report = {}
    for kind in RESOURCES:
        arms = {}
        pairs = {}
        counts = {}
        cases = [row for b in records for row in b["trials"] if row["resource"] == kind]
        for arm in ARMS:
            trials = [t for t in cases if t["arm"] == arm]
            work = [t["work"] for t in trials]
            arms[arm] = dict(
                p95_ms=statistics.median(w["p95"] for w in work),
                misses=sum(w["missed"] for w in work),
                allocated=sum(t["applied"] for t in trials),
                service_cpu_ms=statistics.median(t["service_cpu_ms"] for t in trials),
            )
        for arm, ref in ("CB", "DB", "AB", "DC", "DA"):
            values = []
            for boot in records:
                for block in range(1, 4):
                    runs = {
                        r["arm"]: r["work"]
                        for r in boot["trials"]
                        if r["resource"] == kind and r["block"] == block
                    }
                    a, b = runs[arm], runs[ref]
                    values.append(
                        (
                            100 * (a["p95"] / b["p95"] - 1),
                            100 * a["jobs"] / b["jobs"],
                            100 * (a["early_p95"] / b["early_p95"] - 1),
                        )
                    )
            change, peer, early = zip(*values)
            pairs[arm + "-" + ref] = dict(
                change_pct=[round(x, 2) for x in change],
                peer_pct=[round(x, 2) for x in peer],
                early_change_pct=[round(x, 2) for x in early],
                median_change=round(statistics.median(change), 2),
                min_peer=round(min(peer), 2),
                wins=sum(x < 0 for x in change),
                per_boot=[
                    round(statistics.median(change[i : i + 3]), 2) for i in (0, 3, 6)
                ],
                pilot_pass=statistics.median(change) <= -10 and min(peer) >= 80,
            )
        for r in cases:
            if r["arm"] != "B":
                continue
            for mode in ("legacy", "gate", "progress", "pressure"):
                alert = {
                    "legacy": r["legacy"],
                    "gate": r["gate"],
                    "progress": sum(w["active_misses"] for w in r["pre"]) >= 2,
                    "pressure": all(w["psi"] >= 1 for w in r["pre"]),
                }[mode]
                slow = r["work"]["missed"] >= 23
                values = counts.setdefault(mode, dict(tp=0, fp=0, fn=0, tn=0))
                values[("t" if alert == slow else "f") + ("p" if alert else "n")] += 1
        report[kind] = dict(arms=arms, paired=pairs, confusion=counts)
    return report


def reclaim_summary(boot):
    """Report the larger requests separately, using only B to label detection."""
    validate(boot["seed"], boot["trials"], reclaim=True)
    blocks = []
    for i in range(1, 4):
        rows = {r["arm"]: r for r in boot["trials"] if r["block"] == i}
        ref = rows["B"]["work"]
        result = dict(
            block=i,
            slow=ref["missed"] >= 23,
            misses=ref["missed"],
            legacy=rows["B"]["legacy"],
            gate=rows["B"]["gate"],
        )
        for arm in "CD":
            work = rows[arm]["work"]
            result[arm] = dict(
                applied=rows[arm]["applied"],
                change_pct=round(100 * (work["p95"] / ref["p95"] - 1), 2),
                early_change_pct=round(
                    100 * (work["early_p95"] / ref["early_p95"] - 1), 2
                ),
                peer_pct=round(100 * work["jobs"] / ref["jobs"], 2),
            )
        blocks.append(result)
    return blocks


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("files", type=Path, nargs="*")
    cli.add_argument(
        "--reclaim", type=Path, help="one supplemental memory log, evaluated separately"
    )
    args = cli.parse_args()
    if args.reclaim:
        if args.files:
            cli.error("keep qualification separate")
        boot = parse(args.reclaim.read_text(errors="replace"), reclaim=True)
        print(json.dumps(reclaim_summary(boot), indent=2, allow_nan=False))
        raise SystemExit
    if args.files:
        if len(args.files) != 3:
            cli.error("supply all three completed logs in launch order")
        records = [parse(f.read_text(errors="replace")) for f in args.files]
    else:
        records = json.loads((HOME / "results.json").read_text())["boots"]
    print(
        json.dumps(
            dict(boots=records, summary=score(records)), indent=2, allow_nan=False
        )
    )
