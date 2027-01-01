"""Check the public serial excerpt without requiring a VM in hosted CI."""
import json
from pathlib import Path
import unittest

from tools.vmware.installed_results import (
    ACTIONS, AUDIT, AUDIT_V2, INCIDENT, DASHBOARD, EXTENDED, INSTALLED, INSTALLED_POLICY, OPERATORS, POLICY, WATCH, replay,
)

from tools.vmware.results import LIFECYCLE, PERSISTENCE, extract, lifecycle, persistence

EVIDENCE = Path(__file__).resolve().parents[2] / "documentation/gp1-final"


class Evidence(unittest.TestCase):
    def test_action_trace_strict_profile(self):
        evidence = (EVIDENCE / "ACTION_TRACE_EVIDENCE.txt").read_text(encoding="ascii")
        self.assertEqual(replay(evidence, actions=True), "action-v1")
        for i in range(len(ACTIONS)):
            with self.assertRaises(ValueError):
                replay("\n".join(ACTIONS[:i] + ACTIONS[i+1:]), actions=True)
        for bad in (ACTIONS[::-1], ACTIONS*2, (*ACTIONS, "private"), INCIDENT):
            with self.assertRaises(ValueError):
                replay("\n".join(bad), actions=True)
        with self.assertRaises(ValueError):
            replay(evidence, audit=True, actions=True)
        self.assertNotEqual(AUDIT, AUDIT_V2)
        self.assertEqual(replay("\n".join(AUDIT_V2), audit=True), "audit-v2")


    def test_incident_needs_full_ordered_guest_and_host_evidence(self):
        public = (EVIDENCE / "INCIDENT_CHECKPOINT_EVIDENCE.txt").read_text(encoding="ascii")
        self.assertEqual(replay(public, incident=True), "incident-v1")
        for i in range(len(INCIDENT)):
            with self.assertRaises(ValueError):
                replay("\n".join(INCIDENT[:i] + INCIDENT[i + 1:]), incident=True)
        for bad in (INCIDENT[::-1], INCIDENT * 2, (*INCIDENT, "unexpected"), AUDIT):
            with self.assertRaises(ValueError):
                replay("\n".join(bad), incident=True)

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

    def test_audit_replay_requires_lockout_and_manual_review(self):
        public = (EVIDENCE / "AUDIT_ROLE_EVIDENCE.txt").read_text(encoding="ascii")
        self.assertEqual(replay(public, audit=True), "audit-v1")
        for i in range(len(AUDIT)):
            with self.assertRaises(ValueError):
                replay("\n".join(AUDIT[:i] + AUDIT[i + 1:]), audit=True)
        for bad in (AUDIT[::-1], AUDIT * 2, (*AUDIT, "private row"), DASHBOARD):
            with self.assertRaises(ValueError):
                replay("\n".join(bad), audit=True)
        with self.assertRaises(ValueError):
            replay(public, dashboard=True)

    def test_dashboard_requires_role_denials_faults_and_return(self):
        public = (EVIDENCE / "DASHBOARD_ROLE_EVIDENCE.txt").read_text(encoding="ascii")
        self.assertEqual(replay(public, dashboard=True), "dashboard-v1")
        for i in range(len(DASHBOARD)):
            with self.assertRaises(ValueError):
                replay("\n".join(DASHBOARD[:i] + DASHBOARD[i + 1:]), dashboard=True)
        for bad in (DASHBOARD[::-1], DASHBOARD * 2, (*DASHBOARD, "private row"), WATCH):
            with self.assertRaises(ValueError):
                replay("\n".join(bad), dashboard=True)
        with self.assertRaises(ValueError):
            replay(public, watch=True)

    def test_watch_requires_faults_and_new_boot(self):
        public = (EVIDENCE / "WATCH_EVIDENCE.txt").read_text(encoding="ascii")
        self.assertEqual(replay(public, watch=True), "watch-v1")
        for i in range(len(WATCH)):
            with self.assertRaises(ValueError):
                replay("\n".join(WATCH[:i] + WATCH[i + 1:]), watch=True)
        for bad in (WATCH[::-1], WATCH + WATCH, (*WATCH, "unexpected"), INSTALLED):
            with self.assertRaises(ValueError):
                replay("\n".join(bad), watch=True)
        with self.assertRaises(ValueError):
            replay(public)

    def test_installed_policy_cannot_replay_live_media_or_skip_revocation(self):
        rows = INSTALLED_POLICY
        public = (EVIDENCE / "INSTALLED_POLICY_EVIDENCE.txt").read_text(encoding="ascii")
        self.assertEqual(replay(public, installed_policy=True), "installed-policy-v1")
        for i in range(len(rows)):
            with self.assertRaises(ValueError):
                replay("\n".join(rows[:i] + rows[i + 1:]), installed_policy=True)
        for bad in (rows[::-1], rows + rows, (*rows, "private row"), POLICY, INSTALLED):
            with self.assertRaises(ValueError):
                replay("\n".join(bad), installed_policy=True)
        with self.assertRaises(ValueError):
            replay(public, policy=True)

    def test_policy_boot_and_peer_evidence(self):
        public = (EVIDENCE / "POLICY_EVIDENCE.txt").read_text(encoding="ascii")
        self.assertEqual(replay(public, policy=True), "policy-v1")
        for i in range(len(POLICY)):
            with self.assertRaises(ValueError):
                replay("\n".join(POLICY[:i] + POLICY[i + 1:]), policy=True)
        for bad in (POLICY[::-1], POLICY + POLICY, (*POLICY, "private row"), INSTALLED):
            with self.assertRaises(ValueError):
                replay("\n".join(bad), policy=True)
        with self.assertRaises(ValueError):
            replay(public)

    def test_installed_boot_and_operator_markers_are_complete(self):
        cases = (("INSTALLED_BOOT_EVIDENCE.txt", INSTALLED, "installed-v1"),
                 ("OPERATOR_EVIDENCE.txt", OPERATORS, "operators-v1"),
                 ("OPERATOR_EXTENDED_EVIDENCE.txt", EXTENDED, "operators-v2"))
        for name, rows, profile in cases:
            public = (EVIDENCE / name).read_text(encoding="ascii")
            operators = profile.startswith("operators")
            self.assertEqual(replay(public, operators=operators), profile)
            with self.assertRaises(ValueError):
                replay(public, operators=not operators)
            for i in range(len(rows)):
                with self.assertRaises(ValueError):
                    replay("\n".join(rows[:i] + rows[i + 1:]), operators=operators)
            for bad in (rows[::-1], rows + rows, (*rows, "private row")):
                with self.assertRaises(ValueError):
                    replay("\n".join(bad), operators=operators)

    def test_persistence_requires_host_cut_and_three_boot_order(self):
        transcript = (EVIDENCE / "PERSISTENCE_EVIDENCE.txt").read_text(encoding="utf8")
        self.assertEqual(
            persistence(transcript),
            {"profile": "persistence-v1", "boots": 3, "hard_cuts": 1, "journal_faults": 2},
        )
        for i in range(len(PERSISTENCE)):
            missing = list(PERSISTENCE)
            missing.pop(i)
            with self.assertRaises(ValueError):
                persistence("\n".join(missing))
        for invalid in (PERSISTENCE[::-1], PERSISTENCE * 2, (*PERSISTENCE, "private data")):
            with self.assertRaises(ValueError):
                persistence("\n".join(invalid))

    def test_lifecycle_requires_all_faults_and_clean_suites(self):
        published = (EVIDENCE / "LIFECYCLE_EVIDENCE.txt").read_text(encoding="utf8")
        self.assertEqual(len(lifecycle(published)), 6)
        ext4 = (EVIDENCE / "LIFECYCLE_EXT4_EVIDENCE.txt").read_text(encoding="utf8")
        self.assertEqual(len(lifecycle(ext4)), 6)
        new = ext4.replace("lifecycle-v2", "lifecycle-v3")
        with self.assertRaises(ValueError):
            lifecycle(new)
        self.assertEqual(lifecycle(new.replace("14 passed", "15 passed")), lifecycle(ext4))
        fifth = ext4.replace("lifecycle-v2", "lifecycle-v5").replace("14 passed", "18 passed")
        with self.assertRaises(ValueError):
            lifecycle(fifth)
        self.assertEqual(lifecycle(fifth.replace("56 tests", "57 tests")), lifecycle(ext4))
        seventh = fifth.replace("lifecycle-v5", "lifecycle-v7")
        with self.assertRaises(ValueError):
            lifecycle(seventh.replace("56 tests", "58 tests"))
        self.assertEqual(lifecycle(seventh.replace("56 tests", "61 tests")), lifecycle(ext4))
        eighth = seventh.replace("lifecycle-v7", "lifecycle-v8")
        self.assertEqual(lifecycle(eighth.replace("56 tests", "66 tests")), lifecycle(ext4))
        ninth = eighth.replace("lifecycle-v8", "lifecycle-v9")
        self.assertEqual(lifecycle(ninth.replace("56 tests", "72 tests")), lifecycle(ext4))
        with self.assertRaises(ValueError):
            lifecycle(ninth.replace("56 tests", "66 tests"))
        sixth = fifth.replace("lifecycle-v5", "lifecycle-v6")
        self.assertEqual(lifecycle(sixth.replace("56 tests", "58 tests")), lifecycle(ext4))
        with self.assertRaises(ValueError):
            lifecycle(sixth.replace("56 tests", "57 tests"))
        fourth = ext4.replace("lifecycle-v2", "lifecycle-v4")
        self.assertEqual(lifecycle(fourth.replace("14 passed", "17 passed")), lifecycle(ext4))
        with self.assertRaises(ValueError):
            lifecycle(fourth)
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
