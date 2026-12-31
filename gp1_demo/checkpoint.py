"""Independent offline checkpoint protocol. One guest stream per host key."""
import base64
import os
import re
import secrets
import select
import time
from contextlib import closing
from pathlib import Path

from . import storage

KEY = Path("/etc/aios/witness.pub")
DEVICE = "/dev/ttyS1"
EMPTY = "0" * 64
PREFIX = b"gp1-head-v1 "
FRAME = re.compile(rb"gp1-head-v1 ([a-f0-9]{32}) (Q|A) (0|[1-9][0-9]{0,17}) ([a-f0-9]{64}) ([a-f0-9]{64})")


class Unavailable(RuntimeError):
    """No verifiable confirmation. Keep admission closed."""


class Conflict(RuntimeError):
    """Authenticated external history differs from the local claim."""


def signed_request(nonce, seq, digest, prior=None):
    packet = PREFIX + b" ".join(item.encode() for item in (
        nonce, "Q" if prior is None else "A", str(seq), digest or EMPTY, prior or EMPTY
    ))
    if not FRAME.fullmatch(packet):
        raise ValueError("invalid head")
    return packet


def exchange(packet):
    """A raw second serial port. One total deadline for partial reads and writes."""
    import termios
    import tty

    end = time.monotonic() + 1.4
    fd = os.open(DEVICE, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK | os.O_NOFOLLOW)
    try:
        tty.setraw(fd)
        attr = termios.tcgetattr(fd)
        attr[4] = attr[5] = termios.B115200
        termios.tcsetattr(fd, termios.TCSANOW, attr)
        termios.tcflush(fd, termios.TCIFLUSH)
        send = packet + b"\n"
        while send:
            if not select.select([], [fd], [], max(0, end - time.monotonic()))[1]:
                raise TimeoutError()
            send = send[os.write(fd, send):]
        data = bytearray()
        while len(data) <= 128 and time.monotonic() < end:
            if not select.select([fd], [], [], max(0, end - time.monotonic()))[0]:
                break
            block = os.read(fd, 129-len(data))
            if not block:
                break
            data.extend(block)
            if data.endswith(b"\n"):
                return bytes(data[:-1])
        raise TimeoutError("no receipt")
    finally:
        os.close(fd)


class Witness:
    def __init__(self, public, transport=exchange):
        self.public = public
        self.transport = transport

    @classmethod
    def installed(cls):
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

        return cls(Ed25519PublicKey.from_public_bytes(KEY.read_bytes()))

    def confirm(self, seq, digest, prior=None):
        from cryptography.exceptions import InvalidSignature

        packet = signed_request(secrets.token_hex(16), seq, digest, prior)
        try:
            answer = self.transport(packet)
            flag, signature = answer.split(b" ")
            self.public.verify(base64.b64decode(signature, validate=True), packet + b" " + flag)
        except (InvalidSignature, OSError, ValueError) as exc:
            raise Unavailable("witness unavailable or receipt invalid") from exc
        if flag == b"conflict":
            raise Conflict("external checkpoint disagrees")
        if flag != b"ok":
            raise Unavailable("checkpoint not acknowledged")


def head(home):
    with closing(storage.connect(home, "audit", readonly=True)) as db:
        row = db.execute("SELECT seq,hash FROM head WHERE singleton=1").fetchone()
        if not row:
            raise storage.AuditLockout("missing checkpoint")
        return row


def attest(home, witness, prior=None):
    seq, digest = head(home)
    try:
        witness.confirm(seq, digest, prior)
    except Conflict as exc:
        storage.lock_audit(home)
        raise storage.AuditLockout("independent checkpoint mismatch") from exc
    return seq
