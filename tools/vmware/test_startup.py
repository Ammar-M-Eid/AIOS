"""Check startup timing, middle-slot behavior and useful peer jobs from real guests."""

import copy
import json
import sys
import unittest

from .study import DigestLane
from .tail import SPLIT, STARTUP, TILES, boot_blocks, read_tail, study

OPTIONS = dict(direct_peer=True, split_checks=True, startup=True)


class DigestLaneChecks(unittest.TestCase):
    def test_slots_and_join(self):
        lane = DigestLane(lambda i: (i, i * 2))
        try:
            results = []
            for n in range(90):
                slot = (3 * n + 1) % 24
                lane.begin(slot)
                results.append(lane.finish())
            self.assertEqual(results, [(i, 2 * i) for i in range(1, 24, 3)] * 11
                             + [(1, 2), (4, 8)])
        finally:
            lane.close()
        self.assertFalse(lane.thread.is_alive())

    def test_failed_read_reaches_enrolled_worker(self):
        def short_read(slot):
            raise OSError("short read")

        lane = DigestLane(short_read)
        try:
            lane.begin(1)
            with self.assertRaisesRegex(OSError, "short read"):
                lane.finish()
        finally:
            lane.close()
        self.assertFalse(lane.thread.is_alive())


class StartupChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guests = [read_tail(STARTUP / f"boot-{i}.txt", **OPTIONS) for i in range(1, 4)]

    def test_reconstruct(self):
        score = study(self.guests, **OPTIONS)
        self.assertEqual(score, json.loads((STARTUP / "summary.json").read_text()))
        self.assertEqual(score["previous_split"], {"missed": 25, "first_missed": 22})
        self.assertTrue(all(d > 25 for d in score["previous_first_ms"]))
        for arm in "BRT":
            misses = [p["miss_indices"][arm] for group in score["boots"] for p in group]
            self.assertEqual(sum(map(len, misses)), score["missed"][arm])
            self.assertEqual(sum(i < 30 for burst in misses for i in burst),
                             score["first_missed"][arm])
            self.assertEqual(sum(i >= 30 for burst in misses for i in burst),
                             score["after_30"][arm])
            self.assertEqual(sum(0 in burst for burst in misses), score["first_request_misses"][arm])

    def test_marker_and_guest_integrity(self):
        with self.assertRaises(ValueError):
            read_tail(SPLIT / "boot-1.txt", **OPTIONS)
        with self.assertRaises(ValueError):
            read_tail(STARTUP / "boot-1.txt", direct_peer=True, split_checks=True)
        with self.assertRaises(ValueError):
            study([self.guests[0]] * 3, **OPTIONS)

    def test_cannot_move_setup_or_shutdown_off_clock(self):
        for key, val in (
            ("startup_ns", 0), ("teardown_ns", False), ("startup_ns", 60_000_000_000),
            ("teardown_ns", 60_000_000_000), ("workspace", 4), ("sibling_ns", []),
            ("first_missed", 31), ("missed", 91), ("copied_bytes", 0),
        ):
            guest = copy.deepcopy(self.guests[0])
            trial = guest["trials"][-1]
            trial["work"][key] = val
            with self.subTest(key=key), self.assertRaises(ValueError):
                boot_blocks(guest, **OPTIONS)

    def test_both_integer_floors_even_if_display_would_round_up(self):
        for arm in "BR":
            for jobs, expected in [(79999, False), (80000, True)]:
                guest = copy.deepcopy(self.guests[0])
                for t in guest["trials"][:3]:
                    work = t["work"]
                    work["jobs"] = 100000 if t["arm"] == arm else jobs
                    work["copied_bytes"] = work["jobs"] * 4 * 2**20
                self.assertEqual(boot_blocks(guest, **OPTIONS)[0]["floor"][arm], expected)
                if not expected:
                    self.assertFalse(study([guest, *self.guests[1:]], **OPTIONS)["passed"])


TILE_OPTIONS = {**OPTIONS, "tiled": True}


class TileChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = TILES
        cls.guests = [read_tail(TILES / f"boot-{n}.txt", **TILE_OPTIONS) for n in range(1, 4)]

    def test_confirm_exact_record_and_retained_failed_candidate(self):
        data = study(self.guests, **TILE_OPTIONS)
        self.assertFalse(data["passed"])
        self.assertEqual(data, json.loads((self.folder / "summary.json").read_text()))
        rejected = json.loads((STARTUP / "summary.json").read_text())
        self.assertFalse(rejected["passed"])
        self.assertFalse(set(rejected["seeds"]).intersection(data["seeds"]))
        with self.assertRaises(ValueError):
            read_tail(self.folder / "boot-1.txt", **OPTIONS)
        with self.assertRaises(ValueError):
            read_tail(STARTUP / "boot-1.txt", **TILE_OPTIONS)
        for guest in self.guests:
            for r in guest["trials"]:
                mode = 0 if not r["applied"] else 4 if r["arm"] == "R" else 6
                self.assertEqual(r["work"]["workspace"], mode)
                self.assertEqual(r["work"]["n"], 90)

    def test_diagnostic_clock_boundary_cannot_change_deadlines(self):
        from .matched import check_samples

        trial = next(t for t in self.guests[0]["trials"]
                     if t["block"] == 2 and t["arm"] == "T")
        work = trial["work"]
        index = 12
        issue, _, active = work["timing_ns"][index]
        self.assertGreater(work["thread_ns"][index], active + 1_000_000)
        with self.assertRaises(ValueError):
            check_samples(copy.deepcopy(work), 6)
        successor = work["timing_ns"][index + 1][0]
        for value in (None, False, successor - issue + 1_000_001):
            window = copy.deepcopy(work)
            window["thread_ns"][index] = value
            with self.subTest(cpu=value), self.assertRaises(ValueError):
                check_samples(window, 6, tiled=True)
        window = copy.deepcopy(work)
        window["thread_ns"] = [row[2] + 20_000 for row in window["timing_ns"]]
        with self.assertRaisesRegex(ValueError, "burst service"):
            check_samples(window, 6, tiled=True)
        for key in ("missed", "first_missed"):
            window = copy.deepcopy(work)
            window[key] += 1
            with self.subTest(counter=key), self.assertRaises(ValueError):
                check_samples(window, 6, tiled=True)

    def test_no_swapping_workspace_or_omitting_fault(self):
        for key, val in [("workspace", 5), ("checksum", "f"*64),
                         ("sibling_ns", [1]*89), ("mappings", 270)]:
            guest = copy.deepcopy(self.guests[0])
            guest["trials"][-1]["work"][key] = val
            with self.subTest(key=key), self.assertRaises(ValueError):
                boot_blocks(guest, **TILE_OPTIONS)
        guest = copy.deepcopy(self.guests[0])
        guest["trials"].pop()
        with self.assertRaises(ValueError):
            boot_blocks(guest, **TILE_OPTIONS)


