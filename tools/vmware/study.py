"""Bounded, guest-only scheduling experiment. Invoked by the guarded smoke fixture."""

import hashlib
import json
import mmap
import os
import random
import signal
import sqlite3
import sys
import time
from pathlib import Path

from gp1_demo.pressure_gate import eligible

clock = time.monotonic_ns
MIB = 1 << 20
DEADLINE_STUDY = sys.platform == "linux" and "aios.deadlines" in Path("/proc/cmdline").read_text().split()
TAIL = sys.platform == "linux" and "aios.tail" in Path("/proc/cmdline").read_text().split()
DIRECT_PEER = sys.platform == "linux" and "aios.direct_peer" in Path("/proc/cmdline").read_text().split()
SPLIT_CHECKS = sys.platform == "linux" and "aios.split_checks" in Path("/proc/cmdline").read_text().split()
STARTUP = sys.platform == "linux" and "aios.startup" in Path("/proc/cmdline").read_text().split()
TILED = sys.platform == "linux" and "aios.tiled" in Path("/proc/cmdline").read_text().split()
PACED = next((v.partition("=")[2] for v in Path("/proc/cmdline").read_text().split()
              if v.startswith("aios.paced=")), "") if sys.platform == "linux" else ""


def runqueue_wait():
    """Linux per-thread run-queue wait. An unavailable clock stays unknown."""
    try:
        return int(Path("/proc/thread-self/schedstat").read_text().split()[1])
    except (OSError, IndexError, ValueError):
        return None


def pace_peer(start, completed):
    """Offer CPU 1 to the digest helper after each four completed copies."""
    if completed <= 0 or completed % 4:
        return 0
    remaining = start + 500_000_000 - clock()
    if remaining <= 0:
        return 0
    time.sleep(min(250_000, remaining) / 1e9)
    return 1


# Offline replay imports the order seed on workstations without procfs.
PEER_LANE = sys.platform == "linux" and "aios.peer_lane" in Path("/proc/cmdline").read_text().split()
STEP = 50_000_000
SEED = 2610493


class DigestLane:
    """One enrolled middle read outstanding, no work beyond the current request."""

    def __init__(self, compute, *, compact=False):
        # Charge imports, thread creation, and the first page faults to release 0.
        if compact:
            # The guest image uses CPython's native FIFO. No queue module bootstrap.
            from _queue import SimpleQueue
        else:
            from queue import SimpleQueue
        from threading import Thread

        self.requests = SimpleQueue()
        self.replies = SimpleQueue()
        self.thread = Thread(target=self._serve, args=(compute,), daemon=True)
        self.thread.start()

    def _serve(self, compute):
        while (slot := self.requests.get()) is not None:
            try:
                result = compute(slot)
            except Exception as exc:
                self.replies.put(exc)
                return
            self.replies.put(result)

    def begin(self, slot):
        self.requests.put(slot)

    def finish(self):
        result = self.replies.get(timeout=2)
        if isinstance(result, Exception):
            raise result
        return result

    def close(self):
        self.requests.put(None)
        self.thread.join(timeout=1)
        if self.thread.is_alive():
            raise RuntimeError("digest helper did not exit")


