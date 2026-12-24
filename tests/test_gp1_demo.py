import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from gp1_demo.telemetry import rates, psi, process_stat, memory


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

    def test_invalid_memory_rejected(self):
        with TemporaryDirectory() as d:
            p = Path(d) / "meminfo"
            p.write_text("MemTotal: 10 kB\nMemAvailable: 11 kB\n")
            with self.assertRaises(ValueError):
                memory(p)


if __name__ == "__main__":
    unittest.main()
