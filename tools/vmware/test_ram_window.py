"""Regression checks on genuine Ubuntu window logs, including the failed pilot."""

import copy
import json
import unittest
from pathlib import Path

from .matched import HOME, parse, validate
from .ram_window import evaluate, replay

ROOT = HOME.parent / "ram-window"


class RamWindowEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.boots = [replay(ROOT / f"boot-{i}.txt") for i in range(1, 4)]

    def test_rebuild(self):
        self.assertEqual(
            evaluate(self.boots), json.loads((ROOT / "summary.json").read_text())
        )
        for boot in self.boots:
            self.assertEqual(len(boot["trials"]), 7)
            self.assertTrue(boot["trials"][-1]["applied"])
            self.assertEqual(
                sum(r["work"]["n"] for r in boot["trials"] if r["block"]), 540
            )
            self.assertEqual(len(boot["controls"]), 6)

    def test_incomplete_matrix_or_duplicate_boot(self):
        for records in (self.boots[:2], [self.boots[0]] * 3):
            with self.assertRaises(ValueError):
                evaluate(records)
        with self.assertRaises(ValueError):
            replay(ROOT / "pilot.txt")
        text = (ROOT / "boot-1.txt").read_text()
        for label in (
            "AIOS_RAM_WINDOW",
            "AIOS_RECLAIM_CHECK",
            "AIOS_CONTROL_PASS",
            "AIOS_LAB_PASS",
            "8 passed",
            "Ran 31 tests",
        ):
            with self.subTest(label=label), self.assertRaises(ValueError):
                parse(text.replace(label, ""), reclaim=True, ram_window=True)

    def test_reject_incomplete_lease_and_fault(self):
        for field, bad in (
            ("end_setting", "67108864"),
            ("restored", "167772160"),
            ("lease_ms", 2000),
            ("lease_ms", 9000),
            ("end_ms", 10),
            ("revoke_to_restore_ms", 2500),
            ("revoke_to_restore_ms", None),
            ("oom", 1),
        ):
            boot = copy.deepcopy(self.boots[0])
            row = next(r for r in boot["trials"] if r["arm"] == "D" and r["applied"])
            if field == "revoke_to_restore_ms":
                row = boot["trials"][-1]
            row[field] = bad
            with self.subTest(field=field, bad=bad), self.assertRaises(ValueError):
                validate(boot["seed"], boot["trials"], reclaim=True, ram_window=True)

    def test_guest_cpu_placement(self):
        peer = [
            replay(ROOT / "peer" / f"boot-{i}.txt", peer_lane=True) for i in range(1, 4)
        ]
        self.assertEqual(
            evaluate(peer), json.loads((ROOT / "peer/summary.json").read_text())
        )
        self.assertEqual(len({b["seed"] for b in [*self.boots, *peer]}), 6)
        with self.assertRaises(ValueError):
            evaluate([self.boots[0], *peer[1:]])
        with self.assertRaises(ValueError):
            replay(ROOT / "peer/boot-1.txt")
        peer[0]["trials"][0]["peer_cpu"] = 0
        with self.assertRaises(ValueError):
            validate(
                peer[0]["seed"],
                peer[0]["trials"],
                reclaim=True,
                ram_window=True,
                peer_lane=True,
            )

    def test_abstention_stays_in_denominator(self):
        rows = [r for b in self.boots for r in b["trials"] if r["arm"] == "D"]
        self.assertEqual(len(rows), 9)
        self.assertEqual(sum(t["applied"] for t in rows), 8)
        verdict = evaluate(self.boots)
        self.assertEqual(verdict["wins"], 9)
        self.assertFalse(verdict["passed"])
        self.assertEqual(verdict["peer_passes"], 8)
        self.assertEqual(verdict["boots"][1][0]["b_jobs"], 6804)
        self.assertEqual(verdict["boots"][1][0]["d_jobs"], 4443)

    def test_each_pair_counts_for_the_peer_floor(self):
        boots = copy.deepcopy(self.boots)
        baseline, treatment = (
            next(r for r in boots[0]["trials"] if r["arm"] == a and r["block"] == 1)
            for a in "BD"
        )
        baseline["work"]["jobs"] = 100000
        treatment["work"]["jobs"] = 79999
        report = evaluate(boots)
        self.assertFalse(report["passed"])
        treatment["work"]["jobs"] = 80000
        self.assertTrue(evaluate(boots)["boots"][0][0]["floor"])
