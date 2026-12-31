"""One bounded request per connection in the installed observation profile."""
import json
import socket
import struct
from pathlib import Path

from . import storage

LEDGER = Path("/var/lib/aios-journal")
ENDPOINT = Path("/run/aios-submit/audit.sock")
LIMIT = 32768


def peer(sock):
    size = struct.calcsize("3i")
    _, uid, _ = struct.unpack("3i", sock.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, size))
    return uid


def request(operation, **fields):
    # Unix account lookup is only needed for the installed Linux transport.
    import pwd

    try:
        packet = storage.encode(dict(op=operation, **fields)).encode()
        if len(packet) > LIMIT:
            raise ValueError("request too large")
        with socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET) as client:
            client.settimeout(2)
            client.connect(str(ENDPOINT))
            if peer(client) != pwd.getpwnam("aios-audit").pw_uid:
                raise PermissionError("unexpected writer")
            if client.send(packet) != len(packet):
                raise OSError("short submission")
            data = client.recv(LIMIT + 1)
        if len(data) > LIMIT:
            raise ValueError("response too large")
        reply = json.loads(data)
        if set(reply) != {"ok"}:
            raise ValueError("unconfirmed audit")
        result = reply["ok"]
        if operation == "check" and type(result) is bool:
            return result
        if operation == "recent" and isinstance(result, list) and len(result) <= 30:
            return result
        if operation == "append" and type(result) is int and result > 0:
            return result
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as error:
        raise storage.AuditLockout("installed writer unavailable") from error
    raise storage.AuditLockout("invalid receipt")
