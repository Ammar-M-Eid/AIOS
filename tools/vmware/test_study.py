"""Offline checks of published guest aggregates. No VM or cgroup required."""

import copy
import json
import unittest
from pathlib import Path

from .check_gate import compare
from .study_results import parse, validate, summarize


class StudyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = (
            Path(__file__)
            .resolve()
            .parents[2]
            .joinpath("research/workload/results.json")
        )
        cls.record = json.loads(path.read_text(encoding="utf-8"))
        cls.rows = cls.record["trials"]

    def test_rebuild_from_public_evidence(self):
        excerpt = (
            Path(__file__)
            .resolve()
            .parents[2]
            .joinpath("research/workload/guest.txt")
            .read_text()
        )
        published = parse(excerpt)
        self.assertEqual(published["trials"], self.rows)
        self.assertEqual(published["controls"], self.record["controls"])
        for token in (
            "AIOS_LAB_PASS",
            "AIOS_STUDY_PASS",
            "AIOS_CONTROL_PASS",
            "7 passed",
            "Ran 29 tests",
        ):
            with self.assertRaises(ValueError):
                parse(excerpt.replace(token, ""))

    def test_incomplete_pilot_is_excluded(self):
        pilot = json.loads(
            Path(__file__)
            .resolve()
            .parents[2]
            .joinpath("research/workload/incomplete.json")
            .read_text()
        )
        validate(pilot, incomplete_pilot=True)
        with self.assertRaises(ValueError):
            summarize(pilot)

    def test_controls_and_armed_rollback(self):
        controls = self.record["controls"]
        self.assertEqual(len(controls), 6)
        self.assertEqual(
            {(x["resource"], x["fault"]) for x in controls},
            {(k, fault) for k in ("cpu", "memory", "io") for fault in (True, False)},
        )
        for item in controls:
            self.assertEqual(item["initial"], item["restored"])
            self.assertTrue(item["journal_clear"])
            if item["fault"]:
                self.assertLess(item["observed_ms"], 2000)
            else:
                self.assertGreater(item["observed_ms"], 1700)
        self.assertEqual(
            sum(case["arm"] == "F" and case["applied"] for case in self.rows), 3
        )

    def test_diagnostic_record(self):
        previous = json.loads(
            Path(__file__)
            .resolve()
            .parents[2]
            .joinpath("research/workload/packaging-failure.json")
            .read_text()
        )
        validate(previous)
        self.assertEqual(len(previous), 45)

    def test_interleaved_pairs(self):
        self.assertEqual(summarize(self.rows), self.record["summary"])
        for name in ("cpu", "memory", "io"):
            self.assertEqual(
                sum(
                    x["work"]["n"]
                    for x in self.rows
                    if x["resource"] == name and x["block"]
                ),
                360,
            )

    def test_record_corruption(self):
        for key, value in [
            ("restored", "0"),
            ("oom", 1),
            ("gate", None),
            ("service_cpu_ms", float("nan")),
            ("arm", "other"),
            ("run_id", "private"),
        ]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate([dict(self.rows[0], **{key: value}), *self.rows[1:]])
        for rows in (self.rows[:-1], self.rows[::-1], self.rows + self.rows[:1]):
            with self.assertRaises(ValueError):
                validate(rows)

    def test_policy_and_percentiles(self):
        for changed in ("gate", "applied", "percentile", "samples"):
            rows = copy.deepcopy(self.rows)
            row = next(x for x in rows if x["arm"] == "D")
            if changed in ("gate", "applied"):
                row[changed] = not row[changed]
            elif changed == "percentile":
                row["work"]["p50"] = row["work"]["p95"] + 1
            else:
                row["pre"][0]["n"] -= 1
            with self.assertRaises(ValueError):
                validate(rows)

    def test_gate_and_service_limits(self):
        for entry in self.rows:
            if entry["arm"] == "F":
                self.assertTrue(entry["applied"])
                self.assertEqual(entry["prior"], entry["restored"])
            if entry["arm"] == "D":
                self.assertEqual(entry["gate"], entry["applied"])
            if entry["arm"] in ("A", "C", "solo", "delay"):
                self.assertEqual(0, entry["service_cpu_ms"])

    def test_negative_control_corruption(self):
        for field, value in [
            ("jobs", 1),
            ("n", 29),
            ("late", 31),
            ("cpu", float("inf")),
        ]:
            candidate = copy.deepcopy(self.rows)
            candidate[0]["work"][field] = value
            with self.assertRaises(ValueError):
                validate(candidate)

    def test_minimum_peer_budget(self):
        rows = copy.deepcopy(self.rows)
        for row in rows:
            if row["resource"] == "cpu" and row["arm"] in ["B", "C"]:
                row["work"].update(
                    p50=1,
                    p95=10 if row["arm"] == "B" else 9,
                    jobs=100 if row["arm"] == "B" else 80,
                )
        self.assertTrue(summarize(rows)["cpu"]["paired"]["C-B"]["meets_budget"])
        row = next(r for r in rows if r["resource"] == "cpu" and r["arm"] == "C")
        row["work"]["jobs"] = 79
        self.assertFalse(summarize(rows)["cpu"]["paired"]["C-B"]["meets_budget"])

    def test_untreated_gate_counts(self):
        counts = compare(self.rows)
        evidence = (
            Path(__file__).resolve().parents[2] / "research/workload/signals.json"
        )
        self.assertEqual(counts, json.loads(evidence.read_text()))
        for name, scores in counts.items():
            for table in scores.values():
                self.assertEqual(sum(table.values()), 6)
            self.assertLessEqual(scores["combined"]["fp"], scores["pressure"]["fp"])
            self.assertLessEqual(scores["combined"]["tp"], scores["progress"]["tp"])

    def test_full_suite_completion_required(self):
        with self.assertRaises(ValueError):
            parse("AIOS_STUDY_PASS")
