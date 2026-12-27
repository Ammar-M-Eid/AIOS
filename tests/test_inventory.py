import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from tools.validate_inventory import validate


class InventoryTests(unittest.TestCase):
    def test_hash_and_path_guard(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "data").write_bytes(b"fixture")
            manifest = root / "manifest.json"
            entry = {"id": "fixture", "file": "data",
                     "sha256": hashlib.sha256(b"fixture").hexdigest()}
            manifest.write_text(json.dumps({"entries": [entry]}))
            self.assertTrue(validate(manifest)[0]["hash_ok"])
            (root / "data").write_bytes(b"changed")
            self.assertFalse(validate(manifest)[0]["hash_ok"])
            entry["file"] = "../outside"
            manifest.write_text(json.dumps({"entries": [entry]}))
            with self.assertRaises(ValueError):
                validate(manifest)

    def test_collector_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "sample.zip").write_bytes(b"fixture")
            manifest = root / "manifest.json"
            trial = {"archive": "sample.zip", "status": "incomplete",
                     "sha256": hashlib.sha256(b"fixture").hexdigest()}
            data = {"schema": 1, "trials": [trial]}
            manifest.write_text(json.dumps(data))
            self.assertEqual(validate(manifest), [
                {"id": "trial-1", "hash_ok": True, "declared_state": "incomplete",
                 "label_evidence": "unverified"}])
            trial["archive"] = "../outside"
            manifest.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                validate(manifest)

    def test_trial_inspection_requires_hash_and_ordered_samples(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            manifest = root / "manifest.json"
            archive = root / "fixture.zip"
            trial = {"resource": "cpu", "condition": "control",
                     "status": "complete", "archive": archive.name}
            for second in (2000000000, 1):
                with zipfile.ZipFile(archive, "w") as z:
                    z.writestr("labels.json", json.dumps(trial))
                    z.writestr("values.csv", f"monotonic_timestamp_ns,x\n1,0\n{second},1\n")
                trial["sha256"] = hashlib.sha256(archive.read_bytes()).hexdigest()
                manifest.write_text(json.dumps({"schema": 1, "trials": [trial]}))
                if second == 1:
                    with self.assertRaises(ValueError):
                        validate(manifest, inspect=True)
                else:
                    row = validate(manifest, inspect=True)[0]
                    self.assertEqual((row["rows"], row["gaps_over_1_5_s"]), (2, 1))
            archive.write_bytes(b"changed")
            self.assertFalse(validate(manifest, inspect=True)[0]["hash_ok"])

    def test_missing_archive_with_null_digest_is_never_verified(self):
        with tempfile.TemporaryDirectory() as folder:
            manifest = Path(folder) / "manifest.json"
            trial = dict(archive="missing.zip", sha256=None, status="complete")
            manifest.write_text(json.dumps({"schema": 1, "trials": [trial]}))
            self.assertFalse(validate(manifest)[0]["hash_ok"])
