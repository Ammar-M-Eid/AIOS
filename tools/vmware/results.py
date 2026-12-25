"""Extract only allowlisted measurements from a private VMware serial log."""
import argparse
import json
import re
from pathlib import Path


def extract(text):
    if text.count("AIOS_LAB_BEGIN") != 1 or "AIOS_CONTROL_PASS" not in text:
        raise ValueError("expected one completed control suite")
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
