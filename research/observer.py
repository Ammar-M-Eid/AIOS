"""Measure five fresh ordinary observer launches without any workload generator."""
import json
import statistics
import subprocess
import sys

if __name__ == "__main__":
    runs = [json.loads(subprocess.check_output(
        [sys.executable, "-B", "-m", "gp1_demo.measure"], timeout=45)) for _ in range(5)]
    print(json.dumps(dict(runs=runs, median_pct_one_cpu=statistics.median(
        r["mean_pct_one_cpu"] for r in runs)), indent=2))