@unittest.skipUnless(sys.platform == "linux", "Linux preadv fixture")
class ForegroundProof(unittest.TestCase):
    def test_nonzero_slot_order_and_no_early_release(self):
        import contextlib
        import hashlib
        import io
        import os
        from pathlib import Path
        import tempfile
        from unittest.mock import patch
        from . import study as worker

        # Tiny distinct contents catch repeated or reordered reads. A periodic
        # blank guest scratch image alone cannot expose a slot permutation.
        unit = 1024
        slots = [b"".join(bytes([i * 8 + j]) * (unit // 2) for j in range(8))
                 for i in range(24)]
        proof = hashlib.sha256()
        for i in range(270):
            proof.update(hashlib.sha256(slots[i % 24]).digest())

        with tempfile.TemporaryDirectory() as tmp, contextlib.ExitStack() as ctx:
            folder = Path(tmp)
            (folder / "cgroup.procs").write_text(str(os.getpid()))
            disk = folder / "fixture"
            disk.write_bytes(b"".join(slots))
            f = ctx.enter_context(disk.open("rb"))
            for prop in ("PEER_LANE", "TAIL", "DIRECT_PEER", "SPLIT_CHECKS", "STARTUP",
                         "DEADLINE_STUDY", "TILED"):
                ctx.enter_context(patch.object(worker, prop, True))
            ctx.enter_context(patch.object(worker, "MIB", unit))
            ctx.enter_context(patch.object(worker, "STEP", 1))
            ctx.enter_context(patch.object(worker.signal, "alarm"))
            ctx.enter_context(patch.object(worker.os, "getgroups", return_value=[]))
            ctx.enter_context(patch.object(worker.os, "sched_setaffinity"))
            ctx.enter_context(patch.object(worker.os, "sched_getaffinity", return_value={1}))
            real_text = Path.read_text

            def guest_flag(file, *args, **kwargs):
                if file == Path("/proc/cmdline"):
                    return "aios.reclaim"
                return real_text(file, *args, **kwargs)

            # Delegate only the command-line flag. Read the fixture identity normally.
            ctx.enter_context(patch.object(Path, "read_text", guest_flag))
            real_read = os.preadv
            offsets = []

            def save_read(fd, bufs, offset):
                offsets.append((offset, len(bufs[0])))
                return real_read(fd, bufs, offset)

            ctx.enter_context(patch.object(worker.os, "preadv", side_effect=save_read))
            for mode, parts in ((4, 1), (5, 1), (6, 8)):
                offsets.clear()
                pipe = io.StringIO()
                worker.worker(folder, "front", "memory", pipe, io.StringIO(
                    f"begin\n0 90 0 {mode}\n"), f.fileno(), os.getuid(), os.getgid())
                output = pipe.getvalue().splitlines()
                self.assertEqual(output[1], proof.hexdigest() + " 2")
                self.assertEqual(len(offsets), 270 * parts)
                expected = [(j * 4 * unit + p * 4 * unit // parts, 4 * unit // parts)
                            for j in range(24) for p in range(parts)]
                self.assertCountEqual(offsets, [expected[i % len(expected)] for i in range(270 * parts)])
                self.assertEqual(len(json.loads(output[-1])), 90)


class PacedStartupChecks(unittest.TestCase):
    def test_pause_budget(self):
        from unittest.mock import patch
        from . import study as worker
        with patch.object(worker, "clock", side_effect=[0, 499_999_999, 500_000_000]), patch.object(
            worker.time, "sleep"
        ) as sleep:
            self.assertEqual([worker.pace_peer(0, n) for n in (1, 4, 8, 12)], [0, 1, 1, 0])
            self.assertEqual([c.args[0] for c in sleep.call_args_list], [0.00025, 1e-9])

    def test_worker_copies_and_reports_actual_pauses(self):
        import io
        import os
        import tempfile
        from contextlib import ExitStack
        from pathlib import Path
        from unittest.mock import patch
        from . import study as worker
        with ExitStack() as ctx:
            folder = Path(ctx.enter_context(tempfile.TemporaryDirectory()))
            (folder / "cgroup.procs").write_text(str(os.getpid()))
            for name, value in dict(getgroups=[], getuid=10, getgid=10).items():
                ctx.enter_context(patch.object(os, name, return_value=value, create=True))
            ctx.enter_context(patch.object(worker.signal, "alarm", create=True))
            ctx.enter_context(patch.object(worker.os, "sched_setaffinity", create=True))
            ctx.enter_context(patch.object(worker.time, "sleep"))
            ctx.enter_context(patch.object(Path, "read_text", return_value=str(os.getpid())))
            for key in ("TILED", "TAIL", "DIRECT_PEER", "STARTUP", "SPLIT_CHECKS",
                        "PEER_LANE", "DEADLINE_STUDY"):
                ctx.enter_context(patch.object(worker, key, True))
            ctx.enter_context(patch.object(worker, "MIB", 128))
            ctx.enter_context(patch.object(worker, "PACED", "T"))
            for mode, pauses in ((7, 6), (3, 0)):
                pipe = io.StringIO()
                ticks = [0] * (25 + pauses) + [90 * worker.STEP]
                with patch.object(worker, "clock", side_effect=ticks):
                    worker.worker(folder, "back", "memory", pipe, io.StringIO(
                        f"begin\n0 {90 * worker.STEP} 0 {mode}\n"), -1, 10, 10)
                self.assertEqual(pipe.getvalue().splitlines()[-2:],
                                 [str(pauses), "24 1 12288 12288"])

    def test_paced_replay_and_order(self):
        from .matched import order
        from .ram_window import replay
        for opening in "BRT":
            plan = list(order(42, ram_window=True, deadlines=True, tail=True, opening=opening))
            self.assertEqual(plan[0][2], opening)
            self.assertEqual(set(x[2] for x in plan[:9:3]), set("BRT"))
        with self.assertRaises(ValueError):
            replay(TILES / "boot-1.txt", peer_lane=True, reserve_peer=True,
                   deadlines=True, tail=True, paced=True, **TILE_OPTIONS)
        # In-memory schema fixture only. Never write synthetic rows to the archive.
        guest = read_tail(TILES / "boot-1.txt", **TILE_OPTIONS)
        rows = {(t["block"], t["arm"]): t for t in guest["trials"]}
        guest["trials"] = [rows[b, arm] for _, b, arm in plan]
        for t in guest["trials"]:
            t["work"]["front_wait_ns"] = None
            t["work"]["peer_pauses"] = int(t["arm"] in "TF" and t["applied"])
        blocks = boot_blocks(guest, paced=True, **TILE_OPTIONS)
        self.assertEqual(len(blocks), 3)
        for bad in (0, -1, True, 10**9):
            guest["trials"][0]["work"]["peer_pauses"] = bad
            with self.assertRaisesRegex(ValueError, "pacing"):
                boot_blocks(guest, paced=True, **TILE_OPTIONS)

    def test_three_balanced_synthetic_transcripts(self):
        import re
        from .matched import order, parse
        options = dict(**TILE_OPTIONS, paced=True)
        guests = []
        for n, opening in enumerate("BRT", 1):
            raw = (TILES / f"boot-{n}.txt").read_text(encoding="utf8", errors="replace")
            rows = [json.loads(line) for line in re.findall(r"AIOS_MATCH (\{[^\n]+\})", raw)]
            indexed = {(t["block"], t["arm"]): t for t in rows}
            for t in rows:
                t["work"]["front_wait_ns"] = None
                t["work"]["peer_pauses"] = int(t["arm"] in "TF" and t["applied"])
            plan = order(n, ram_window=True, deadlines=True, tail=True, opening=opening)
            stream = iter(indexed[b, k] for _, b, k in plan)
            raw = re.sub(r"AIOS_MATCH \{[^\n]+\}", lambda _: "AIOS_MATCH " + json.dumps(next(stream)), raw)
            raw = re.sub(r"AIOS_MATCHED [0-9]+", f"AIOS_MATCHED {n}", raw)
            raw = raw.replace("Ran 31 tests", "Ran 41 tests").replace(
                "AIOS_TILED_CHECK", "AIOS_TILED_CHECK\nAIOS_PACED " + opening)
            guests.append(parse(raw, reclaim=True, ram_window=True, peer_lane=True,
                                reserve_peer=True, deadlines=True, tail=True, **options))
        result = study(guests, **options)
        self.assertEqual(result["missed"]["T"], 26)
        self.assertFalse(result["passed"])
        with self.assertRaisesRegex(ValueError, "opening arms"):
            study(guests[::-1], **options)


class PacedEvidence(unittest.TestCase):
    def test_all_three_boots_and_every_background_floor(self):
        import json

        folder = TILES.parent / "paced"
        options = dict(**TILE_OPTIONS, paced=True)
        boots = [read_tail(folder / f"boot-{i}.txt", **options) for i in range(1, 4)]
        result = study(boots, **options)
        self.assertEqual(result, json.loads((folder / "summary.json").read_text()))
        self.assertTrue(result["passed"])
        self.assertEqual(result["missed"]["T"], 12)
        self.assertEqual(result["first_missed"]["T"], 12)
        self.assertEqual(result["after_30"]["T"], 0)
        self.assertEqual(result["peer_passes"], {"B": 9, "R": 9})
        for group in result["boots"]:
            for block in group:
                for arm in "BR":
                    self.assertGreaterEqual(5 * block["jobs"]["T"], 4 * block["jobs"][arm])

    def test_wait_cannot_exceed_actual_sample_span(self):
        guest = read_tail(TILES.parent / "paced/boot-1.txt", paced=True, **TILE_OPTIONS)
        win = guest["trials"][0]["work"]
        win["front_wait_ns"] = win["timing_ns"][9][1] - win["timing_ns"][0][0] + 1
        with self.assertRaisesRegex(ValueError, "wait exceeds"):
            boot_blocks(guest, paced=True, **TILE_OPTIONS)

    def test_current_guest_suite_marker_is_bound_to_both_binaries(self):
        from .matched import parse

        original = (TILES.parent / "paced/boot-2.txt").read_text()
        current = original.replace("AIOS_LAB_BEGIN", "AIOS_LAB_BEGIN\nAIOS_SUITE closeout-v1")
        current = current.replace("Ran 41 tests", "Ran 55 tests").replace("ok. 9 passed", "ok. 14 passed")
        flags = dict(reclaim=True, ram_window=True, peer_lane=True, reserve_peer=True,
                     deadlines=True, tail=True, paced=True, **TILE_OPTIONS)
        self.assertEqual(parse(original, **flags), parse(current, **flags))
        latest = current.replace("closeout-v1", "closeout-v2")
        fixed = latest.replace("55 tests", "56 tests").replace("14 passed", "15 passed")
        self.assertEqual(parse(original, **flags), parse(fixed, **flags))
        removed = "\n".join(line for line in fixed.splitlines() if "allow_clean_restart" not in line)
        renamed = fixed.replace("closeout-v2", "closeout-v3")
        self.assertEqual(parse(renamed.replace("15 passed", "17 passed"), **flags), parse(original, **flags))
        for bad in (renamed, latest, removed, fixed.replace("15 passed", "14 passed"),
                    fixed.replace("56 tests", "55 tests"),
                    current.replace("14 passed", "9 passed"), current.replace("55 tests", "41 tests"),
                    current.replace("AIOS_SUITE closeout-v1", "AIOS_SUITE other")):
            with self.assertRaises(ValueError):
                parse(bad, **flags)
