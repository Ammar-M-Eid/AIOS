"""Signed receipts with the real guest and host implementations, without VMware."""
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from gp1_demo import checkpoint, storage
from tools.vmware.witness_host import answer, provision


class Receipts(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.authority = self.root / "authority"
        provision(self.authority)
        self.key = Ed25519PrivateKey.from_private_bytes((self.authority / "signing.key").read_bytes())
        storage.init(self.root)
        self.host = checkpoint.Witness(self.key.public_key(), self.send)

    def send(self, packet):
        with closing(sqlite3.connect(self.authority / "witness.db")) as db:
            return answer(db, self.key, packet)

    def test_only_a_contiguous_successor_can_advance_the_host(self):
        self.host.confirm(1, "a" * 64, "")
        self.host.confirm(1, "a" * 64)
        for args in ((0, ""), (1, "b" * 64), (2, "b" * 64, "c" * 64), (3, "b" * 64, "a" * 64)):
            with self.assertRaises(checkpoint.Conflict):
                self.host.confirm(*args)
        self.host.confirm(2, "b" * 64, "a" * 64)

    def test_old_receipt_or_other_key_does_not_authorize_a_new_request(self):
        seen = []
        self.host.transport = lambda packet: seen.append(self.send(packet)) or seen[0]
        checkpoint.attest(self.root, self.host)
        with self.assertRaises(checkpoint.Unavailable):
            checkpoint.attest(self.root, self.host)
        self.host = checkpoint.Witness(Ed25519PrivateKey.generate().public_key(), self.send)
        with self.assertRaises(checkpoint.Unavailable):
            checkpoint.attest(self.root, self.host)
        self.assertTrue(storage.verify(self.root))

    def test_receipt_lost_after_host_commit_allows_exact_restart(self):
        storage.audit(self.root, "start")

        def drop(packet):
            self.send(packet)
            raise TimeoutError()

        self.host.transport = drop
        with self.assertRaises(checkpoint.Unavailable):
            checkpoint.attest(self.root, self.host, "")
        self.host.transport = self.send
        self.assertEqual(checkpoint.attest(self.root, self.host), 1)

    def test_local_only_commit_cannot_self_authorize_after_restart(self):
        storage.audit(self.root, "start")
        with self.assertRaises(storage.AuditLockout):
            checkpoint.attest(self.root, self.host)
        self.assertFalse(storage.verify(self.root))

    def test_same_length_replacement_even_if_valid_is_latched(self):
        other = self.root / "second"
        storage.init(other)
        storage.audit(other, "stop")
        storage.audit(self.root, "start")
        checkpoint.attest(self.root, self.host, "")
        self.assertTrue(storage.verify(other))
        with self.assertRaises(storage.AuditLockout):
            checkpoint.attest(other, self.host)
        self.assertFalse(storage.verify(other))
