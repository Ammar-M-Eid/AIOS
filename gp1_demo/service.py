"""Entry points for a local Linux workstation."""

import argparse
import fcntl
import json
import multiprocessing
import os
import signal
import sqlite3
import sys
from pathlib import Path

from . import runtime, storage, web
from .telemetry import capabilities


def arguments():
    parser = argparse.ArgumentParser(prog="python3 -m gp1_demo.service")
    parser.add_argument(
        "command",
        choices=["doctor", "run", "collect", "watch", "serve", "verify", "export"],
    )
    parser.add_argument("--home", type=Path, default=Path.home() / ".local/state/aios")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--pid", type=int, action="append", default=[])
    parser.add_argument("--limit", type=int, default=128)
    parser.add_argument("--keep", type=int, default=600)
    parser.add_argument("--mib", type=int, default=128)
    parser.add_argument("--interval", type=float, default=1)
    parser.add_argument("--count", type=int, default=0, help="0 runs continuously")
    parser.add_argument("--snapshot", type=Path)
    parser.add_argument("--enrollment")
    parser.add_argument("--proposal", type=Path)
    parser.add_argument(
        "--export", action="store_true", help="publish latest features.json atomically"
    )
    parser.add_argument(
        "--permit-dir",
        type=Path,
        help="group-readable lab permit directory, watch only",
    )
    parser.add_argument("--actuator", type=Path, help="opt-in lab socket, collect only")
    parser.add_argument("--external-watchdog", action="store_true",
                        help="installed observation-only runtime with separate health publisher")
    parser.add_argument("--external-dashboard", action="store_true",
                        help="publish the installed read-only view without starting HTTP")
    args = parser.parse_args()
    if args.external_dashboard and not args.external_watchdog:
        parser.error("--external-dashboard requires the installed observer profile")
    if args.external_watchdog and (args.command != "run" or args.home != Path("/var/lib/aios")
                                   or args.actuator or args.proposal or args.permit_dir):
        parser.error("external watchdog requires the installed observer profile")
    if not (
        1 <= args.limit <= 1024
        and 1 <= args.keep <= 100000
        and 4 <= args.mib <= 2048
        and 0.2 <= args.interval <= 3
        and args.count >= 0
        and all(x > 0 for x in args.pid)
        and 1 <= args.port <= 65535
    ):
        parser.error("invalid bounds, see runtime documentation")
    if bool(args.snapshot) != bool(args.enrollment):
        parser.error("pass both --snapshot and --enrollment")
    if args.permit_dir:
        if args.command != "watch" or not args.permit_dir.is_dir():
            parser.error("--permit-dir needs watch and an existing private directory")
        meta = args.permit_dir.stat()
        if meta.st_uid != os.geteuid() or meta.st_mode & 0o027:
            parser.error("permit directory must be owned and private to the lab group")
    if args.actuator and (
        args.command != "collect" or len(args.pid) != 1 or not args.proposal
    ):
        parser.error("lab actuator requires collect, one --pid and --proposal")
    return args


def stop(*_):
    raise KeyboardInterrupt


def main():
    try:
        execute()
    except (sqlite3.Error, OSError) as exc:
        if not runtime.storage_full(exc):
            raise
        print("AIOS_STORAGE_FULL collector unavailable; review storage capacity", file=sys.stderr)
        raise SystemExit(os.EX_TEMPFAIL) from None


def execute():
    if os.geteuid() == 0:
        raise SystemExit("Use an unprivileged Linux account")
    os.umask(0o077)
    args = arguments()
    if args.external_watchdog:
        import grp

        meta = args.home.lstat()
        if (not args.home.is_mount() or not args.home.is_dir() or args.home.is_symlink()
                or meta.st_uid != os.geteuid() or meta.st_mode & 0o7777 != 0o750
                or meta.st_gid != os.getegid() or grp.getgrgid(meta.st_gid).gr_name != "aios-input"):
            raise SystemExit("Incorrect installed observer state permissions")
        storage.EXTERNAL_HOME = args.home
        os.umask(0o027)
        os.environ["AIOS_EXTERNAL_WATCHDOG"] = "1"
    elif args.home.exists() and (args.home.is_symlink() or args.home.stat().st_uid != os.geteuid()
                               or args.home.stat().st_mode & 0o077):
        raise SystemExit("State directory must be private and owned by this account")
    if args.command == "doctor":
        print(json.dumps(capabilities(), indent=2))
        return
    if args.command == "verify":
        ok = storage.verify(args.home)
        print("verified" if ok else "invalid")
        sys.exit(0 if ok else 1)
    if args.command == "export":
        for frame in storage.window(args.home, args.keep):
            print(storage.encode(runtime.features(frame)))
        return
    if args.command == "serve":
        return web.serve(args.home, args.port)
    if args.command == "watch":
        return runtime.watchdog(args.home, args.permit_dir)
    args.home.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (args.home / "collector.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        storage.init(args.home)
        children = []
        try:
            if args.command == "run":
                ctx = multiprocessing.get_context("spawn")
                companions = []
                if not args.external_dashboard:
                    companions.append((web.serve, (args.home, args.port)))
                if not args.external_watchdog:
                    companions.append((runtime.watchdog, (args.home,)))
                for target, params in companions:
                    child = ctx.Process(target=target, args=params, daemon=True)
                    child.start()
                    children.append(child)
            signal.signal(signal.SIGTERM, stop)
            args.children = children
            runtime.collect(args, lock)
        except KeyboardInterrupt:
            pass
        finally:
            for child in children:
                child.terminate()
                child.join(timeout=2)



if __name__ == "__main__":
    main()
