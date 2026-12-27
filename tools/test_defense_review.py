"""Integration regressions for proposal handling, freshness and watchdog health."""

import json
import os
import sqlite3
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from gp1_demo import runtime, storage, telemetry


@unittest.skipUnless(
    sys.platform == "linux", "Linux procfs and Linux identity required"
)
class Review(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name)
        storage.init(self.home)
        self.args = SimpleNamespace(
            home=self.home,
            count=1,
            interval=0.2,
            pid=[os.getpid()],
            limit=4,
            proposal=None,
            actuator=None,
            children=[],
            keep=10,
            mib=128,
            export=False,
            snapshot=None,
            enrollment=None,
        )

    def test_rejections_keep_reason_and_count(self):
        path = self.args.proposal = self.home / "request.json"
        self.args.count = 3
        path.write_text('{"sensitive":"should-not-escape"}')
        with patch.object(runtime, "submit") as submit:
            runtime.collect(self.args)
            submit.assert_not_called()
        for f in storage.window(self.home, 3):
            self.assertEqual(f["input_reason"], "malformed")
            self.assertEqual(f["decisions"][0]["reason"], "malformed")
            self.assertEqual(f["decisions"][0]["outcome"], "LEAVE")
        log = storage.events(self.home)
        self.assertTrue(storage.verify(self.home))
        self.assertNotIn("should-not-escape", str(log))
        self.assertNotIn(str(path), str(log))
        rejected = [e["details"] for e in log if e["event"] == "proposal_rejected"]
        self.assertEqual(len({e["window_ns"] for e in rejected}), 3)
        self.assertEqual({e["reason"] for e in rejected}, {"malformed"})

    def test_proposal_rejection_taxonomy(self):
        now = time.monotonic_ns()
        path = self.home / "request"
        self.assertEqual(runtime.read_proposal(None, None), (None, "disconnected"))
        self.assertEqual(runtime.read_proposal(path, None), (None, "missing"))
        with patch.object(
            runtime, "load_json", side_effect=PermissionError("classified")
        ):
            self.assertEqual(runtime.read_proposal(path, None), (None, "unreadable"))
        prior = dict(run="r", mono_ns=now, processes=[dict(pid=5, start_ticks=3)])
        valid = dict(
            version=1,
            run="r",
            mono_ns=now,
            pid=5,
            start_ticks=3,
            resource="cpu",
            value=150,
        )
        for changes, expected in [
            ({}, "validated"),
            (dict(mono_ns=now-6_000_000_000), "stale"),
            (dict(start_ticks=2), "target_changed"),
            (dict(run="s"), "window_mismatch"),
            (dict(value=True), "malformed"),
            (dict(value=-1), "out_of_bounds"),
            (dict(resource="other"), "unsupported_resource"),
        ]:
            path.write_text(json.dumps(valid | changes))
            with self.subTest(code=expected):
                proposal, reason = runtime.read_proposal(path, prior)
                self.assertEqual(reason, expected)
                self.assertEqual(proposal, valid if not changes else None)

    def test_stopped_restart_failure_and_expiry(self):
        runtime.collect(self.args)
        health = runtime.watch_once(self.home, self.home)
        self.assertEqual(health["state"], "collector_stopped")
        self.assertFalse((self.home / "permit").exists())
        status = runtime.status(self.home)
        self.assertTrue(status["sample_fresh"])
        self.assertEqual(status["collector"], "stopped")
        self.assertEqual(status["mode"], "OBSERVE_ONLY")
        with patch.object(runtime, "fresh", return_value=False):
            self.assertEqual(runtime.status(self.home)["state"], "stale")
        frame = storage.window(self.home)[0]
        frame["run"] = "other"
        storage.set_collector(self.home, "other", "running")
        storage.save(self.home, frame)
        self.assertEqual(runtime.status(self.home)["state"], "watchdog_missing")
        self.args.children = [SimpleNamespace(is_alive=lambda: False)]
        with self.assertRaises(RuntimeError):
            runtime.collect(self.args)
        self.assertNotEqual(runtime.status(self.home)["state"], "ready")

    def test_watchdog_failure_revokes_and_logs_once(self):
        path = self.home / "permit"
        with patch.object(
            runtime, "watch_once", side_effect=sqlite3.OperationalError("private")
        ):
            with self.assertLogs(level="WARNING") as logs:
                last = None
                for _ in range(2):
                    path.write_text("permit")
                    last = runtime.check_watchdog(self.home, self.home, last)
                    self.assertFalse(path.exists())
        self.assertEqual(len(logs.output), 1)
        self.assertIn("storage", logs.output[0])
        self.assertNotIn("private", logs.output[0])

    def test_pressure_preflight(self):
        with patch.object(telemetry, "PROC", self.home):
            c = telemetry.capabilities()
            self.assertFalse(c["psi"]["memory"])
            self.assertIn("psi.memory", c["quality"])
