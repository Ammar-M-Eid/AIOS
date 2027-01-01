"""Portable regression fixtures for runtime safety boundaries."""

import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from gp1_demo import diagnostics, runtime, storage, telemetry


class SafetyRegression(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        storage.init(self.home)
        storage.set_collector(self.home, "run", "running")
        self.permit = self.home / "permit"
        self.permit.write_text("previous permit")
        self.boot = self.home / "boot"
        self.boot.write_text("boot-id")

    def test_external_health_rejects_stale_or_foreign_reports_and_private_slot(self):
        report = self.home / "report"
        storage.heartbeat(self.home, dict(state="ready", run="run", mono_ns=100))
        storage.save(self.home, dict(boot="boot-id", run="run", mono_ns=100,
                                     diagnostic={"state": "disabled"}, mode="OBSERVE_ONLY"))
        with patch.dict(runtime.os.environ, AIOS_EXTERNAL_WATCHDOG="1"), patch.object(
            runtime, "REPORT", report
        ), patch.object(runtime, "BOOT", self.boot), patch.object(runtime.time, "monotonic_ns", return_value=100):
            for raw in ("{", "null", "[]", json.dumps(dict(boot="prior", run="run", mono_ns=100,
                                                           state="ready"))):
                report.write_text(raw)
                self.assertEqual(runtime.status(self.home)["state"], "watchdog_missing")
            for run, stamp in (("old", 100), ("run", 101), ("run", -4000000000)):
                report.write_text(json.dumps(dict(boot="boot-id", run=run, mono_ns=stamp, state="ready")))
                self.assertEqual(runtime.status(self.home)["state"], "watchdog_missing")
            report.write_text(json.dumps(dict(boot="boot-id", run="run", mono_ns=100, state="ready")))
            self.assertEqual(runtime.status(self.home)["state"], "ready")
            with patch.object(runtime.storage, "heartbeat", side_effect=AssertionError):
                report.unlink()
                self.assertEqual(runtime.status(self.home)["state"], "watchdog_missing")

    def test_watchdog_retracts_permit_on_read_exception(self):
        with patch.object(storage, "window", side_effect=sqlite3.OperationalError):
            with self.assertRaises(sqlite3.OperationalError):
                runtime.watch_once(self.home, self.home)
        self.assertFalse(self.permit.exists())

    def test_watchdog_does_not_renew_frame_expiring_during_audit(self):
        storage.save(self.home, {"run": "run", "boot": "boot-id", "mono_ns": 100})
        with patch.object(runtime, "BOOT", self.boot), patch.object(
            runtime.time, "monotonic_ns", side_effect=[100, 6_000_000_100]
        ):
            self.assertEqual(runtime.watch_once(self.home, self.home)["state"], "stale")
        self.assertFalse(self.permit.exists())

    def test_stop_during_heartbeat_is_reported_and_audited(self):
        storage.save(self.home, {"run": "run", "boot": "boot-id", "mono_ns": 100})
        with patch.object(runtime, "BOOT", self.boot), patch.object(
            runtime.time, "monotonic_ns", return_value=100
        ), patch.object(storage, "collector_state", side_effect=["running", "stopped"]):
            result = runtime.watch_once(self.home, self.home)
        self.assertEqual(result["state"], "collector_stopped")
        self.assertEqual(storage.heartbeat(self.home), result)
        self.assertEqual(storage.events(self.home)[0]["details"]["state"], "collector_stopped")
        self.assertFalse(self.permit.exists())

    def test_observer_rechecks_age_after_heartbeat(self):
        storage.save(self.home, {"run": "run", "boot": "boot-id", "mono_ns": 100})
        with patch.object(runtime, "BOOT", self.boot), patch.object(
            runtime.time, "monotonic_ns", side_effect=[100, 100, 6_000_000_100]
        ):
            result = runtime.watch_once(self.home)
        self.assertEqual(result["state"], "stale")
        self.assertEqual(storage.events(self.home)[0]["details"]["state"], "stale")
        self.assertEqual(self.permit.read_text(), "previous permit")

    def test_installed_admission_never_falls_back_to_private_store(self):
        old = self.home / "audit.sqlite3"
        original = old.read_bytes()
        with patch.object(storage, "EXTERNAL_HOME", self.home), patch(
            "gp1_demo.audit_ipc.request", side_effect=storage.AuditLockout("no acknowledgement")
        ) as send:
            with self.assertRaises(storage.AuditLockout):
                storage.audit(self.home, "stop", run="a" * 32)
            send.assert_called_once_with("append", event="stop", details={"run": "a" * 32})
            with self.assertRaises(storage.AuditLockout):
                storage.init(self.home)
        self.assertEqual(old.read_bytes(), original)

    @unittest.skipUnless(sys.platform == "linux", "Linux peer credentials")
    def test_installed_writer_denial_and_single_commit(self):
        import os
        import socket
        from gp1_demo import audit_writer as writer

        run = "a" * 32
        frame = storage.encode(dict(op="append", event="start",
                                    details=dict(run=run, mode="OBSERVE_ONLY"))).encode()

        def receive(packet, uid=os.getuid()):
            left, right = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
            with left, right:
                left.sendall(packet)
                return writer.handle(self.home, right, uid)

        with self.assertRaises(PermissionError):
            receive(frame, os.getuid() + 1)
        for bad in [b'{"op":"reset"}', b'{"op":"recent","op":"check"}', b"x"*32769,
                    frame.replace(b"OBSERVE_ONLY", b"LAB"), frame.replace(b"start", b"control")]:
            with self.assertRaises(ValueError):
                receive(bad)
        denials = storage.events(self.home)
        self.assertEqual(len(denials), 6)
        self.assertEqual(len({r["details"]["incident_id"] for r in denials}), 6)
        self.assertTrue(all(r["event"] == "submission_denied" for r in denials))
        self.assertEqual(denials[-1]["details"]["reason"], "wrong_peer")
        self.assertEqual(json.loads(receive(frame)), {"ok": 7})
        self.assertEqual(storage.events(self.home)[0]["details"]["producer_uid"], os.getuid())
        self.assertTrue(storage.verify(self.home))

    @unittest.skipUnless(sys.platform == "linux", "installed audit writer")
    def test_writer_latches_bad_prefix_even_when_tail_matches(self):
        from gp1_demo import audit_writer as writer

        storage.audit(self.home, "start")
        storage.audit(self.home, "stop")
        with sqlite3.connect(self.home / "audit.sqlite3") as db:
            db.execute("UPDATE events SET payload='{}' WHERE id=1")
        with self.assertRaises(storage.AuditLockout):
            writer.validate(self.home)
        self.assertTrue((self.home / "audit.lockout").exists())
        with self.assertRaises(storage.AuditLockout):
            storage.audit(self.home, "start")

    def test_audit_cannot_recreate_missing_database(self):
        path = self.home / "audit.sqlite3"
        path.unlink()
        with self.assertRaises(sqlite3.OperationalError):
            storage.audit(self.home, "test")
        self.assertFalse(path.exists())

    def test_expired_proposal_never_connects(self):
        storage.heartbeat(self.home, {"state": "ready", "run": "run", "mono_ns": 6_000_000_000})
        decision = {"source_ns": 1}
        with patch.object(runtime.time, "monotonic_ns", return_value=6_000_000_000), patch.object(runtime.socket, "socket") as sock:
            runtime.submit(self.home, "unused", {"run": "run"}, decision)
            sock.assert_not_called()
        self.assertEqual(decision["outcome"], "DENY")

    def test_heartbeat_revoked_after_audit_never_connects(self):
        decision = dict(source_ns=100, pid=12, start_ticks=2, resource="cpu", value=100)
        with patch.object(runtime.time, "monotonic_ns", return_value=100), patch.object(
            storage, "heartbeat", side_effect=[
                {"state": "ready", "run": "run", "mono_ns": 100},
                {"state": "stale", "run": "run", "mono_ns": 100},
            ]
        ), patch.object(runtime.socket, "socket") as sock:
            runtime.submit(self.home, "unused", {"run": "run"}, decision)
            sock.assert_not_called()
        self.assertEqual(decision["outcome"], "DENY")
        self.assertEqual(storage.events(self.home)[0]["details"]["outcome"], "DENY")
        result, request = storage.events(self.home)[:2]
        self.assertEqual(result["details"]["incident_id"], decision["incident_id"])
        self.assertEqual(request["details"]["incident_id"], decision["incident_id"])
        self.assertEqual(result["details"]["request"], request["details"]["request"])

    def test_invalid_retention_bounds(self):
        for value in (0, -1, True):
            with self.assertRaises(ValueError):
                storage.save(self.home, {}, keep=value)
            with self.assertRaises(ValueError):
                storage.window(self.home, value)

    def test_strict_json_parser(self):
        # Linux input path checks are covered in the runtime integration suite.
        for raw in ('{"version":1,"version":2}', '{"value":NaN}', '{"value":Infinity}'):
            with self.assertRaises(ValueError):
                json.loads(raw, object_pairs_hook=diagnostics.unique_object,
                           parse_constant=diagnostics.invalid_constant)
        with self.assertRaises(ValueError):
            runtime.parse_proposal(None, {}, 1)

    def test_counter_schema_change_warms_up(self):
        quality = {}
        self.assertIsNone(telemetry.rates({"a": 1}, {"b": 2}, 1, quality, "rate"))
        self.assertEqual(quality["rate"], "reset")


if __name__ == "__main__":
    unittest.main()
