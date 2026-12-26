"""Extract only allowlisted measurements from a private VMware serial log."""
import argparse
import json
import re
import math
from pathlib import Path


def extract(text):
    if text.count("AIOS_LAB_BEGIN") != 1 or "AIOS_CONTROL_PASS" not in text:
        raise ValueError("expected one completed control suite")
    if text.count("AIOS_LAB_PASS") != 1 or 'VERSION_ID="26.10"' not in text:
        raise ValueError("missing Ubuntu 26.10 suite completion")
    expected = {
        "cpu": ("cpu.weight", "-", "100", "150"),
        "memory": ("memory.high", "-", "max", "134217728"),
        "io": ("io.weight", "8:0", "100", "150"),
    }
    results = []
    for row in re.findall(r'AIOS_RESULT (\{[^\r\n]+\})', text):
        record = json.loads(row)
        fields = ("resource", "control", "device", "initial", "applied", "restored",
                  "fault", "observed_ms", "revoke_to_restore_ms", "journal_clear")
        if set(record) != set(fields):
            raise ValueError("unexpected result schema")
        if (record["initial"] != record["restored"] or record["initial"] == record["applied"]
                or record["journal_clear"] is not True):
            raise ValueError("failed readback or journal check")
        if type(record["fault"]) is not bool or expected.get(record["resource"]) != tuple(
                record[k] for k in ("control", "device", "initial", "applied")):
            raise ValueError("unexpected control or trial")
        elapsed, lag = record["observed_ms"], record["revoke_to_restore_ms"]
        if type(elapsed) not in (int, float) or not math.isfinite(elapsed) or elapsed <= 0:
            raise ValueError("invalid elapsed time")
        if record["fault"]:
            if type(lag) not in (int, float) or not 0 <= lag <= elapsed <= 2000:
                raise ValueError("invalid recovery time")
        elif lag is not None:
            raise ValueError("unexpected revocation")
        results.append(record)
    if len(results) != 6 or {(r["resource"], r["fault"]) for r in results} != {
            (k, b) for k in ("cpu", "memory", "io") for b in (False, True)}:
        raise ValueError("incomplete matrix")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("serial", type=Path)
    args = parser.parse_args()
    print(json.dumps(extract(args.serial.read_text(errors="replace")), indent=2))
