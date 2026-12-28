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
