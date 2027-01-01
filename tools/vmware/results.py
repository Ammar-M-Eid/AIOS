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


LIFECYCLE = (
    "AIOS_LAB_BEGIN",
    "AIOS_SUITE lifecycle-v1",
    "AIOS_RESTART fresh_run clean_stop observe_only",
    "AIOS_CRASH automatic_restart fresh_run audit_verified",
    "AIOS_FULL zero_free failed_write retry_denied",
    "AIOS_RECOVER fresh_run intact_chain clean_shutdown",
    "AIOS_COLLECTOR_CRASH prior_restored pending_clear",
    "AIOS_ACTOR_CRASH pending_preserved restart_denied manual_restore_verified",
    "AIOS_POLICY_FULL permit_revoked prior_restored pending_clear",
    "AIOS_CONTROL_PASS",
    "AIOS_LAB_PASS",
)


def lifecycle(text):
    """Require the complete fault sequence in addition to the six control rows."""
    # Rust libtest can emit ANSI colors and select the ASCII character set on a tty.
    text = re.sub(r"\x1b(?:\[[0-9;]*m|\(B)", "", text)
    rows = extract(text)
    lines = text.splitlines()
    markers = list(LIFECYCLE)
    correlated = "AIOS_SUITE lifecycle-v9" in lines
    witnessed = correlated or "AIOS_SUITE lifecycle-v8" in lines
    isolated = witnessed or "AIOS_SUITE lifecycle-v7" in lines
    projected = isolated or "AIOS_SUITE lifecycle-v6" in lines
    split = projected or "AIOS_SUITE lifecycle-v5" in lines
    revised = split or "AIOS_SUITE lifecycle-v4" in lines
    latest = revised or "AIOS_SUITE lifecycle-v3" in lines
    app_count = 72 if correlated else 66 if witnessed else 61 if isolated else 58 if projected else 57 if split else 56
    rust_count = 18 if split else 17 if revised else 15 if latest else 14
    if latest or "AIOS_SUITE lifecycle-v2" in lines:
        markers[1] = f"AIOS_SUITE lifecycle-v{9 if correlated else 8 if witnessed else 7 if isolated else 6 if projected else 5 if split else 4 if revised else 3 if latest else 2}"
        markers.insert(6, "AIOS_JOURNAL writer_killed rollback_verified chain_verified")
    elif "AIOS_JOURNAL" in text:
        raise ValueError("unexpected journal case in the first profile")
    for marker in markers:
        if lines.count(marker) != 1 or text.count(marker.split()[0]) != 1:
            raise ValueError("missing or duplicate lifecycle marker")
    first_lease_fault = LIFECYCLE[6]
    last_service_fault = markers[markers.index(first_lease_fault) - 1]
    if (sorted(markers, key=lines.index) != markers
            or not text.index(last_service_fault) < text.index("AIOS_RESULT ")
            <= text.rindex("AIOS_RESULT ") < text.index(first_lease_fault)):
        raise ValueError("out-of-order lifecycle trial")
    if ("Traceback (most recent" in text or "ResourceWarning" in text
            or text.count("Ran ") != 1 or text.count("test result:") != 1
            or not text.index(LIFECYCLE[-2]) < text.find("Ran ") < text.find("test result:")
            < text.index(LIFECYCLE[-1])
            or not re.search(rf"^Ran {app_count} tests in [0-9.]+s\s+OK$", text, re.M)
            or not re.search(rf"^test result: ok\. {rust_count} passed; 0 failed", text, re.M)):
        raise ValueError("incomplete or noisy guest tests")
    return rows


PERSISTENCE = (
    "AIOS_PERSIST_V1",
    "AIOS_JOURNAL_BEFORE zero_free no_change pending_empty",
    "AIOS_JOURNAL_ACTIVE zero_free prior_restored pending_preserved",
    "AIOS_JOURNAL_RETRY capacity_returned restart_denied",
    "AIOS_PERSIST_STOP chain_sealed disk_synced",
    "AIOS_REBOOT_REQUEST",
    "AIOS_PERSIST_V1",
    "AIOS_REBOOT new_boot fresh_run observe_only same_history",
    "AIOS_POWER_ARMED verified_lease frozen_actor hot_sqlite",
    "VMWARE_HARD_OFF",
    "AIOS_PERSIST_V1",
    "AIOS_POWER_RECOVERY new_boot audit_ok frames_ok rollback_ok observe_only",
    "AIOS_REENROLL fresh_leaf_no_write pending_preserved startup_denied",
    "AIOS_PERSIST_PASS",
    "AIOS_POWEROFF_REQUEST",
)


def persistence(text):
    """Validate only the sanitized record, including the host's cut observation."""
    if tuple(text.splitlines()) != PERSISTENCE:
        raise ValueError("missing, repeated, unexpected or out-of-order persistence evidence")
    return {"profile": "persistence-v1", "boots": 3, "hard_cuts": 1, "journal_faults": 2}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("serial", type=Path)
    profile = parser.add_mutually_exclusive_group()
    profile.add_argument("--lifecycle", action="store_true")
    profile.add_argument("--persistence", action="store_true")
    args = parser.parse_args()
    reader = persistence if args.persistence else lifecycle if args.lifecycle else extract
    print(json.dumps(reader(args.serial.read_text(errors="replace")), indent=2))
