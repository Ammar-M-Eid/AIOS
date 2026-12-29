"""Check the public serial excerpt without requiring a VM in hosted CI."""
import json
from pathlib import Path
import unittest

from tools.vmware.results import LIFECYCLE, extract, lifecycle

EVIDENCE = Path(__file__).resolve().parents[2] / "documentation/gp1-final"


class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.log = (EVIDENCE / "TEST_OUTPUT.txt").read_text(encoding="utf8")
        cls.rows = json.loads((EVIDENCE / "VM_RESULTS.json").read_text(encoding="utf8"))

    def test_published_rows(self):
        self.assertEqual(extract(self.log), self.rows)

    def test_missing_and_duplicate(self):
        for text in (self.log.replace("AIOS_LAB_PASS", ""), self.log * 2,
                     self.log.replace("AIOS_RESULT ", "", 1)):
            with self.assertRaises(ValueError):
                extract(text)

    def test_bad_measurements(self):
        for key, value in [("device", "private"), ("restored", "150"),
                           ("journal_clear", False), ("observed_ms", -1)]:
            lines = self.log.splitlines()
            i = next(i for i, line in enumerate(lines) if line.startswith("AIOS_RESULT "))
            lines[i] = "AIOS_RESULT " + json.dumps(dict(self.rows[0], **{key: value}))
            with self.assertRaises(ValueError):
                extract("\n".join(lines))

    def test_lifecycle_requires_all_faults_and_clean_suites(self):
        published = (EVIDENCE / "LIFECYCLE_EVIDENCE.txt").read_text(encoding="utf8")
        self.assertEqual(len(lifecycle(published)), 6)
        ext4 = (EVIDENCE / "LIFECYCLE_EXT4_EVIDENCE.txt").read_text(encoding="utf8")
        self.assertEqual(len(lifecycle(ext4)), 6)
        with self.assertRaises(ValueError):
            lifecycle(ext4.replace("writer_killed", "writer_aborted"))
        # Build a synthetic new-profile run around the frozen control fixtures.
        rows = ["AIOS_RESULT " + json.dumps(row) for row in self.rows]
        lines = [*LIFECYCLE[:2], 'VERSION_ID="26.10"', *LIFECYCLE[2:6], *rows,
                 *LIFECYCLE[6:-1], "Ran 56 tests in 12.5s", "", "OK",
                 "test result: ok. 14 passed; 0 failed", LIFECYCLE[-1]]
        valid = "\n".join(lines)
        self.assertEqual(lifecycle(valid), self.rows)
        v2 = valid.replace("lifecycle-v1", "lifecycle-v2")
        for invalid in (v2, valid.replace(LIFECYCLE[4], ""), valid + "\n" + LIFECYCLE[7],
                        valid.replace("56 tests", "55 tests"), "Traceback (most recent" + valid,
                        valid.replace(LIFECYCLE[2], "swap").replace(LIFECYCLE[3], LIFECYCLE[2])
                             .replace("swap", LIFECYCLE[3])):
            with self.assertRaises(ValueError):
                lifecycle(invalid)