def worker(group, role, resource, pipe, commands, disk, uid, gid):
    # Run as the policy UID from exec, so procfs can supply sibling I/O rates.
    signal.alarm(80)
    if (
        os.getuid() != uid
        or os.getgid() != gid
        or os.getgroups()
        or commands.readline().strip() != "begin"
    ):
        raise RuntimeError("worker enrollment")
    if not (group / "cgroup.procs").read_text().strip() == str(os.getpid()):
        raise RuntimeError("unrecognized delegated leaf")
    if resource == "cpu":
        os.sched_setaffinity(0, {1})
    if PEER_LANE:
        if resource != "memory" or role not in ("front", "back"):
            raise RuntimeError("unexpected peer lane workload")
        # The same placement applies to observation, foreground relief and faults.
        os.sched_setaffinity(0, {1 if role == "back" else 0})
    size = 4096 if role == "front" else 65536
    buf = mmap.mmap(-1, size)
    data = bytes(256 * 1024)
    repeat = 3 if "aios.reclaim" in Path("/proc/cmdline").read_text().split() else 1
    if resource == "memory":
        resident = bytearray((32 if role == "front" else 96) * MIB)
        chunk = bytes(4 * MIB)
        destination = resident

    scratch = None
    record = None
    mappings = 0

    helper = None
    side = None
    side_costs = []

    def piece(work, slot):
        if len(work) == MIB // 2:
            # Hash the complete 4 MiB in order using one small workspace per lane.
            digest = hashlib.sha256()
            for offset in range(0, 4 * MIB, len(work)):
                pos = slot * 4 * MIB + offset
                if os.preadv(disk, [work], pos) != len(work):
                    raise OSError("short tiled read")
                digest.update(work)
            return digest.digest()
        if os.preadv(disk, [work], slot * len(work)) != len(work):
            raise OSError("short page-cache read")
        return hashlib.sha256(work).digest()

    def sibling(slot):
        if os.sched_getaffinity(0) != {1}:
            os.sched_setaffinity(0, {1})
        if os.sched_getaffinity(0) != {1}:
            raise RuntimeError("helper placement")
        initial = time.thread_time_ns()
        result = piece(side, slot)
        return result, time.thread_time_ns() - initial

    def job(i):
        nonlocal mappings
        if resource == "cpu":
            hashlib.pbkdf2_hmac(
                "sha256", data, b"lab", 22000 if role == "front" else 2500
            )
        elif resource == "memory":
            if role == "front":
                # Read and checksum a rotating 96 MiB file-cache working set.
                if helper is not None:
                    # The second slot is independent. Commit digests in disk order.
                    base_slot = i * 3
                    if reuse in (5, 6):
                        helper.begin((base_slot + 1) % 24)
                    else:
                        second = helper.submit(sibling, (base_slot + 1) % 24)
                    first = piece(scratch, base_slot % 24)
                    third = piece(scratch, (base_slot + 2) % 24)
                    middle, cost = helper.finish() if reuse in (5, 6) else second.result()
                    side_costs.append(cost)
                    for value in (first, middle, third):
                        record.update(value)
                    return
                for part in range(repeat):
                    slot = (i * repeat + part) % 24
                    if scratch is None:
                        mappings += 1
                        with mmap.mmap(-1, 4 * MIB) as work:
                            checksum(work, slot)
                    else:
                        checksum(scratch, slot)
            else:
                offset = (i % 24) * len(chunk)
                destination[offset : offset + len(chunk)] = chunk
        else:
            for j in range(8 if role == "front" else 1):
                offset = ((i * 17 + j * 19) % 4096) * 65536
                if os.preadv(disk, [buf], offset) != size:
                    raise IOError("short scratch read")

    def checksum(work, slot):
        digest = piece(work, slot)
        if record is not None:
            record.update(digest)

    print("ready", file=pipe, flush=True)
    for line in commands:
        start, duration, delay, reuse = map(int, line.split())
        paced = reuse == 7
        if paced and not (PACED in ("B", "R", "T") and TILED and STARTUP):
            raise RuntimeError("unenrolled peer pacing")
        pauses = 0
        direct = reuse in (3, 7)
        if direct and not (DIRECT_PEER and TAIL and role == "back"
                           and resource == "memory" and duration == 90 * STEP):
            raise RuntimeError("invalid peer opt-in")
        if reuse == 6 and not TILED:
            raise RuntimeError("tiled scratch requires enrolled experiment")
        if reuse in (5, 6) and not STARTUP:
            raise RuntimeError("unexpected startup worker")
        if reuse in (4, 5, 6) and not (SPLIT_CHECKS and DIRECT_PEER and TAIL):
            raise RuntimeError("unapproved helper")
        if reuse and not direct and not (DEADLINE_STUDY and resource == "memory" and role == "front"
                          and duration == 90 * STEP and repeat == 3 and not delay):
            raise RuntimeError("ineligible scratch lifetime")
        end = start + duration
        count = 0
        if role == "front":
            readings = []
            scored = DEADLINE_STUDY and duration == 90 * STEP
            record = hashlib.sha256() if scored else None
            mappings = 0
            cpu_times = []
            setup_ns = 0
            close_ns = 0
            queue_delta = None
            for due in range(start, end, STEP):
                wait = due - clock()
                if wait > 0:
                    time.sleep(wait / 1e9)
                issue = clock()
                if PACED and scored and count == 0:
                    queue_start = runqueue_wait()
                if delay:
                    time.sleep(0.035)
                active = clock()
                if TAIL and scored:
                    cpu_start = time.thread_time_ns()
                # Charge first touch to job zero. No speculative work before arrival.
                if reuse and scratch is None:
                    part_bytes = MIB // 2 if reuse == 6 else 4 * MIB
                    if reuse == 2:
                        # Keep the mapping local to this process. Charge any page
                        # faults and teardown inside the original release schedule.
                        scratch = mmap.mmap(-1, 4 * MIB, flags=mmap.MAP_PRIVATE)
                        scratch.madvise(mmap.MADV_HUGEPAGE)
                    else:
                        scratch = mmap.mmap(-1, part_bytes)
                    mappings += 1
                    if reuse in (4, 5, 6):
                        side = mmap.mmap(-1, part_bytes)
                        mappings += 1
                        if reuse in (5, 6):
                            helper = DigestLane(sibling, compact=reuse == 6)
                        else:
                            from concurrent.futures import ThreadPoolExecutor

                            helper = ThreadPoolExecutor(max_workers=1)
                    if STARTUP:
                        setup_ns = clock() - active
                job(count)
                if scratch is not None and due + STEP == end:
                    if helper is not None:
                        if STARTUP:
                            close_start = clock()
                        if reuse in (5, 6):
                            helper.close()
                        else:
                            helper.shutdown(wait=True)
                        helper = None
                        side.close()
                        side = None
                    scratch.close()
                    scratch = None
                    if STARTUP and reuse in (4, 5, 6):
                        close_ns = clock() - close_start
                if PACED and scored and count == 9:
                    queue_end = runqueue_wait()
                    if queue_start is not None and queue_end is not None and queue_end > queue_start:
                        queue_delta = queue_end - queue_start
                finish = clock()
                if TAIL and scored:
                    cpu_times.append(time.thread_time_ns() - cpu_start)
                readings.append([issue - start, finish - start, finish - active])
                count += 1
            if scored:
                print(record.hexdigest(), mappings, file=pipe, flush=True)
                if TAIL:
                    print(json.dumps(cpu_times), file=pipe, flush=True)
                    if SPLIT_CHECKS:
                        print(json.dumps(side_costs), file=pipe, flush=True)
                        side_costs.clear()
                        if STARTUP:
                            print(setup_ns, close_ns, file=pipe, flush=True)
            if PACED and scored:
                print(json.dumps(queue_delta), file=pipe, flush=True)
            print(json.dumps(readings), file=pipe, flush=True)
        else:
            verify = DIRECT_PEER and duration == 90 * STEP
            if verify:
                # All arms copy the same nonzero data. The histories wrote zeros.
                chunk = bytes([0x5A]) * (4 * MIB)
            time.sleep(max(0, start - clock()) / 1e9)
            if direct:
                destination = memoryview(resident)
            try:
                while clock() < end:
                    job(count)
                    count += 1
                    if paced:
                        pauses += pace_peer(start, count)
            finally:
                if direct:
                    destination.release()
                    destination = resident
            if verify:
                if count < 24 or resident.count(0x5A) != len(resident):
                    raise RuntimeError("incomplete background footprint")
                if PACED:
                    print(pauses, file=pipe, flush=True)
                print(count, int(direct), len(resident), count * len(chunk),
                      file=pipe, flush=True)
            else:
                print(count, file=pipe, flush=True)


