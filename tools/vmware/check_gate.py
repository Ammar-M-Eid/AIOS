"""Compare prior evidence to subsequent deadline misses in unmodified lab windows."""

import json
from pathlib import Path

from .study_results import RESOURCES, validate


def compare(rows):
    validate(rows)
    output = {}
    for resource in RESOURCES:
        cases = [row for row in rows if row["resource"] == resource]
        # A and B always run without an intervention, regardless of policy eligibility.
        refs = [row for row in cases if row["arm"] in ("A", "B")]
        counts = {}
        for method in ("busy", "pressure", "progress", "combined"):
            counts[method] = dict(tp=0, fp=0, tn=0, fn=0)
        for row in refs:
            progress = all(w["missed"] >= 2 for w in row["pre"])
            pressure = all(w["psi"] >= 1 for w in row["pre"])
            signals = dict(
                busy=all(w["cpu"] >= 90 for w in row["pre"]),
                pressure=pressure,
                progress=progress,
                combined=row["gate"],
            )
            if row["gate"] is not (progress and pressure):
                raise ValueError("inconsistent preliminary gate")
            # At least 25 percent of 30 is 8 requests.
            impact = row["work"]["missed"] >= 8
            for method, predicted in signals.items():
                counts[method][
                    ("t" if predicted == impact else "f") + ("p" if predicted else "n")
                ] += 1
        output[resource] = counts
    return output


if __name__ == "__main__":
    evidence = Path("research/workload/results.json")
    print(json.dumps(compare(json.loads(evidence.read_text())["trials"]), indent=2))
