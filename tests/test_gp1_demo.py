import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from gp1_demo.telemetry import Collector, rates, psi, process_stat, memory


class TelemetryTests(unittest.TestCase):
    def test_rates_warmup_reset_and_valid(self):
        quality = {}
        self.assertIsNone(rates({"x": 5}, None, 1, quality, "x"))
        self.assertEqual(quality["x"], "warmup")
        self.assertIsNone(rates({"x": 4}, {"x": 5}, 1, quality, "x"))
        self.assertEqual(quality["x"], "reset")
        self.assertEqual(rates({"x": 9}, {"x": 5}, 2, quality, "x"), {"x_s": 2})

    def test_cpu_full_is_undefined(self):
        with TemporaryDirectory() as d:
            p = Path(d) / "cpu"
            p.write_text("some avg10=1.00 avg60=2.00 avg300=3.00 total=4\n")
            result = psi(p)
            self.assertIsNone(result["full"])
            self.assertEqual(result["some"]["total_us"], 4)

    def test_process_name_with_parentheses(self):
        with TemporaryDirectory() as d:
            p = Path(d) / "stat"
            fields = ["S"] + ["0"] * 21
            fields[11], fields[12], fields[19], fields[21] = "3", "4", "9", "2"
            p.write_bytes(b"42 (a ) name) " + " ".join(fields).encode())
            self.assertEqual(process_stat(p), (9, "S", 7, 2))

    def test_hidden_iowait_regression_and_recovery(self):
        with TemporaryDirectory() as d:
            proc = Path(d)
            collector = Collector.__new__(Collector)
            collector.cpu, collector.last, collector.proc = {}, None, proc
            def sample(user, idle, wait):
                (proc / "stat").write_text(f"cpu {user} 0 0 {idle} {wait} 0 0 0\n")
                quality = {}
                host = collector.host(1, quality)
                self.assertIsNone(host["psi"]["cpu"])
                self.assertEqual(quality["psi.cpu"], "unavailable")
                return host["cpu_pct"]["cpu"], quality.get("cpu")
            self.assertEqual(sample(1, 2, 5), (None, "warmup"))
            self.assertEqual(sample(2, 8, 4), (None, "reset_or_no_ticks"))
            self.assertEqual(sample(4, 10, 4), (50, None))

    def test_invalid_memory_rejected(self):
        with TemporaryDirectory() as d:
            p = Path(d) / "meminfo"
            p.write_text("MemTotal: 10 kB\nMemAvailable: 11 kB\n")
            with self.assertRaises(ValueError):
                memory(p)


if __name__ == "__main__":
    unittest.main()