def spawn(group, role, resource, disk, uid, gid, children):
    import subprocess

    if (
        group.parent
        != Path("/sys/fs/cgroup")
        / Path("/proc/self/cgroup")
        .read_text()
        .strip()
        .split("::")[1]
        .lstrip("/")
        .rsplit("/", 1)[0]
    ):
        raise RuntimeError("not a service leaf")
    # The child receives only inherited pipes and the read-only scratch descriptor.
    p = subprocess.Popen(
        [
            sys.executable,
            "-B",
            __file__,
            group,
            role,
            resource,
            str(disk),
            str(uid),
            str(gid),
        ],
        user=uid,
        group=gid,
        extra_groups=[],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        pass_fds=(disk,) if disk >= 0 else (),
        text=True,
    )
    children.append(p)
    (group / "cgroup.procs").write_text(str(p.pid))
    p.stdin.write("begin\n")
    p.stdin.flush()
    if p.stdout.readline().strip() != "ready":
        raise RuntimeError("worker startup")
    return p


def psi(group, resource):
    line = (group / (resource + ".pressure")).read_text().splitlines()[0]
    return int(line.split("total=")[1])


def now_stats(group):
    return {
        k: int(v)
        for k, v in map(str.split, (group / "cpu.stat").read_text().splitlines())
    }


