"""Regression checks for pilot signal comparisons. No private telemetry required."""
import unittest

from research.pressure import phase, rank_auc


class PressureTests(unittest.TestCase):
    def test_windows_and_units(self):
        rows = [dict(monotonic_timestamp_ns=i * 1_000_000_000,
                     cpu_psi_some_total_us=i * 250_000, cpu_busy_pct=99,
                     cpu_psi_some_avg10=12) for i in range(4)]
        self.assertEqual(phase(rows, "cpu", 1_000_000_000, 2_000_000_000),
                         [(99, 12, 25)])
        rows[-1]["cpu_psi_some_total_us"] = 0
        with self.assertRaises(ValueError):
            phase(rows, "cpu", 0, 3_000_000_000)

    def test_ranking_direction_and_ties(self):
        self.assertEqual(rank_auc([100], [100]), .5)
        self.assertEqual(rank_auc([2, 3], [1]), 0)
        self.assertEqual(rank_auc([0, 1], [1, 2]), .875)
