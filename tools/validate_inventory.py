"""Verify local dataset manifest entries without extracting or publishing data."""
import argparse
import csv
import io
import zipfile
import hashlib
import json
from pathlib import Path


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inspect_trial(path, trial):
    """Stream the collector CSV after the caller has checked the archive digest."""
    with zipfile.ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise ValueError("Corrupt ZIP member")
        labels = json.loads(archive.read("labels.json"))
        if any(labels[key] != trial[key] for key in ("resource", "condition", "status")):
            raise ValueError("Trial metadata disagrees with manifest")
        files = [name for name in archive.namelist() if name.endswith(".csv")]
        if len(files) != 1:
            raise ValueError("Expected one telemetry CSV")
        with archive.open(files[0]) as stream:
            reader = csv.reader(io.TextIOWrapper(stream, encoding="utf-8-sig"))
            header = next(reader, [])
            if len(header) != len(set(header)) or "monotonic_timestamp_ns" not in header:
                raise ValueError("Invalid telemetry header")
            column = header.index("monotonic_timestamp_ns")
            previous = None
            count = gaps = 0
            for row in reader:
                if len(row) != len(header):
                    raise ValueError("Inconsistent row width")
                current = int(row[column])
                if previous is not None:
                    if current <= previous:
                        raise ValueError("Non-increasing sample time")
                    if current - previous > 1_500_000_000:
                        gaps += 1
                previous = current
                count += 1
        if not count or labels.get("quality", {}).get("rows", count) != count:
            raise ValueError("Missing or inconsistent samples")
        return {"rows": count, "columns": len(header), "gaps_over_1_5_s": gaps}


def validate(manifest, *, inspect=False):
    root = manifest.resolve().parent
    data = json.loads(manifest.read_text(encoding="utf-8"))
    if "trials" in data:
        if data.get("schema") != 1 or "entries" in data:
            raise ValueError("Unsupported or ambiguous trial manifest")
        entries = [
            {"id": f"trial-{i}", "file": trial["archive"],
             "sha256": trial["sha256"], "state": trial["status"]}
            for i, trial in enumerate(data["trials"], 1)
        ]
    else:
        entries = data["entries"]
    results = []
    for index, entry in enumerate(entries):
        path = (root / entry["file"]).resolve()
        if not path.is_relative_to(root):
            raise ValueError("File outside manifest directory")
        actual = sha256(path) if path.is_file() else None
        results.append({"id": entry["id"], "hash_ok": actual is not None and actual == entry["sha256"],
                        "declared_state": entry.get("state", "unknown"),
                        "label_evidence": entry.get("label_evidence", "unverified")})
        if inspect and "trials" in data and results[-1]["hash_ok"]:
            results[-1].update(inspect_trial(path, data["trials"][index]))
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--inspect", action="store_true", help="Check trusted collector ZIP contents")
    args = parser.parse_args()
    results = validate(args.manifest, inspect=args.inspect)
    print(json.dumps(results, indent=2))
    raise SystemExit(0 if results and all(r["hash_ok"] for r in results) else 1)
