"""Portable checks for installed incident records and external admission."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from gp1_demo import checkpoint, incident, storage


class Correlation(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        storage.init(self.home)
        self.run = "1" * 32
        self.episode = incident.Episode(self.run)

    def sample(self, n, health="ready", state="disabled"):
        frame = dict(run=self.run, mode="OBSERVE_ONLY", mono_ns=n, diagnostic=dict(state=state))
        self.episode.update(self.home, frame, health)
        return frame.get("incident")

    def test_faults_are_grouped_and_do_not_reuse_finished_ids(self):
        self.assertIsNone(self.sample(1, "watchdog_missing"))
        self.sample(2)
        first = self.sample(3, "watchdog_missing")
        self.assertEqual(first, self.sample(4, "watchdog_missing"))
        last = self.sample(5)
        self.assertEqual(first["incident_id"], last["incident_id"])
        rows = list(reversed(storage.events(self.home)))
        self.assertEqual([r["details"]["stage"] for r in rows], list(incident.STEPS))
        self.assertEqual([r["audit_seq"] for r in rows], [1, 2, 3, 4])
        self.assertNotEqual(first["incident_id"], self.sample(6, "watchdog_missing")["incident_id"])

    def test_unknown_diagnostic_cannot_clear_observed_cycle(self):
        self.sample(1, state="observed_cycle")
        self.assertEqual(self.sample(2, state="unknown")["stage"], "fallback")
        self.assertEqual(self.sample(3, state="no_observed_cycle")["stage"], "recovered")

    def test_writer_denies_spliced_or_repeated_transitions(self):
        self.sample(1)
        record = self.sample(2, "watchdog_missing")
        del record["audit_seq"]
        for change in ({"stage": "detected"}, {"stage": "recovered", "run": "2"*32},
                       {"stage": "recovered", "source_ns": "1"}, {"stage": "recovered", "reason": "stale"}):
            with self.assertRaises(ValueError):
                incident.check_transition(self.home, dict(record, **change))
        incident.check_transition(self.home, dict(record, stage="recovered", source_ns="3"))

    def test_no_cross_run_or_control_mode_evidence(self):
        for changes in ({"mode": "LAB"}, {"run": "2" * 32}):
            frame = dict(run=self.run, mode="OBSERVE_ONLY", mono_ns=8, diagnostic=dict(state="disabled"))
            frame.update(changes)
            with self.assertRaises(ValueError):
                self.episode.update(self.home, frame, "stale")
        self.assertEqual(storage.events(self.home), [])

    def test_timeout_and_authenticated_conflict_have_different_review_rules(self):
        host = Mock()
        host.confirm.side_effect = checkpoint.Unavailable()
        with self.assertRaises(checkpoint.Unavailable):
            checkpoint.attest(self.home, host)
        self.assertTrue(storage.verify(self.home))
        host.confirm.side_effect = checkpoint.Conflict()
        with self.assertRaises(storage.AuditLockout):
            checkpoint.attest(self.home, host)
        self.assertFalse(storage.verify(self.home))
