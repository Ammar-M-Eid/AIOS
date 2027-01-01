"""Portable projection and Linux credential checks for the opt-in fixture."""
import os
import socket
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from gp1_demo import action_trace as trace, storage


class ActionTrace(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        storage.init(self.home)
        self.context = dict(incident_id="c"*32, run="a"*32, source_ns=123)

    def policy(self, kind, **extra):
        packet = storage.encode(dict(op="append", event=kind, details={**self.context, **extra})).encode()
        name, fields = trace.policy(self.home, packet)
        storage.audit(self.home, name, producer_uid=1001, **fields)

    def actor(self, stage, result, ticket="- - -", uid=1001):
        packet = f'action-v2 {stage} {uid} {"a"*32} 123 {result} {ticket}' + " 7 80 cpu 150 100"
        kind, fields = trace.actor(self.home, packet.encode())
        storage.audit(self.home, kind, producer_uid=1002, **fields)

    def requested(self):
        self.policy("decision", outcome="CANDIDATE", resource="cpu", value=150, pid=7, start_ticks=80)
        self.policy("lease_request")

    def test_sequence_rejects_splice_replay_and_out_of_order_success(self):
        with self.assertRaises(ValueError):
            self.actor("attempt", "begin")
        self.requested()
        for stage, outcome, uid in (("attempt", "begin", 9), ("verified", "readback", 1001),
                                    ("restored", "expired", 1001)):
            with self.assertRaises(ValueError):
                self.actor(stage, outcome, uid=uid)
        with self.assertRaises(ValueError):
            self.policy("lease_result", outcome="LEASED")
        for target in ("8 80 cpu 150 100", "7 90 cpu 150 100", "7 80 cpu 151 100"):
            with self.assertRaises(ValueError):
                trace.actor(self.home, f'action-v2 attempt 1001 {"a"*32} 123 begin - - - {target}'.encode())
        self.actor("attempt", "begin")
        with self.assertRaises(ValueError):
            self.actor("restored", "expired")
        self.actor("verified", "readback")
        self.policy("lease_result", outcome="LEASED")
        self.actor("restored", "fallback")
        with self.assertRaises(ValueError):
            self.actor("restored", "fallback")
        self.assertTrue(storage.verify(self.home))

    def test_operator_recovery_requires_same_case_action_and_two_reviewers(self):
        self.requested()
        self.actor("attempt", "begin")
        self.actor("verified", "readback")
        self.actor("review_denied", "restore", "case-1 - -")
        with self.assertRaises(ValueError):
            self.actor("review", "restore", "case-1 710 710")
        self.actor("review", "restore", "case-1 710 720")
        for stage, case in (("restore", "case-1 710 740"), ("confirm", "case-1 710 720"),
                            ("restore", "case-2 710 720")):
            with self.assertRaises(ValueError):
                self.actor("reconciled", stage, case)
        self.actor("reconciled", "restore", "case-1 710 720")
        self.assertEqual({r["details"]["incident_id"] for r in storage.events(self.home)}, {"c"*32})

    def test_peer_denial_ignores_client_content(self):
        frame = b"action-v2 peer_denied 222 - - - - - -"
        a, b = [trace.actor(self.home, frame)[1] for _ in range(2)]
        self.assertNotEqual(a["incident_id"], b["incident_id"])
        self.assertEqual(a["caller_uid"], 222)
        with self.assertRaises(ValueError):
            trace.actor(self.home, frame + b" injected")

    def test_failed_receipt_blocks_admission(self):
        with patch.dict(os.environ, AIOS_LAB_AUDIT="required"), patch(
                "gp1_demo.audit_ipc.request", side_effect=storage.AuditLockout()):
            with self.assertRaises(storage.AuditLockout):
                storage.audit(self.home, "lease_request", request="unused", **self.context)
        self.assertEqual(storage.events(self.home), [])

    def test_rejected_candidate_cannot_start_an_action(self):
        self.policy("decision", outcome="DENY", resource="cpu", value=150, pid=7, start_ticks=80)
        with self.assertRaises(ValueError):
            self.policy("lease_request")
        with self.assertRaises(ValueError):
            self.policy("decision", outcome="CANDIDATE", resource="cpu", value=150, pid=7, start_ticks=80)

    @unittest.skipUnless(sys.platform == "linux", "requires SO_PEERCRED")
    def test_peer_role_cannot_manufacture_privileged_evidence(self):
        from gp1_demo import audit_writer

        uid = os.getuid()
        for role in ("policy", "actor"):
            left, right = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
            with left, right, self.assertRaises(ValueError):
                left.send(b"action-v2 reconciled 0 - - - - - -")
                audit_writer.handle(self.home, right, uid+1, roles={uid: role})
        self.assertEqual([r["event"] for r in storage.events(self.home)], ["submission_denied"]*2)
