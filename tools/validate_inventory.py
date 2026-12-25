"""Verify local dataset manifest entries without extracting or publishing data."""
import argparse
import hashlib
import json
from pathlib import Path


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate(manifest):
    root = manifest.resolve().parent
    entries = json.loads(manifest.read_text(encoding="utf-8"))["entries"]
    results = []
    for entry in entries:
        path = (root / entry["file"]).resolve()
        if not path.is_relative_to(root):
            raise ValueError("File outside manifest directory")
        actual = sha256(path) if path.is_file() else None
        results.append({"id": entry["id"], "hash_ok": actual == entry["sha256"],
                        "declared_state": entry.get("state", "unknown"),
                        "label_evidence": entry.get("label_evidence", "unverified")})
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    results = validate(args.manifest)
    print(json.dumps(results, indent=2))
    raise SystemExit(0 if results and all(r["hash_ok"] for r in results) else 1)
