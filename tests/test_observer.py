from contextlib import closing
import sqlite3
import json
import unittest.mock
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError

from gp1_demo import diagnostics as dg, storage


@unittest.skipUnless(sys.platform == "linux", "Linux procfs and Rust binary required")
class Observer(unittest.TestCase):
    def test_evidence(self):
        snapshot = dict(version=1, boot="boot", enrollment="test", run="run",
                        mono_ns=1, complete=True, kind="exclusive-blocking", waits=[])
        def evaluate(**changes):
            return dg.evaluate(snapshot | changes, 2, "boot", "test")
        self.assertEqual(evaluate()["state"], "no_observed_cycle")
        for changes in [dict(complete=False), dict(mono_ns=3), dict(boot="other"),
                        dict(enrollment="wrong"), dict(kind="recursive")]:
            with self.assertRaises(ValueError):
                evaluate(**changes)
        with self.assertRaises(ValueError):
            dg.evaluate(snapshot, dg.TTL + 2, "boot", "test")
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "snapshot"
            p.write_text(json.dumps(snapshot | dict(mono_ns=time.monotonic_ns(),
                waits=[["A","x","B"],["C","x","D"]])))
            self.assertEqual(dg.diagnose(p, "boot", "test")["state"], "unknown")

    def test_live_cycle_and_dashboard(self):
        from gp1_demo import web, runtime
        with tempfile.TemporaryDirectory() as d:
            home, path = Path(d)/"state", Path(d)/"snapshot"
            cmd = [sys.executable, "-B", "-m", "gp1_demo."]
            with subprocess.Popen(cmd[:-1]+[cmd[-1]+"locks",str(path),"--cycle","--seconds","6"]) as app:
                deadline = time.monotonic()+4
                while not path.exists() or len(json.loads(path.read_text())["waits"]) != 2:
                    self.assertLess(time.monotonic(),deadline)
                    time.sleep(.05)
                subprocess.run(cmd[:-1]+[cmd[-1]+"observe","--home",str(home),
                    "--snapshot",str(path),"--enrollment","example","--count","3",
                    "--port","18765"],check=True,timeout=8)
                self.assertEqual(app.wait(timeout=8),0)
            frames = storage.window(home,3)
            self.assertEqual(len(frames),3)
            frame = frames[-1]
            self.assertEqual(frame["mode"],"OBSERVE_ONLY")
            self.assertEqual(frame["diagnostic"]["state"],"observed_cycle")
            self.assertEqual(len(frame["diagnostic"]["cycles"][0]),2)
            self.assertEqual(set(frame["host"]["psi"]),{"cpu","memory","io"})
            for key in ("memory_bytes","vmstat_rates","disk_rates","cpu_pct"):
                self.assertTrue(frame["host"][key],key)
            self.assertIsNotNone(frame["processes"][0]["cpu_pct"])
            self.assertTrue(storage.verify(home))
            import threading
            with web.server(home,0) as http:
                thread=threading.Thread(target=http.serve_forever,daemon=True)
                thread.start()
                self.addCleanup(thread.join,2)
                try:
                    url=f"http://127.0.0.1:{http.server_port}"
                    for route in ["/","/api/status","/api/history","/api/audit","/api/capabilities"]:
                        with urlopen(url+route,timeout=2) as response:
                            self.assertEqual(response.status,200)
                    with self.assertRaises(HTTPError) as error:
                        urlopen(Request(url+"/api/status",method="POST"),timeout=2)
                    error.exception.close()
                    self.assertEqual(error.exception.code,501)
                finally:
                    http.shutdown()
            with unittest.mock.patch.object(runtime.time,"monotonic_ns",return_value=frame["mono_ns"]+dg.TTL+1):
                self.assertEqual(runtime.status(home)["diagnostic"]["state"],"unknown")
            with closing(sqlite3.connect(home / "audit.sqlite3")) as db, db:
                db.execute("UPDATE events SET payload='{}' WHERE id=1")
            self.assertFalse(storage.verify(home))