def window(front, back, group, rival, resource, count, delay=False, reuse=False, direct=False):
    import math

    duration = count * STEP

    def high():
        return int(
            dict(
                line.split()
                for line in (group / "memory.events").read_text().splitlines()
            )["high"]
        )

    high_before = high()
    before = psi(group, resource)
    t = clock()
    prev = now_stats(group)
    start = t + 10_000_000
    for p in (front, back):
        if p:
            mode = int(reuse) if p is front else (7 if PACED and reuse == 6 and direct else 3 * int(direct))
            p.stdin.write(f"{start} {duration} {int(delay)} {mode}\n")
            p.stdin.flush()
    profile = {}
    if DEADLINE_STUDY and count == 90:
        proof, maps = front.stdout.readline().split()
        if int(maps) != (2 if reuse in (4, 5, 6) else 1 if reuse else 270):
            raise RuntimeError("wrong foreground allocation count")
        profile.update(checksum=proof, mappings=int(maps))
        if TAIL:
            profile["thread_ns"] = json.loads(front.stdout.readline())
            profile["workspace"] = int(reuse)
            if SPLIT_CHECKS:
                profile["sibling_ns"] = json.loads(front.stdout.readline())
                if len(profile["sibling_ns"]) != (90 if reuse in (4, 5, 6) else 0):
                    raise RuntimeError("checksum accounting error")
                if STARTUP:
                    setup, close = map(int, front.stdout.readline().split())
                    profile.update(startup_ns=setup, teardown_ns=close)
    if PACED and count == 90:
        profile["front_wait_ns"] = json.loads(front.stdout.readline())
    readings = json.loads(front.stdout.readline())
    if TAIL and count == 90:
        profile["timing_ns"] = readings
        profile["first_missed"] = sum(
            f - i * STEP > 25_000_000 for i, (_, f, _) in enumerate(readings[:30])
        )
    if DIRECT_PEER and count == 90:
        if PACED:
            profile["peer_pauses"] = int(back.stdout.readline())
        work, view, covered, copied = map(int, back.stdout.readline().split())
        if view != int(direct) or covered != 96 * MIB or copied != work * 4 * MIB:
            raise RuntimeError("peer accounting mismatch")
        profile.update(peer_view=view, verified_bytes=covered, copied_bytes=copied)
    else:
        work = int(back.stdout.readline()) if back else 0
    elapsed = clock() - t
    stalls = psi(group, resource) - before
    cpu = now_stats(group)["usage_usec"] - prev["usage_usec"]
    times = sorted(
        (finish - i * STEP) / 1e6 for i, (issue, finish, _) in enumerate(readings)
    )
    if len(times) != count or stalls < 0 or cpu < 0:
        raise RuntimeError("invalid counters")
    return dict(
        **profile,
        n=count,
        p50=round(times[math.ceil(0.50 * count) - 1], 3),
        p95=round(times[math.ceil(0.95 * count) - 1], 3),
        high_delta=high() - high_before,
        active_misses=sum(active > 25_000_000 for _, _, active in readings),
        early_p95=round(
            sorted((f - j * STEP) / 1e6 for j, (_, f, _) in enumerate(readings[:30]))[
                math.ceil(0.95 * min(count, 30)) - 1
            ],
            3,
        ),
        missed=sum(v > 25 for v in times),
        late=sum(v > 100 for v in times),
        queue_ms=round(
            max(a - i * STEP for i, (a, b, _) in enumerate(readings)) / 1e6, 3
        ),
        drained_ms=round(max(0, readings[-1][1] - duration) / 1e6, 3),
        jobs=work,
        psi=round(100000 * stalls / elapsed, 3),
        cpu=round(100000 * cpu / elapsed, 3),
    )


