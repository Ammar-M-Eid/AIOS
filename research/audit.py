"""Measure the existing verifier on bounded synthetic histories in a temporary directory."""
import json
import statistics
import tempfile
import time
from contextlib import closing
from pathlib import Path

from gp1_demo import storage


def main():
    results = []
    with tempfile.TemporaryDirectory() as folder:
        home = Path(folder) / "fixture"
        storage.init(home)
        seq, digest = 0, ""
        with closing(storage.connect(home, "audit")) as db:
            for n in (100, 1000, 10000):
                with db:
                    for index in range(seq+1, n+1):
                        data = storage.encode(dict(event="fixture", index=index))
                        digest = storage.chain(digest, index, data)
                        db.execute("INSERT INTO events VALUES(?,?,?)", (index, data, digest))
                    db.execute("UPDATE head SET seq=?,hash=?", (n, digest))
                seq = n
                samples = []
                for _ in range(12):
                    start = time.perf_counter_ns()
                    if not storage.verify(home):
                        raise RuntimeError("invalid fixture")
                    samples.append((time.perf_counter_ns() - start) / 1e6)
                results.append(dict(rows=n, median_ms=round(statistics.median(samples[1:]), 3)))
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
