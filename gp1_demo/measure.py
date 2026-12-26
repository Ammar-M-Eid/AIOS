"""Single Linux smoke measurement, without a browser, model or workload."""
import json
import platform
import resource
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from . import storage


def main():
    with tempfile.TemporaryDirectory() as folder:
        home = Path(folder) / "state"
        cmd = [sys.executable, "-B", "-m", "gp1_demo.observe",
               "--count", "10", "--home", str(home), "--port", "18769"]
        before = resource.getrusage(resource.RUSAGE_CHILDREN)
        start = time.monotonic()
        subprocess.run(cmd, stdout=subprocess.DEVNULL, check=True, timeout=30)
        elapsed = time.monotonic() - start
        usage = resource.getrusage(resource.RUSAGE_CHILDREN)
        cpu_seconds = (usage.ru_utime - before.ru_utime) + (usage.ru_stime - before.ru_stime)
        frames = storage.window(home, 10)
        assert len(frames) == 10 and storage.verify(home)
        print(json.dumps(dict(
            kernel=platform.release(), python=platform.python_version(),
            samples=len(frames), elapsed_s=round(elapsed, 3),
            mean_pct_one_cpu=round(100 * cpu_seconds / elapsed, 3),
            peak_rss_kib=usage.ru_maxrss,
            sqlite_bytes=sum(p.stat().st_size for p in home.glob("*.sqlite3")),
            scope="observer only, own PID, no lock publisher or browser"
        ), indent=2))


if __name__ == "__main__":
    main()
