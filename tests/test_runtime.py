import http.client
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from gp1_demo import diagnostics as dg
from gp1_demo import runtime as rt
from gp1_demo import storage as db
from gp1_demo import telemetry as tel
from gp1_demo import web


@unittest.skipUnless(sys.platform == "linux", "Linux only")
class LinuxRuntime(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        db.init(self.home)
        self.src = tel.Collector([os.getpid()])

    def frame(self):
        f = self.src.sample()
        f.update(
            mode="OBSERVE_ONLY",
            diagnostic={"state": "disabled"},
            input="disconnected",
            decisions=rt.decide(f, None, None),
        )
        return f

    def test_live_collection(self):
        f = self.frame()
        self.assertIsNone(f["processes"][0]["cpu_pct"])
        self.assertNotIn("cmdline", db.encode(f))
        self.assertIsNone(f["host"]["psi"]["cpu"]["full"])
        time.sleep(0.06)
        second = self.frame()
        self.assertEqual(
            second["processes"][0]["start_ticks"], f["processes"][0]["start_ticks"]
        )
        self.assertIsNotNone(second["processes"][0]["cpu_pct"])
        self.assertGreater(second["mono_ns"], f["mono_ns"])
        self.assertEqual(second["decisions"][0]["outcome"], "LEAVE")
        self.assertNotIn("diagnostic", rt.features(second))

    def test_reused_pid_during_read(self):
        with patch(
            "gp1_demo.telemetry.process_stat",
            side_effect=[(100, "R", 1, 1), (101, "R", 1, 1)],
        ):
            self.assertEqual(self.frame()["processes"], [])

    def test_deltas_and_malformed_pressure(self):
        q = {}
        self.assertIsNone(tel.rates({"x": 1}, {"x": 2}, 1, q, "x"))
        self.assertEqual(q["x"], "reset")
        path = self.home / "cpu"
        path.write_text("some avg10=nan avg60=0 avg300=0 total=1")
        self.assertRaises(ValueError, tel.psi, path)
        self.assertIsNone(tel.read(lambda: tel.psi(path), q, "psi"))
        self.assertEqual(q["psi"], "invalid")

    def test_rolling_retention_and_read_only(self):
        for i in range(5):
            db.save(self.home, {"index": i}, keep=2)
        self.assertEqual(db.window(self.home, 10), [{"index": 3}, {"index": 4}])
        with closing(db.connect(self.home, readonly=True)) as c:
            self.assertRaises(sqlite3.OperationalError, c.execute, "DELETE FROM frames")

    def test_audit_mutation_blocks_permit(self):
        active = self.frame()
        db.set_collector(self.home, active["run"], "running")
        db.save(self.home, active)
        with patch.object(rt, "collector_present", return_value=True):
            rt.watch_once(self.home, self.home)
        self.assertTrue((self.home / "permit").exists())
        with closing(db.connect(self.home, "audit")) as c, c:
            c.execute("UPDATE events SET payload='{}'")
        self.assertFalse(db.verify(self.home))
        self.assertEqual(rt.watch_once(self.home, self.home)["state"], "audit_failure")
        self.assertFalse((self.home / "permit").exists())
        self.assertRaises(RuntimeError, db.init, self.home)

    def test_missing_audit_file(self):
        (self.home / "audit.sqlite3").unlink()
        self.assertRaises(RuntimeError, db.init, self.home)

    def test_chain_tail(self):
        db.audit(self.home, "event")
        with closing(db.connect(self.home, "audit")) as c, c:
            c.execute("DELETE FROM events")
        self.assertFalse(db.verify(self.home))

    def test_stale(self):
        f = self.frame()
        f["mono_ns"] -= 10**10
        f["diagnostic"] = {"state": "observed_cycle", "mono_ns": f["mono_ns"]}
        db.save(self.home, f)
        self.assertEqual(rt.watch_once(self.home, self.home)["state"], "stale")
        self.assertEqual(rt.status(self.home)["diagnostic"]["state"], "unknown")
        self.assertFalse((self.home / "permit").exists())

    def test_external_contract(self):
        prior = self.frame()
        p = prior["processes"][0]
        request = dict(
            run=prior["run"],
            mono_ns=prior["mono_ns"],
            pid=p["pid"],
            start_ticks=p["start_ticks"],
            resource="cpu",
            value=120,
            version=1,
        )
        now = time.monotonic_ns()
        parsed = rt.parse_proposal(request, prior, now)
        self.assertEqual(
            rt.decide(self.frame(), prior, parsed)[0]["outcome"], "RECOMMEND"
        )
        self.assertEqual(
            rt.decide(self.frame(), prior, parsed, True)[0]["outcome"], "DENY"
        )
        for change in (
            dict(value=True),
            dict(value=50000),
            dict(resource="memory.max"),
            dict(pid=0),
            dict(run="x"),
            dict(path="x"),
            dict(mono_ns=now + 1),
        ):
            self.assertRaises(
                ValueError, rt.parse_proposal, {**request, **change}, prior, now
            )
        self.assertRaises(ValueError, rt.parse_proposal, request, prior, now + 10**10)

    def test_snapshot_modes(self):
        registry = dg.Registry("T")
        snap = registry.snapshot()
        snap["waits"] = [["a", "x", "b"], ["b", "y", "c"], ["c", "z", "a"]]
        now = time.monotonic_ns()
        self.assertEqual(
            len(dg.evaluate(snap, now, registry.boot, "T")["cycles"][0]), 3
        )
        for changed in (
            dict(complete=False),
            dict(boot="other"),
            dict(mono_ns=now - 10**10),
            dict(waits=[["a", "x", "b"], ["d", "x", "c"]]),
        ):
            self.assertRaises(
                ValueError, dg.evaluate, {**snap, **changed}, now, registry.boot, "T"
            )
        snap["waits"].pop()
        self.assertEqual(
            dg.evaluate(snap, now, registry.boot, "T")["state"], "no_observed_cycle"
        )

    def test_real_mutex_fixture(self):
        path = self.home / "snapshot"
        subprocess.run(
            [
                sys.executable,
                "-B",
                "-m",
                "gp1_demo.locks",
                str(path),
                "--cycle",
                "--seconds",
                "1",
            ],
            timeout=5,
            check=True,
        )
        self.assertEqual(
            dg.diagnose(path, self.src.boot, "example")["state"], "observed_cycle"
        )
        self.assertEqual(dg.diagnose(path, self.src.boot, "wrong")["state"], "unknown")

    def test_http_boundary(self):
        db.save(self.home, self.frame())
        rt.watch_once(self.home, self.home)
        with web.server(self.home, 0) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                for method, route, code in [
                    ("GET", "/", 200),
                    ("GET", "/api/status", 200),
                    ("GET", "/api/history", 200),
                    ("GET", "/api/audit", 200),
                    ("GET", "/api/capabilities", 200),
                    ("POST", "/api/status", 501),
                    ("PUT", "/", 501),
                    ("GET", "/api/actuate", 404),
                ]:
                    with closing(
                        http.client.HTTPConnection(
                            "127.0.0.1", server.server_port, timeout=3
                        )
                    ) as client:
                        client.request(method, route)
                        res = client.getresponse()
                        self.assertEqual(res.status, code)
                        if route == "/api/status" and method == "GET":
                            self.assertEqual(
                                json.loads(res.read())["mode"], "OBSERVE_ONLY"
                            )
            finally:
                server.shutdown()
                thread.join()
