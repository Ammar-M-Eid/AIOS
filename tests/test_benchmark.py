import tempfile
import unittest
from pathlib import Path

from tools.benchmark_detection import fit_threshold, load_rows, metrics


class BenchmarkTests(unittest.TestCase):
    def test_threshold_training_only(self):
        self.assertEqual(fit_threshold([1, 2, 3, 4], [0, 0, 1, 1]), 3)

    def test_metrics(self):
        m = metrics([0, 0, 1, 1], [0, 1, 0, 1], 1)
        self.assertEqual(m["confusion_matrix"], [[1, 1], [1, 1]])
        self.assertEqual(m["macro_f1"], 0.5)

    def test_group_leakage_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "data.csv"
            p.write_text("run_id,host_id,timestamp,split,label,psi_some_pct\n"
                         "r,h,1,train,0,1\nr,h,2,validation,1,2\n")
            with self.assertRaisesRegex(ValueError, "Run crosses"):
                load_rows(p)
