"""Offline safety and persistence tests. Only temporary files and socket spies."""

import os
import sqlite3
import subprocess
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from gp1_demo import diagnostics, runtime, storage


class Recovery(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        storage.init(self.home)
        self.permit = self.home / "permit"
        self.permit.write_text("obsolete")

    def test_corruption_stays_latched_after_event_repair(self):
        storage.audit(self.home, "one")
        storage.audit(self.home, "two")
        with closing(storage.connect(self.home, "audit")) as db, db:
            old = db.execute("SELECT payload FROM events WHERE id=1").fetchone()[0]
            db.execute("UPDATE events SET payload='{}' WHERE id=1")
        self.assertEqual(runtime.watch_once(self.home, self.home)["state"], "audit_failure")
        self.assertFalse(self.permit.exists())
        with closing(storage.connect(self.home, "audit")) as db, db:
            db.execute("UPDATE events SET payload=? WHERE id=1", (old,))
        self.assertFalse(storage.verify(self.home))
        self.assertRaises(RuntimeError, storage.audit, self.home, "reopened")
        self.assertRaises(RuntimeError, storage.init, self.home)

    def test_refuse_restart_and_revoke_after_chain_lockout(self):
        from types import SimpleNamespace

        storage.lock_audit(self.home)
        args = SimpleNamespace(home=self.home, pid=[123], limit=1)
        with patch.object(runtime, "Collector") as collector, patch.object(
            runtime, "collect_frames"
        ) as loop, self.assertLogs(level="ERROR"):
            collector.return_value.run = "demo"
            with self.assertRaises(SystemExit) as error:
                runtime.collect(args)
        self.assertEqual(error.exception.code, 1)
        self.assertEqual(storage.collector_state(self.home, "demo"), "failed")
        loop.assert_not_called()

    @unittest.skipUnless(os.name == "posix", "Linux collector lock")
    def test_fresh_frame_needs_live_matching_collector_for_permit(self):
        import fcntl
        import time

        storage.set_collector(self.home, "one", "running")
        storage.save(self.home, dict(run="one", boot=runtime.BOOT.read_text().strip(),
                                     mono_ns=time.monotonic_ns()))
        with (self.home / "collector.lock").open("w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            lock.write("one")
            lock.flush()
            self.assertEqual(runtime.watch_once(self.home, self.home)["state"], "ready")
            self.assertTrue(self.permit.exists())
            self.assertFalse(runtime.collector_present(self.home, "two"))
        self.assertEqual(runtime.watch_once(self.home, self.home)["state"], "collector_missing")
        self.assertFalse(self.permit.exists())

    def test_missing_and_future_databases(self):
        sample = self.home / "samples.sqlite3"
        held = self.home / "original"
        sample.rename(held)
        self.assertRaises(sqlite3.Error, storage.heartbeat, self.home, {"state": "ready"})
        self.assertFalse(sample.exists())
        held.rename(sample)
        with closing(storage.connect(self.home)) as db:
            db.execute("PRAGMA user_version=99")
        self.assertRaises(RuntimeError, storage.init, self.home)
        self.assertRaises(RuntimeError, storage.window, self.home)
        with closing(sqlite3.connect(sample)) as db:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone(), (99,))

    def test_no_silent_repair_of_missing_table(self):
        with closing(storage.connect(self.home, "audit")) as db, db:
            db.execute("DROP TABLE events")
        self.assertRaises(sqlite3.Error, storage.init, self.home)

    def test_full_store_rolls_back_eviction_and_reader_sees_committed_data(self):
        storage.save(self.home, {"index": 1}, keep=1, mib=1)
        with self.assertRaises(sqlite3.OperationalError):
            storage.save(self.home, {"blob": "x" * 2**20}, keep=1, mib=1)
        with closing(storage.connect(self.home)) as db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("DELETE FROM frames")
            self.assertEqual(storage.window(self.home), [{"index": 1}])
            db.rollback()
        storage.init(self.home)
        self.assertEqual(storage.window(self.home), [{"index": 1}])

    def test_journal_or_detector_failure(self):
        with patch.object(storage, "verify", side_effect=sqlite3.DatabaseError("corrupt")):
            self.assertRaises(sqlite3.Error, runtime.watch_once, self.home, self.home)
        self.assertFalse(self.permit.exists())
        for fault in (subprocess.TimeoutExpired("fixture", 1), OSError("offline")):
            with patch.object(diagnostics, "load_json", return_value=self.snapshot()), patch.object(
                diagnostics.subprocess, "run", side_effect=fault
            ), patch.object(diagnostics.time, "monotonic_ns", return_value=100):
                self.assertEqual(diagnostics.diagnose("fixture", "boot", "test")["state"], "unknown")

    def snapshot(self):
        return dict(version=1, boot="boot", mono_ns=90, complete=True, enrollment="test",
                    run="example", kind="exclusive-blocking", waits=[["a", "x", "b"]])

    def test_duplicate_and_nonclosing_paths(self):
        frame = self.snapshot()
        with patch.object(diagnostics.subprocess, "run") as detector:
            self.assertRaises(ValueError, diagnostics.evaluate,
                              {**frame, "waits": frame["waits"] * 2}, 100, "boot", "test")
            detector.assert_not_called()
            detector.return_value.stdout = "1\na\n"
            self.assertRaises(ValueError, diagnostics.evaluate, frame, 100, "boot", "test")

    def test_frames_and_proposal_must_agree(self):
        target = dict(pid=47777, start_ticks=3, state="S", cpu_pct=4, io_rates={})
        host = dict(psi={r: {"some": {"avg10_pct": 1}} for r in ("cpu", "io", "memory")}, cpu_pct={"cpu": 10},
                    memory_bytes={}, interval_ns=1, disk_rates={"8:1": {"read_bytes_s": 1}})
        prior = dict(host=host, processes=[target], mono_ns=10, boot="b", run="x")
        sample = dict(prior, mono_ns=11)
        for resource in ("memory", "io", "cpu"):
            proposal = dict(resource=resource, mono_ns=10, pid=47777, start_ticks=3, value=65536)
            admitted = runtime.decide(sample, prior, proposal, True)
            self.assertEqual(admitted[0]["outcome"], "CANDIDATE")
            for change in (dict(boot="other"), dict(run="new"), dict(mono_ns=10),
                           dict(host=dict(host, psi={})), dict(host=dict(host, psi={resource: {}})), dict(processes=[dict(target, state="Z")])):
                result = runtime.decide(dict(sample, **change), prior, proposal, True)
                self.assertEqual(result[0]["outcome"], "DENY")
            self.assertEqual(runtime.decide(sample, prior, dict(proposal, mono_ns=9), True)[0]["outcome"],
                             "DENY")
