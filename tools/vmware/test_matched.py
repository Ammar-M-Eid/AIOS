"""Rebuild matched results solely from the redacted, single-boot transcripts."""

import copy
import json
import unittest

from .matched import HOME, parse, score, validate, reclaim_summary


class MatchedEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((HOME / "results.json").read_text(encoding="utf8"))
        cls.boots = cls.data["boots"]

    def test_rebuild(self):
        actual = [parse((HOME / f"boot-{i}.txt").read_text()) for i in range(1, 4)]
        self.assertEqual(self.boots, actual)
        self.assertEqual(score(actual), self.data["summary"])
        self.assertEqual(
            sum(x["work"]["n"] for b in actual for x in b["trials"] if x["block"]), 9720
        )
        self.assertEqual(
            sum(x["arm"] == "F" and x["applied"] for b in actual for x in b["trials"]),
            9,
        )

    def test_boot_integrity(self):
        for boots in [self.boots[:2], self.boots[:1] * 3]:
            with self.assertRaises(ValueError):
                score(boots)
        text = (HOME / "boot-1.txt").read_text()
        for marker in (
            "AIOS_MATCH_PASS",
            "AIOS_LAB_PASS",
            "AIOS_CONTROL_PASS",
            "7 passed",
            "Ran 31 tests",
            "OK",
        ):
            with self.assertRaises(ValueError):
                parse(text.replace(marker, ""))

    def test_no_outcome_leakage(self):
        boot = copy.deepcopy(self.boots[0])
        row = next(
            r for r in boot["trials"] if r["arm"] == "B" and r["resource"] == "memory"
        )
        # Alter only future label evidence. The original gate must still validate.
        row["work"].update(p50=4, p95=5, missed=0, late=0, active_misses=0)
        validate(boot["seed"], boot["trials"])

    def test_reject_bad_feedback_or_controls(self):
        for field in (
            "pre",
            "restored",
            "wrong_rule",
            "count",
            "applied",
            "nonfinite",
            "extra",
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                trial = copy.deepcopy(self.boots[0])
                r = next(
                    t
                    for t in trial["trials"]
                    if t["resource"] == "memory" and t["arm"] == "D"
                )
                if field == "pre":
                    r["pre"][0]["high_delta"] = -1
                elif field == "restored":
                    r["restored"] = str(128 << 20)
                elif field == "wrong_rule":
                    r["gate"] = not r["gate"]
                elif field == "count":
                    r["work"]["n"] = 30
                elif field == "applied":
                    r["applied"] = not r["applied"]
                elif field == "nonfinite":
                    r["work"]["psi"] = float("nan")
                else:
                    r["private"] = 1
                validate(trial["seed"], trial["trials"])

    def test_reclaim_check(self):
        text = (HOME / "reclaim.txt").read_text()
        boot = parse(text, reclaim=True)
        self.assertEqual(boot, json.loads((HOME / "reclaim.json").read_text()))
        self.assertNotIn(boot["seed"], [b["seed"] for b in self.boots])
        blocks = reclaim_summary(boot)
        self.assertEqual([b["misses"] for b in blocks], [85, 61, 24])
        self.assertEqual(sum(b["legacy"] for b in blocks), 1)
        for block in blocks:
            self.assertTrue(block["slow"] and block["gate"] and block["D"]["applied"])
            self.assertLess(block["D"]["early_change_pct"], 0)
            self.assertGreater(block["D"]["change_pct"], 0)
        with self.assertRaises(ValueError):
            parse(text)
        with self.assertRaises(ValueError):
            parse(text.replace("AIOS_RECLAIM_CHECK", ""), reclaim=True)