def compare(
    lab, resource, block, arm, fault=False, idle=False, delayed=False, ram_window=False
):
    tag = f"{resource}-{block}-{arm}"
    root, base = lab.root, lab.BASE
    fg, bg = [root / ("aios-lab-" + tag + x) for x in ("-fg", "-bg")]
    fg.mkdir()
    bg.mkdir()
    children = []
    fd = -1
    print("STUDY_START", tag, flush=True)

    def launch(uid, *cmd):
        import subprocess

        p = subprocess.Popen(
            cmd,
            user=uid,
            group=lab.GID,
            extra_groups=[],
            env=dict(os.environ, HOME=str(home)),
            stdin=subprocess.DEVNULL,
        )
        children.append(p)
        return p

    try:
        knob, value, low, high = {
            "cpu": ("cpu.weight", 150, 90, 160),
            "io": ("io.weight", 150, 90, 160),
            "memory": ("memory.high", 128 * MIB, 64 * MIB, 256 * MIB),
        }[resource]
        if ram_window:
            lab.require(resource == "memory" and arm in ("B", "D", "R", "T", "F"), "RAM scope")
            value = high = 160 * MIB
        device = "-"
        prop = fg / knob
        if resource == "io":
            device = Path("/sys/block/sda/dev").read_text().strip()
            lab.require(
                device == "8:0" and "enable=1" in (lab.CG / "io.cost.qos").read_text(),
                "IOCost required",
            )
            fd = os.open("/dev/sda", os.O_RDONLY | os.O_DIRECT)
            for leaf in (fg, bg):
                (leaf / knob).write_text(f"{device} 100\n")
        if resource == "memory":
            fd = os.open("/dev/sda", os.O_RDONLY)
            os.posix_fadvise(fd, 0, 96 * MIB, os.POSIX_FADV_DONTNEED)
            prop.write_text(str(64 * MIB))

        def read():
            if resource == "io":
                return next(
                    x.split()[1]
                    for x in prop.read_text().splitlines()
                    if x.split()[0] == device
                )
            return prop.read_text().strip()

        def fixed(v):
            prop.write_text((device + " " if resource == "io" else "") + str(v) + "\n")
            lab.require(read() == str(v), "fixed readback")

        original = read()
        front = spawn(fg, "front", resource, fd, lab.POLICY, lab.GID, children)
        back = (
            None
            if idle
            else spawn(bg, "back", resource, fd, lab.POLICY, lab.GID, children)
        )
        if arm in ("A", "B", "C", "D", "R", "T", "F", "solo", "delay"):
            home = lab.directory(base / tag, lab.POLICY, 0o700)
            permits = lab.directory(base / (tag + "-health"), lab.POLICY, 0o750)
            proposal = home / "proposal.json"
            permit = permits / "permit"
            features = home / "features.json"
            cmd = [sys.executable, "-B", "-m", "gp1_demo.service"]
            args = []
            if arm in ("A", "B", "C", "D", "R", "T", "F", "solo", "delay"):
                private = lab.directory(base / (tag + "-actor"), lab.ACT, 0o750)
                sock = private / "actuator.sock"
                ticks = (
                    Path(f"/proc/{front.pid}/stat")
                    .read_text()
                    .rsplit(")", 1)[1]
                    .split()[19]
                )
                os.chown(prop, lab.ACT, lab.GID)
                actor = launch(
                    lab.ACT,
                    "./aios-actuator",
                    "--lab-ram-window" if ram_window else "--lab",
                    private,
                    permit,
                    str(lab.POLICY),
                    fg,
                    str(front.pid),
                    ticks,
                    resource,
                    str(low),
                    str(high),
                    device,
                )
                lab.until(lambda: sock.exists() or actor.poll() is not None)
                lab.require(sock.exists(), "actor startup denied")
                args = ["--proposal", proposal, "--actuator", sock]
            observer = launch(
                lab.POLICY,
                *cmd,
                "collect",
                "--home",
                home,
                "--export",
                "--pid",
                str(front.pid),
                "--interval",
                "0.4",
                "--count",
                "80",
                *args,
            )
            lab.until(features.exists)
            monitor = launch(
                lab.POLICY, *cmd, "watch", "--home", home, "--permit-dir", permits
            )
            lab.until(permit.exists)

        def verify_workers():
            lab.require(
                os.sched_getaffinity(front.pid) == {0}
                and os.sched_getaffinity(back.pid) == {1},
                "worker placement drift",
            )

        if PEER_LANE:
            verify_workers()
            # Keep competing jobs off the per-arm instrumentation CPU.
            for child in (actor, observer, monitor):
                os.sched_setaffinity(child.pid, {0})
                lab.require(
                    os.sched_getaffinity(child.pid) == {0}, "instrument placement"
                )

        def run(n):
            return window(
                front, back, fg, bg, resource, n, delayed, n == 90 and reuse,
                DIRECT_PEER and n == 90 and (arm in ("T", "F") or STARTUP and arm == "R"),
            )

        def overhead():
            total = 0
            if arm in ("A", "B", "C", "D", "R", "T", "F", "solo", "delay"):
                for child in (observer, monitor):
                    stat = (
                        Path(f"/proc/{child.pid}/stat")
                        .read_text()
                        .rsplit(")", 1)[1]
                        .split()
                    )
                    total += int(stat[11]) + int(stat[12])
            return total

        reuse = False
        a, b = run(8), run(8)
        decision_start = clock()
        legacy = all(x["missed"] >= 2 and x["psi"] >= 1 for x in (a, b))
        gate = eligible(resource, [a, b], near_budget=TAIL and (
            arm == "T" or STARTUP and arm == "R"
        ))
        info = dict(
            resource=resource,
            block=block,
            arm=arm,
            prior=original,
            pre=[a, b],
            legacy=legacy,
            gate=gate,
            applied=False,
        )
        if arm == "C":
            fixed(value)
            info["applied"] = True
        if (arm in ("D", "R", "T") and gate) or (arm == "A" and legacy) or fault:
            sample = json.loads(features.read_bytes())
            req = {k: sample[k] for k in ("version", "run", "mono_ns")}
            req.update(
                resource=resource, value=value, pid=front.pid, start_ticks=int(ticks)
            )
            proposal.write_text(json.dumps(req))
            lab.until(lambda: read() == str(value), 4)
            seen = clock()
            info["applied"] = True
        info["setting"] = read()
        if fault:
            with sqlite3.connect(home / "audit.sqlite3") as db:
                lab.require(
                    db.execute("UPDATE events SET payload='{}' WHERE id=1").rowcount
                    == 1,
                    "audit",
                )
        if DEADLINE_STUDY and info["applied"]:
            if STARTUP and arm in ("T", "F"):
                reuse = 6 if TILED else 5
            elif SPLIT_CHECKS and (arm in ("T", "F") or STARTUP and arm == "R"):
                reuse = 4
            elif TAIL and not DIRECT_PEER and arm in ("T", "F"):
                reuse = 2
            elif arm in ("R", "T", "F"):
                reuse = 1
        if ram_window:
            info["decision_ms"] = round((clock() - decision_start) / 1e6, 2)
        tick = overhead()
        if ram_window and fault:
            # Waiting for all 90 responses before sampling would add the entire
            # 4.5 s window to the measured recovery. Poll while both jobs run.
            from concurrent.futures import ThreadPoolExecutor

            def recovery():
                lab.until(lambda: not permit.exists(), 1.7)
                revoked = clock()
                lab.until(
                    lambda: read() == original and not (private / "pending").exists(), 2
                )
                return revoked, clock()

            with ThreadPoolExecutor(max_workers=1) as pool:
                poll = pool.submit(recovery)
                info["work"] = run(90)
                revoked, recovered = poll.result()
            info["revoke_to_restore_ms"] = round((recovered - revoked) / 1e6, 2)
        else:
            info["work"] = run(90)
        info["service_cpu_ms"] = round(
            1000 * (overhead() - tick) / os.sysconf("SC_CLK_TCK"), 1
        )
        if PEER_LANE:
            verify_workers()
            lab.require(
                all(
                    os.sched_getaffinity(child.pid) == {0}
                    for child in (actor, observer, monitor)
                ),
                "instrument placement drift",
            )
            info["front_cpu"] = 0
            info["peer_cpu"] = 1
        if ram_window:
            info["end_setting"] = read()
            info["end_ms"] = round((clock() - decision_start) / 1e6, 2)
            lab.require(
                not info["applied"] or fault or info["end_setting"] == str(value),
                "lease lost during evaluation",
            )
            info["lease_ms"] = None
            if info["applied"]:
                lab.require(not fault or not permit.exists(), "watchdog late")
        info["peak_kib"] = int((fg / "memory.peak").read_text()) // 1024
        info["high_events"] = int(
            dict(
                line.split() for line in (fg / "memory.events").read_text().splitlines()
            )["high"]
        )
        if resource == "io":
            info["disk_ops"] = sum(
                int(pair.split("=")[1])
                for line in (fg / "io.stat").read_text().splitlines()
                if line.split()[0] == device
                for pair in line.split()
                if pair.startswith("rios=")
            )
            lab.require(info["disk_ops"] > 0, "missing direct IO")
        if arm == "C":
            fixed(original)
        if arm in ("A", "D", "R", "T", "F") and info["applied"]:
            lab.until(
                lambda: read() == original and not (private / "pending").exists(), 4
            )
            if ram_window:
                info["lease_ms"] = round(
                    ((recovered if fault else clock()) - seen) / 1e6, 2
                )
                lab.require(
                    info["lease_ms"] < (2000 if fault else 7000), "late restore"
                )
            log = (private / "leases.log").read_text()
            lab.require(
                "VERIFIED " in log
                and "RESTORED " in log
                and ("completed=false" if fault else "completed=true") in log,
                "lease failure",
            )
            lab.require(not fault or not permit.exists(), "permit still present")
        info["restored"] = read()
        lab.require(info["restored"] == original and front.poll() is None, "rollback")
        if arm in ("A", "B", "C", "D", "R", "T", "F", "solo", "delay"):
            lab.require(
                observer.poll() is None and monitor.poll() is None, "monitor stopped"
            )
        info["oom"] = int(
            dict(
                line.split() for line in (fg / "memory.events").read_text().splitlines()
            )["oom"]
        )
        lab.require(not info["oom"], "unexpected OOM")
        print("AIOS_MATCH", json.dumps(info, separators=(",", ":")), flush=True)
    finally:
        for child in reversed(children):
            if child.poll() is None:
                child.terminate()
            child.wait(timeout=5)
        if fd >= 0:
            os.close(fd)
        fg.rmdir()
        bg.rmdir()


