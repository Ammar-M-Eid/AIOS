import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

from gp1_demo.storage import verify, window


@unittest.skipUnless(sys.platform == "linux", "Linux only")
class Handoff(unittest.TestCase):
    def test_observation_never_writes(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)
            process = subprocess.Popen(
                [
                    sys.executable,
                    "-B",
                    "-m",
                    "gp1_demo.service",
                    "collect",
                    "--home",
                    d,
                    "--count",
                    "3",
                    "--interval",
                    "0.6",
                    "--export",
                    "--pid",
                    str(os.getpid()),
                    "--proposal",
                    str(path / "proposal.json"),
                ]
            )
            try:
                deadline = time.monotonic() + 4
                while (
                    not (path / "features.json").is_file()
                    and time.monotonic() < deadline
                ):
                    time.sleep(0.02)
                features = json.loads((path / "features.json").read_text())
                identity = features["processes"][0]
                proposal = {k: features[k] for k in ("version", "run", "mono_ns")}
                proposal.update(
                    pid=identity["pid"],
                    start_ticks=identity["start_ticks"],
                    resource="cpu",
                    value=110,
                )
                (path / "proposal.json").write_text(json.dumps(proposal))
                self.assertEqual(process.wait(timeout=6), 0)
                frames = window(path, 10)
                self.assertEqual(
                    [f["decisions"][0]["outcome"] for f in frames],
                    ["LEAVE", "RECOMMEND", "LEAVE"],
                )
                self.assertEqual(frames[-1]["input"], "unavailable_or_invalid")
                self.assertTrue(verify(path))
            finally:
                if process.poll() is None:
                    process.terminate()
                    process.wait(timeout=5)
