"""Regression tests for three-arm deadline evidence and the per-block peer floor."""

import copy
import json
import unittest

from .deadlines import ROOT, evaluate, read_boot
from .matched import parse
from .ram_window import evaluate as evaluate_pairs


class DeadlineChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.boots = [read_boot(ROOT / f"boot-{i}.txt") for i in range(1, 4)]

    def test_replay(self):
        report = evaluate(self.boots)
        self.assertEqual(report, json.loads((ROOT / "summary.json").read_text()))
        self.assertEqual(report["previous_misses"], 235)
        self.assertEqual(sum(len(b) for b in report["boots"]), 9)
        for boot in self.boots:
            self.assertEqual(len(boot["controls"]), 6)
            self.assertEqual(boot["trials"][-1]["arm"], "F")
            for arm in "BDR":
                self.assertEqual(sum(t["work"]["n"] for t in boot["trials"]
                                     if t["arm"] == arm), 270)

    def test_peer_threshold_is_per_block_and_inclusive(self):
        boots = copy.deepcopy(self.boots)
        for b in boots:
            for t in b["trials"]:
                t["work"]["jobs"] = 800 if t["arm"] == "R" else 1000
        self.assertEqual(evaluate(boots)["peer_passes"], 9)
        # 7999/10000 passes if incorrectly rounded to a whole percentage.
        for t in boots[0]["trials"][:3]:
            t["work"]["jobs"] = 7999 if t["arm"] == "R" else 10000
        score = evaluate(boots)
        self.assertEqual(score["peer_passes"], 8)
        self.assertFalse(score["passed"])

    def test_missing_or_mixed_evidence(self):
        with self.assertRaises(ValueError):
            evaluate_pairs(self.boots)
        with self.assertRaises(ValueError):
            evaluate([self.boots[0]] * 3)
        text = (ROOT / "boot-1.txt").read_text()
        for marker in ("AIOS_DEADLINE_BURST", "AIOS_PEER_RESERVE", "9 passed",
                       "AIOS_MATCH_PASS", "AIOS_LAB_PASS"):
            with self.subTest(marker=marker), self.assertRaises(ValueError):
                parse(text.replace(marker, ""), reclaim=True, ram_window=True,
                      peer_lane=True, reserve_peer=True, deadlines=True)

    def test_work_equivalence_placement_and_rollback(self):
        for key, value in (("checksum", "0" * 64), ("mappings", 270),
                           ("peer_cpu", 0), ("end_setting", "67108864"),
                           ("restored", "167772160"), ("lease_ms", 2000),
                           ("revoke_to_restore_ms", None)):
            boots = copy.deepcopy(self.boots)
            trials = boots[0]["trials"]
            row = next(t for boot in boots for t in boot["trials"]
                       if t["arm"] == "R" and t["applied"])
            if key == "revoke_to_restore_ms":
                row = trials[-1]
            target = row["work"] if key in ("checksum", "mappings") else row
            self.assertIn(key, target)
            self.assertNotEqual(target[key], value)
            target[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                evaluate(boots)

    def test_shared_bad_digest_cannot_validate_itself(self):
        boots = copy.deepcopy(self.boots)
        for boot in boots:
            for t in boot["trials"]:
                t["work"]["checksum"] = "f" * 64
        with self.assertRaisesRegex(ValueError, "workload"):
            evaluate(boots)

    def test_a_declined_lease_keeps_all_misses(self):
        row = next(t for boot in self.boots for t in boot["trials"]
                   if t["arm"] == "R" and not t["applied"])
        self.assertIsNone(row["lease_ms"])
        self.assertEqual(row["work"]["mappings"], 270)
        self.assertEqual(row["setting"], row["prior"])
        score = evaluate(self.boots)
        self.assertEqual(score["missed"]["R"], sum(
            t["work"]["missed"] for b in self.boots for t in b["trials"]
            if t["arm"] == "R"
        ))

    def test_concurrent_comparator_is_required(self):
        boots = copy.deepcopy(self.boots)
        for b in boots:
            for row in b["trials"]:
                if row["arm"] in "RD":
                    row["work"].update(missed=4, active_misses=0, late=0,
                                       p50=10, p95=20)
        score = evaluate(boots)
        self.assertLess(score["missed"]["R"], 235)
        self.assertFalse(score["passed"])