def suite(lab):
    lab.require(
        os.cpu_count() == 2
        and Path("/sys/block/sda/size").read_text().strip() == "1048576",
        "unexpected guest sizing",
    )
    print(
        "STUDY_ENV",
        os.cpu_count(),
        Path("/sys/block/sda/queue/scheduler").read_text().strip(),
        Path("/proc/meminfo").read_text().splitlines()[:2],
    )
    import uuid

    boot = uuid.UUID(Path("/proc/sys/kernel/random/boot_id").read_text().strip())
    seed = SEED ^ (boot.int & 0x7FFFFFFF)
    print("AIOS_MATCHED", seed, flush=True)
    rng = random.Random(seed)
    errors = []
    resources = rng.sample(["cpu", "memory", "io"], 3)
    if "aios.reclaim" in Path("/proc/cmdline").read_text().split():
        print("AIOS_RECLAIM_CHECK", flush=True)
        resources = ["memory"]
    ram_window = "aios.ram_window" in Path("/proc/cmdline").read_text().split()
    if PEER_LANE:
        lab.require(ram_window, "missing RAM profile")
        print("AIOS_PEER_LANE", flush=True)
    if "aios.reserve_peer" in Path("/proc/cmdline").read_text().split():
        # Enrollment belongs to the guest operator. Never alter host placement.
        lab.require(PEER_LANE, "reservation requires distinct worker masks")
        sys_cpu = Path("/sys/devices/system/cpu")
        isolated = (sys_cpu / "isolated").read_text().strip()
        quiet = (sys_cpu / "nohz_full").read_text().strip()
        lab.require(isolated == "1" and quiet == "1", "kernel reservation incomplete")
        print("AIOS_PEER_RESERVE isolated=1 nohz_full=1", flush=True)
    if ram_window:
        lab.require(resources == ["memory"], "window requires reclaim")
        if DEADLINE_STUDY:
            lab.require("aios.reserve_peer" in Path("/proc/cmdline").read_text().split(), "reservation required")
            print("AIOS_DEADLINE_BURST", flush=True)
        if TAIL:
            lab.require(DEADLINE_STUDY, "tail mode requires deadline study")
            print("AIOS_TAIL_CHECK", flush=True)
        if DIRECT_PEER:
            lab.require(TAIL, "direct peer requires tail profile")
            print("AIOS_DIRECT_PEER", flush=True)
        if SPLIT_CHECKS:
            lab.require(DIRECT_PEER, "shared checksum requires verified copies")
            print("AIOS_SPLIT_CHECKS", flush=True)
        if STARTUP:
            lab.require(SPLIT_CHECKS, "startup requires split profile")
            print("AIOS_STARTUP_CHECK", flush=True)
        if TILED:
            lab.require(STARTUP, "tiled checks require startup clocks")
            print("AIOS_TILED_CHECK", flush=True)
        if PACED:
            lab.require(TILED and PACED in ("B", "R", "T"), "invalid paced profile")
            print("AIOS_PACED", PACED, flush=True)
        print("AIOS_RAM_WINDOW", flush=True)
        # Avoid measuring system bring-up in the first randomized arm.
        time.sleep(60)
    for resource in resources:
        plans = [] if ram_window else [(0, "solo"), (0, "delay")]
        for block in range(1, 4):
            if PACED:
                first = ("BRT".index(PACED) + block - 1) % 3
                plans.extend((block, "BRT"[(first + j) % 3]) for j in range(3))
                continue
            plans.extend(
                (block, arm)
                for arm in (
                    rng.sample("BRT", 3) if TAIL else rng.sample("BDR", 3) if DEADLINE_STUDY else rng.sample("BD", 2) if ram_window else rng.sample("ABCD", 4)
                )
            )
        plans.append((0, "F"))
        for block, arm in plans:
            try:
                compare(
                    lab,
                    resource,
                    block,
                    arm,
                    arm == "F",
                    arm == "solo",
                    arm == "delay",
                    ram_window,
                )
            except Exception:
                import traceback

                traceback.print_exc()
                errors.append([resource, block, arm])
                break
    lab.require(not errors, str(errors))
    print("AIOS_MATCH_PASS", flush=True)


if __name__ == "__main__":
    if (
        "aios.study" not in Path("/proc/cmdline").read_text().split()
        or os.getuid() != 61001
    ):
        sys.exit("isolated guest only")
    worker(
        Path(sys.argv[1]),
        sys.argv[2],
        sys.argv[3],
        os.fdopen(1, "w"),
        sys.stdin,
        int(sys.argv[4]),
        int(sys.argv[5]),
        int(sys.argv[6]),
    )
