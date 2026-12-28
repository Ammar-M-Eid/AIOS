"""Check the original regressions, admission boundaries and fresh guest evidence."""

import copy
import json
import unittest

from gp1_demo.pressure_gate import eligible
from .deadlines import ROOT as PRIOR, read_boot
from .tail import DIRECT, ROOT, boot_blocks, read_tail, study


class HistoryChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        previous = read_boot(PRIOR / "boot-2.txt")
        cls.rows = {r["block"]: r for r in previous["trials"] if r["arm"] == "R"}

    def test_loaded_outlier_already_had_a_lease(self):
        row = self.rows[1]
        self.assertTrue(row["applied"])
        self.assertEqual(row["work"]["missed"], 47)
        self.assertEqual(row["work"]["high_delta"], 0)
        self.assertEqual(row["work"]["psi"], 0)
        self.assertTrue(eligible("memory", row["pre"], near_budget=True))

    def test_one_active_miss_with_independent_pressure(self):
        row = self.rows[3]
        self.assertEqual(row["work"]["missed"], 61)
        self.assertFalse(eligible("memory", row["pre"]))
        self.assertTrue(eligible("memory", row["pre"], near_budget=True))
        for field, bad in [
            ("high_delta", 0), ("high_delta", True), ("psi", 0.099),
            ("p95", 19.999), ("p95", float("nan")), ("p95", None),
            ("active_misses", -1), ("n", 7),
        ]:
            for i in range(2):
                history = copy.deepcopy(row["pre"])
                history[i][field] = bad
                with self.subTest(field=field, i=i):
                    self.assertFalse(eligible("memory", history, near_budget=True))
        inactive = [dict(w, active_misses=0) for w in row["pre"]]
        self.assertFalse(eligible("memory", inactive, near_budget=True))
        for resource in ("io", "cpu"):
            self.assertFalse(eligible(resource, row["pre"], near_budget=True))


class TailChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.boots = [read_tail(ROOT / f"boot-{i}.txt") for i in range(1, 4)]

    def test_summary(self):
        actual = study(self.boots)
        self.assertEqual(actual, json.loads((ROOT / "summary.json").read_text()))
        self.assertEqual(actual["previous_misses"], 120)
        for guest in self.boots:
            self.assertEqual(len(guest["controls"]), 6)
            self.assertEqual(len(guest["trials"]), 10)
        with self.assertRaises(ValueError):
            study([self.boots[0]] * 3)
        with self.assertRaises(ValueError):
            read_tail(PRIOR / "boot-2.txt")

    def test_exact_job_floor_for_each_comparator(self):
        for arm in "BR":
            guest = copy.deepcopy(self.boots[0])
            for r in guest["trials"][:3]:
                r["work"]["jobs"] = 10000 if r["arm"] == arm else 8000
            self.assertTrue(boot_blocks(guest)[0]["floor"][arm])
            target = next(r for r in guest["trials"][:3] if r["arm"] == "T")
            target["work"]["jobs"] = 7999
            result = study([guest, *self.boots[1:]])
            self.assertFalse(result["passed"])
            self.assertFalse(result["boots"][0][0]["floor"][arm])

    def test_reject_corrupt_window(self):
        for key, value in [
            ("thread_ns", [0] * 90), ("timing_ns", [[1, 2, 3]] * 90),
            ("workspace", 99), ("checksum", "f" * 64), ("first_missed", 31),
            ("mappings", True), ("p95", 0), ("queue_ms", -1),
        ]:
            guest = copy.deepcopy(self.boots[0])
            guest["trials"][0]["work"][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                boot_blocks(guest)

    def test_decision_and_recovery_are_replayed(self):
        for key, value in (("lease_ms", 2000), ("revoke_to_restore_ms", -1),
                           ("end_setting", "167772160"), ("restored", "0"),
                           ("oom", 1), ("peer_cpu", 0), ("applied", False)):
            guest = copy.deepcopy(self.boots[0])
            guest["trials"][-1][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                boot_blocks(guest)


class DirectChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guests = [read_tail(DIRECT / f"boot-{i}.txt", direct_peer=True)
                      for i in range(1, 4)]

    def test_second_series(self):
        record = study(self.guests, direct_peer=True)
        self.assertEqual(record, json.loads((DIRECT / "summary.json").read_text()))
        with self.assertRaises(ValueError):
            read_tail(DIRECT / "boot-1.txt")
        with self.assertRaises(ValueError):
            study(self.guests)
        with self.assertRaises(ValueError):
            study([read_tail(ROOT / "boot-1.txt"), *self.guests[1:]], direct_peer=True)

    def test_count_complete_copies_only(self):
        for key, val in (("peer_view", 0), ("copied_bytes", 0), ("jobs", 24),
                         ("verified_bytes", 0), ("peer_view", True)):
            guest = copy.deepcopy(self.guests[0])
            trial = next(r for r in guest["trials"] if r["arm"] == "T")
            trial["work"][key] = val
            with self.subTest(key=key), self.assertRaises(ValueError):
                boot_blocks(guest, direct_peer=True)

class SplitChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from .tail import SPLIT

        cls.path = SPLIT
        cls.guests = [read_tail(SPLIT / f"boot-{i}.txt", direct_peer=True, split_checks=True)
                      for i in (1, 2, 3)]

    def test_split_replay_with_every_fault(self):
        score = study(self.guests, direct_peer=True, split_checks=True)
        self.assertEqual(score, json.loads((self.path / "summary.json").read_text()))
        for guest in self.guests:
            forced = guest["trials"][-1]
            self.assertEqual(len(forced["work"]["sibling_ns"]), 90)
            self.assertEqual(forced["work"]["mappings"], 2)
            for row in guest["trials"]:
                enabled = row["arm"] in ("T", "F") and row["applied"]
                self.assertEqual(len(row["work"]["sibling_ns"]), 90 * enabled)
        with self.assertRaises(ValueError):
            read_tail(self.path / "boot-2.txt", direct_peer=True)
        with self.assertRaises(ValueError):
            study(self.guests, direct_peer=True)
        with self.assertRaises(ValueError):
            study(self.guests, split_checks=True)

    def test_corrupt_threshold_rejects_even_with_favorable_rounding(self):
        guest = copy.deepcopy(self.guests[0])
        for r in guest["trials"][:3]:
            win = r["work"]
            win["jobs"] = 79999 if r["arm"] == "T" else 100000
            win["copied_bytes"] = win["jobs"] * 4 * 2**20
        revised = study([guest, *self.guests[1:]], direct_peer=True, split_checks=True)
        self.assertFalse(revised["passed"])
        self.assertEqual(revised["boots"][0][0]["floor"], {"B": False, "R": False})

    def test_reject_mixed_profiles_and_wrong_digest(self):
        for arm, field, value in [
            ("F", "sibling_ns", [0] * 90), ("F", "sibling_ns", [1] * 89),
            ("F", "mappings", 1), ("B", "sibling_ns", [1] * 90),
            ("F", "workspace", 1), ("F", "checksum", "c" * 64),
            ("T", "peer_view", 0),
        ]:
            guest = copy.deepcopy(self.guests[0])
            row = next(r for r in guest["trials"] if r["arm"] == arm)
            row["work"][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                boot_blocks(guest, direct_peer=True, split_checks=True)
