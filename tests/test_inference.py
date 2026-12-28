"""Portable synthetic procfs and model-provider fixtures."""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from gp1_demo import inference, runtime, telemetry

SECOND = 10**9


class Interface(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.proc = Path(folder.name)
        for subdir in ("sys/kernel/random", "pressure", "12"):
            (self.proc / subdir).mkdir(parents=True)
        (self.proc / "sys/kernel/random/boot_id").write_text("example")
        (self.proc / "meminfo").write_text("MemTotal: 90 kB\nMemAvailable: 55 kB\n")
        (self.proc / "vmstat").write_text("pgfault 5\n")
        for resource in inference.RESOURCES:
            (self.proc / "pressure" / resource).write_text(
                "some avg10=0 avg60=0 avg300=0 total=0\n"
                "full avg10=0 avg60=0 avg300=0 total=0\n"
            )
        def sysconf(key):
            return {"SC_CLK_TCK": 100, "SC_PAGE_SIZE": 4096}[key]
        with patch.object(os, "sysconf", sysconf, create=True):
            self.collector = telemetry.Collector([12], proc=self.proc)
        self.reply = self.proc / "reply"
        self.first = self.capture(1, 100)
        self.frame = self.capture(3, 150)

    def capture(self, second, count, start=7):
        (self.proc / "stat").write_text(
            f"cpu {count} 0 0 {count} 0 0 0 0\ncpu0 {count} 0 0 0 0 0 0 0\n"
        )
        (self.proc / "diskstats").write_text(f"8 0 sda 1 0 {count} 0 1 0 0 0\n")
        fields = ["S"] + ["0"] * 21
        fields[19], fields[11], fields[21] = str(start), str(count), "2"
        (self.proc / "12/stat").write_text("12 (a)b) " + " ".join(fields))
        (self.proc / "12/io").write_text(f"read_bytes: {count}\nwrite_bytes: 1\n")
        with patch.object(telemetry.time, "monotonic_ns", return_value=second * SECOND):
            return self.collector.sample()

    def make(self, resource="cpu"):
        exported = json.loads(json.dumps(runtime.features(self.frame)))
        return inference.request(exported, resource, 12, 7, "example", 3 * SECOND)

    def mock_provider(self, resource="cpu", **changes):
        reply = self.make(resource)
        reply.pop("features")
        reply.update(prediction_ns=3 * SECOND, model_version="fixture-1",
                     label="pressure", confidence=0.5)
        reply.update(changes)
        self.reply.write_text(json.dumps(reply))

    def observe(self, resource="cpu", now=3 * SECOND):
        with patch.object(inference.time, "monotonic_ns", return_value=now):
            if os.name == "nt":
                # The production O_NOFOLLOW transport requires Linux.
                with patch.object(inference, "load_json", side_effect=self.fixture_read):
                    return self.read_reply(resource)
            return self.read_reply(resource)

    def fixture_read(self, path, limit):
        return json.loads(path.read_bytes()[:limit])

    def read_reply(self, resource):
        return inference.observe(self.frame, resource, 12, 7, "example", self.reply, "fixture-1")

    def test_measured_interval_features_and_export_roundtrip(self):
        self.assertIsNone(self.first["host"]["interval_ns"])
        host = self.frame["host"]
        self.assertEqual(host["interval_ns"], 2 * SECOND)
        self.assertEqual(host["cpu_pct"], {"cpu": 50, "cpu0": 100})
        self.assertEqual(host["disk_rates"]["8:0"]["read_bytes_s"], 25 * 512)
        self.assertEqual(self.frame["quality"]["memory.SwapFree"], "unavailable")
        self.assertEqual(self.make()["features"]["process_cpu_pct"], 25)
        self.assertEqual(self.make("memory")["features"]["available_bytes"], 55 * 1024)
        self.assertEqual(self.make("io")["features"]["read_bytes_s"], 25)
        self.assertIsNone(host["psi"]["cpu"]["full"])
        self.assertEqual(host["psi"]["cpu"]["full_status"], "undefined_scope")

    def test_clock_jump_missing_source_and_reused_pid(self):
        for second in (3, 2, 8):
            frame = self.capture(second, 160 + second)
            self.assertIsNone(frame["host"]["cpu_pct"]["cpu"])
            self.assertIsNone(frame["host"]["disk_rates"]["8:0"])
            self.assertIsNone(frame["processes"][0]["cpu_pct"])
            self.assertIsNone(frame["processes"][0]["io_rates"])
        (self.proc / "12/stat").unlink()
        gone = self.collector.sample()
        self.assertEqual(gone["processes"], [])
        self.assertEqual(gone["quality"]["12"], "unavailable")
        self.assertIsNone(self.capture(9, 190, 11)["processes"][0]["cpu_pct"])
        self.assertIsNone(self.capture(10, 200, 12)["processes"][0]["io_rates"])
        (self.proc / "stat").unlink()
        (self.proc / "diskstats").write_text("8 0 sda 0")
        (self.proc / "meminfo").write_text("MemTotal: 90 MB\nMemAvailable: 55 MB\n")
        frame = self.collector.sample()
        for source in ("disk_bytes", "memory_bytes"):
            self.assertIsNone(frame["host"][source])
        self.assertIsNone(frame["host"]["cpu_pct"]["cpu"])
        self.assertEqual(frame["quality"]["cpu"], "unavailable")

    def test_no_forecast_is_a_proposal(self):
        for resource in inference.RESOURCES:
            self.mock_provider(resource)
            prediction, state = self.observe(resource)
            self.assertEqual(state, "observed")
            self.assertEqual(prediction["resource"], resource)
            with self.assertRaises(runtime.ProposalError):
                runtime.parse_proposal(prediction, self.frame, 3 * SECOND)
            self.assertEqual(runtime.decide(self.frame, None, None)[0]["outcome"], "LEAVE")
        self.mock_provider(label="abstain", confidence=None)
        self.assertEqual(self.observe(), (None, "abstained"))

    def test_incompatible_stale_or_missing(self):
        self.assertEqual(self.observe(), (None, "unavailable"))
        for change in (
            dict(schema=True), dict(pid=True), dict(start_ticks=8), dict(run="other"),
            dict(boot="unrelated"), dict(model_version="other"), dict(prediction_ns=0),
            dict(prediction_ns=4 * SECOND), dict(feature_cutoff_ns=1), dict(label="boost"),
            dict(resource="memory"), dict(horizon_ns=2), dict(confidence=True),
            dict(confidence=float("nan")), dict(confidence=1.1), dict(value=42),
        ):
            with self.subTest(change=change):
                self.mock_provider(**change)
                self.assertEqual(self.observe(), (None, "rejected"))
        self.mock_provider()
        self.assertIsNone(self.observe(now=4 * SECOND)[0])
        self.assertIsNone(self.observe(now=9 * SECOND)[0])
        with patch.object(inference, "load_json", side_effect=TimeoutError), patch.object(
            inference.time, "monotonic_ns", return_value=3 * SECOND
        ):
            self.assertEqual(self.read_reply("cpu"), (None, "timeout"))
        self.frame["processes"][0]["quality"]["cpu"] = "reset"
        self.assertIsNone(self.observe()[0])
