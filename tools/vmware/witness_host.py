"""Windows lab witness. Run as the independent host operator outside VMware."""
import argparse
import base64
from contextlib import closing
import sqlite3
from pathlib import Path

from gp1_demo.checkpoint import EMPTY, FRAME


def provision(folder):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import Encoding, NoEncryption, PrivateFormat, PublicFormat

    folder.mkdir(mode=0o700)
    key = Ed25519PrivateKey.generate()
    (folder / "signing.key").write_bytes(
        key.private_bytes(Encoding.Raw, PrivateFormat.Raw, NoEncryption()))
    (folder / "witness.pub").write_bytes(
        key.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw))
    with closing(sqlite3.connect(folder / "witness.db")) as db, db:
        db.execute("CREATE TABLE checkpoints(seq INTEGER PRIMARY KEY, digest TEXT NOT NULL)")
        db.execute("INSERT INTO checkpoints VALUES(0,?)", (EMPTY,))


def answer(db, key, packet):
    match = FRAME.fullmatch(packet)
    if not match:
        raise ValueError("bad checkpoint packet")
    _, kind, raw, target, parent = match.groups()
    seq, digest, previous = int(raw), target.decode(), parent.decode()
    with db:
        db.execute("BEGIN IMMEDIATE")
        last = db.execute("SELECT seq,digest FROM checkpoints ORDER BY seq DESC LIMIT 1").fetchone()
        if not last:
            raise RuntimeError("missing independent history")
        if kind == b"A" and seq == last[0]+1 and previous == last[1] and digest != EMPTY:
            db.execute("INSERT INTO checkpoints VALUES(?,?)", (seq, digest))
            last = seq, digest
        flag = b"ok" if last == (seq, digest) else b"conflict"
    return flag + b" " + base64.b64encode(key.sign(packet + b" " + flag))


def listen(folder, channel):
    import re
    import win32pipe
    import win32file
    import pywintypes
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    if not re.fullmatch("gp1-witness-[0-9a-f]{24}", channel):
        raise ValueError("wrong lab pipe")
    key = Ed25519PrivateKey.from_private_bytes((folder / "signing.key").read_bytes())
    db = sqlite3.connect((folder / "witness.db").resolve().as_uri()+"?mode=rw", uri=True)
    db.execute("PRAGMA synchronous=FULL")
    print("witness ready", flush=True)
    while not (folder / "stop").exists():
        pipe = win32pipe.CreateNamedPipe(
            chr(92)*2 + "." + chr(92) + "pipe" + chr(92) + channel,
            win32pipe.PIPE_ACCESS_DUPLEX | 0x00080000,
            win32pipe.PIPE_TYPE_BYTE | win32pipe.PIPE_READMODE_BYTE | 8,
            1, 4096, 4096, 500, None)
        try:
            try:
                win32pipe.ConnectNamedPipe(pipe, None)
            except pywintypes.error as error:
                if error.winerror != 535:
                    raise
            print("attached", flush=True)
            buf = bytearray()
            while True:
                _, chunk = win32file.ReadFile(pipe, 512)
                if not chunk:
                    break
                for byte in chunk:
                    if byte != 10:
                        if len(buf) <= 256:
                            buf.append(byte)
                        continue
                    packet = bytes(buf)
                    buf.clear()
                    if not FRAME.fullmatch(packet):
                        print("invalid packet", flush=True)
                        continue
                    if (folder / "paused").exists():
                        print("witness paused", flush=True)
                        continue
                    receipt = answer(db, key, packet)
                    print(receipt.split()[0].decode(), flush=True)
                    win32file.WriteFile(pipe, receipt + bytes([10]))
        except pywintypes.error as error:
            if error.winerror not in (109, 232, 233, 536):
                raise
        finally:
            win32file.CloseHandle(pipe)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--channel")
    args = parser.parse_args()
    if args.channel:
        listen(args.folder, args.channel)
    else:
        provision(args.folder)


if __name__ == "__main__":
    main()
