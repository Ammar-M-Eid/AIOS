import hashlib
import json
import tempfile
import unittest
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
