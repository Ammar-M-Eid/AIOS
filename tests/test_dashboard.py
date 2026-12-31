"""Local read-only projection tests using synthetic samples and temporary databases."""

from http.client import HTTPConnection
import json
import tempfile
import threading
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from gp1_demo import projection, runtime, storage, web


class DashboardProjection(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        storage.init(self.home)
        self.now = 10_000_000_000
        self.boot = self.home / "boot-id"
        self.boot.write_text("fixture-boot")
        self.frame = dict(
            run="session",
            boot="fixture-boot",
            mono_ns=self.now,
            utc="2026-01-01T00:00:00Z",
            mode="OBSERVE_ONLY",
            host=dict(cpu_pct=dict(cpu=0), memory_bytes=None, psi=dict(io=None)),
            diagnostic=dict(state="observed_cycle", mono_ns=self.now - 4_900_000_000),
        )
        storage.set_collector(self.home, "session", "running")
        storage.heartbeat(
            self.home, dict(run="session", state="ready", mono_ns=self.now - 2_500_000_000)
        )

    def status(self):
        with patch.object(runtime, "BOOT", self.boot), patch.object(
            runtime.time, "monotonic_ns", return_value=self.now
        ):
            return runtime.status(self.home)

    def test_installed_projection_has_no_store_fallback_or_renewal(self):
        storage.save(self.home, self.frame)
        def publish_file(path, content, mode):
            self.assertEqual(mode, 0o640)
            path.write_text(content)

        with patch.object(runtime, "atomic", publish_file), patch.object(
            web, "capabilities", return_value={}
        ), patch.object(
            projection, "VIEW", self.home
        ), patch.object(
            runtime, "BOOT", self.boot
        ), patch.object(runtime.time, "monotonic_ns", return_value=self.now):
            projection.publish(self.home)
            with patch.object(storage, "window", side_effect=AssertionError):
                status = projection.read(self.home, "/api/status")
                self.assertEqual(status["state"], "ready")
                self.assertEqual(len(projection.read(self.home, "/api/history")), 1)
                with patch.object(runtime.time, "monotonic_ns", return_value=self.now + 25_000_001):
                    aged = projection.read(self.home, "/api/status")
                    self.assertEqual(aged["valid_ms"], status["valid_ms"] - 26)
                with patch.object(runtime.time, "monotonic_ns", return_value=self.now + 501_000_000):
                    for path in ("/api/status", "/api/history", "/api/audit", "/api/capabilities"):
                        with self.assertRaises(ValueError):
                            projection.read(self.home, path)
                self.boot.write_text("other-boot")
                with self.assertRaises(ValueError):
                    projection.read(self.home, "/api/audit")
                (self.home / "view.json").unlink()
                with self.assertRaises(FileNotFoundError):
                    projection.read(self.home, "/api/status")

    def test_sample_heartbeat_and_lock_expire_independently(self):
        storage.save(self.home, self.frame)
        status = self.status()
        self.assertEqual(status["valid_ms"], 500)
        self.assertEqual(status["diagnostic"]["valid_ms"], 100)
        self.now += 110_000_000
        self.assertEqual(self.status()["diagnostic"]["state"], "unknown")
        self.assertEqual(self.status()["valid_ms"], 390)
        self.now += 400_000_000
        self.assertEqual(self.status()["state"], "watchdog_missing")
        self.assertNotIn("valid_ms", self.status())
        storage.heartbeat(
            self.home, dict(run="session", state="ready", mono_ns=self.now)
        )
        storage.save(self.home, dict(self.frame, mono_ns=self.now - 4_950_000_000))
        self.assertEqual(self.status()["valid_ms"], 50)
        self.now += 51_000_000
        self.assertEqual(self.status()["state"], "stale")

    def test_readonly_routes_and_session_history(self):
        storage.save(self.home, dict(self.frame, run="previous"))
        storage.save(self.home, self.frame)
        storage.audit(self.home, "test")

        def snapshot():
            return {p.name: p.read_bytes() for p in self.home.iterdir()}

        initial = snapshot()
        with web.server(self.home, 0) as http:
            worker = threading.Thread(target=http.serve_forever, daemon=True)
            worker.start()

            def fetch(method, path, status, headers=None):
                with closing(HTTPConnection("127.0.0.1", http.server_port, timeout=3)) as client:
                    client.request(method, path, headers=headers or {})
                    result = client.getresponse()
                    self.assertEqual(result.status, status, (method, path))
                    return result.read()

            try:
                with patch.object(runtime, "BOOT", self.boot), patch.object(
                    runtime.time, "monotonic_ns", return_value=self.now
                ):
                    self.assertEqual(json.loads(fetch("GET", "/api/status", 200))["state"], "ready")
                history = json.loads(fetch("GET", "/api/history", 200))
                self.assertEqual(len(history), 1)
                self.assertEqual(history[0]["run"], "session")
                self.assertEqual(history[0]["cpu"], 0)
                self.assertIsNone(history[0]["ram"])
                self.assertIsNone(history[0]["pressure"]["io"])
                fetch("GET", "/api/audit", 200)
                fetch("GET", "/api/actuate", 404)
                fetch("GET", "/", 403, {"Host": "unapproved"})
                fetch("GET", "/api/status", 403, {"Sec-Fetch-Site": "cross-site"})
                for method in ("POST", "DELETE", "PUT", "PATCH", "TRACE", "OPTIONS", "HEAD"):
                    for route in ("/", "/api/status", "/api/history", "/api/audit", "/api/capabilities"):
                        fetch(method, route, 501)
            finally:
                http.shutdown()
                worker.join(3)
        self.assertEqual(snapshot(), initial)


if __name__ == "__main__":
    unittest.main()
