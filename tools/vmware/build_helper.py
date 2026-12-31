"""Build an auxiliary BIOS CD using extracted files from the same Ubuntu ISO.
Only for a disposable, VMware live guest. Requires Python 3.14 and xorriso.
"""

import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

from compression import zstd


def order(initrd):
    # Preserve the distribution's existing init-bottom hook order.
    buf = initrd.read_bytes()
    cursor = 0
    while cursor < len(buf):
        if buf[cursor : cursor + 4] == bytes.fromhex("28b52ffd"):
            buf = zstd.decompress(buf[cursor:])
            cursor = 0
        if buf[cursor : cursor + 6] != b"070701":
            raise ValueError("Unsupported initramfs format")
        size = int(buf[cursor + 54 : cursor + 62], 16)
        n = int(buf[cursor + 94 : cursor + 102], 16)
        name = buf[cursor + 110 : cursor + 109 + n]
        cursor = (cursor + 110 + n + 3) & ~3
        if name == b"scripts/init-bottom/ORDER":
            return buf[cursor : cursor + size]
        cursor = (cursor + size + 3) & ~3
        if name == b"TRAILER!!!":
            while cursor < len(buf) and buf[cursor] == 0:
                cursor += 1
    raise ValueError("No init-bottom hooks found")


def archive(entries):
    data = bytearray()
    for ino, (name, (mode, body)) in enumerate(entries.items(), 1):
        header = [ino, mode, 0, 0, 1, 0, len(body), 0, 0, 0, 0, len(name) + 1, 0]
        data.extend(
            ("070701" + "".join(f"{v:08x}" for v in header) + name).encode() + b"\0"
        )
        data.extend(b"\0" * (-len(data) % 4))
        data.extend(body)
        data.extend(b"\0" * (-len(data) % 4))
    data.extend(b"\0" * (-len(data) % 512))
    return data


def build(src, output, rust_tests, release, stage, study=False, reclaim=False, ram_window=False, peer_lane=False, reserve_peer=False, deadlines=False, tail=False, direct_peer=False, split_checks=False, startup=False, tiled=False, paced=None, persistence=False, operators=False, policy=False):
    if output.exists():
        raise FileExistsError(output)
    grub = stage / "boot/grub"
    shutil.copytree(src / "grub", grub)
    grub.chmod(0o755)
    (grub / "grub.cfg").unlink()
    config = """set timeout=0
menuentry "AIOS lab (no installation)" {
    linux /kernel boot=casper nopersistent fsck.mode=skip systemd.unit=multi-user.target systemd.mask=ldconfig.service systemd.mask=serial-getty@ttyS0.service systemd.mask=cloud-init.target aios.smoke aios.study noprompt console=tty0 console=ttyS0,115200n8 ---
    initrd /initrd /lab.cpio
}
"""
    if reclaim:
        if not study:
            raise ValueError("reclaim requires an explicit study")
        config = config.replace(" aios.study ", " aios.study aios.reclaim ")
    if ram_window:
        if not reclaim:
            raise ValueError("RAM window requires --study --reclaim")
        config = config.replace(" aios.reclaim ", " aios.reclaim aios.ram_window ")
    if peer_lane:
        if not ram_window:
            raise ValueError("peer lane requires --ram-window")
        config = config.replace(" aios.ram_window ", " aios.ram_window aios.peer_lane ")
    if reserve_peer:
        if not peer_lane:
            raise ValueError("guest reservation requires --peer-lane")
        config = config.replace(
            " aios.peer_lane ",
            " aios.peer_lane aios.reserve_peer isolcpus=domain,managed_irq,1 "
            "irqaffinity=0 nohz_full=1 rcu_nocbs=1 ",
        )
    if deadlines:
        if not reserve_peer:
            raise ValueError("deadlines require --reserve-peer")
        config = config.replace(" aios.reserve_peer ", " aios.reserve_peer aios.deadlines ")
    if tail:
        if not deadlines:
            raise ValueError("tail study requires --deadlines")
        config = config.replace(" aios.deadlines ", " aios.deadlines aios.tail ")
    if direct_peer:
        if not tail:
            raise ValueError("direct peer requires --tail")
        config = config.replace(" aios.tail ", " aios.tail aios.direct_peer ")
    if split_checks:
        if not direct_peer:
            raise ValueError("split check requires --direct-peer")
        config = config.replace(" aios.direct_peer ", " aios.direct_peer aios.split_checks ")
    if startup:
        if not split_checks:
            raise ValueError("startup requires --split-checks")
        config = config.replace(" aios.split_checks ", " aios.split_checks aios.startup ")
    if tiled:
        if not startup:
            raise ValueError("tiles require --startup")
        config = config.replace(" aios.startup ", " aios.startup aios.tiled ")
    if paced:
        if not tiled or paced not in ("B", "R", "T"):
            raise ValueError("paced startup requires --tiled and opening arm B/R/T")
        config = config.replace(" aios.tiled ", f" aios.tiled aios.paced={paced} ")
    if not study:
        config = config.replace(" aios.study ", " ")
    if policy:
        if study or persistence or operators:
            raise ValueError("policy requires its own offline disk")
        config = config.replace(" aios.smoke ", " aios.smoke aios.persistence aios.policy ")
    if operators:
        if study or persistence:
            raise ValueError("operator recovery needs the separate offline profile")
        config = config.replace(" aios.smoke ", " aios.smoke aios.operators ")
    if persistence:
        if study:
            raise ValueError("persistence requires the isolated smoke profile")
        config = config.replace(" aios.smoke ", " aios.smoke aios.persistence ")
    (grub / "grub.cfg").write_text(config)
    shutil.copyfile(src / "vmlinuz", stage / "kernel")
    shutil.copyfile(src / "initrd", stage / "initrd")
    payload = {"aios-lab": (0o40755, b"")}
    # test_research imports the pressure helpers. Never package trial archives.
    payload["aios-lab/research"] = (0o40755, b"")
    payload["aios-lab/research/pressure.py"] = (0o100644, Path("research/pressure.py").read_bytes())
    for module in ("gp1_demo", "tests", "tools"):
        payload["aios-lab/" + module] = (0o40755, b"")
        for f in sorted(Path(module).iterdir()):
            if module == "tools" and f.name not in {"benchmark_detection.py", "validate_inventory.py"}:
                continue
            if f.suffix in (".py", ".json", ".html"):
                payload["aios-lab/" + f.as_posix()] = (0o100644, f.read_bytes())
    payload["aios-lab/gp1_demo/deadlock"] = (0o100755, Path("gp1_demo/deadlock").read_bytes())
    payload["aios-lab/study.py"] = (0o100644, Path("tools/vmware/study.py").read_bytes())
    payload["aios-lab/controls.py"] = (0o100644, Path("tools/vmware/controls.py").read_bytes())
    if operators:
        payload["aios-lab/operators.py"] = (0o100644, Path("tools/vmware/operators.py").read_bytes())
    if policy:
        payload["aios-lab/policy.py"] = (0o100644, Path("tools/vmware/policy.py").read_bytes())
    if persistence or operators or policy:
        payload["aios-lab/persistence.py"] = (0o100644, Path("tools/vmware/persistence.py").read_bytes())
    payload["aios-lab/lifecycle.py"] = (0o100644, Path("tools/vmware/lifecycle.py").read_bytes())
    for item in ("aios-watchdog.service", "aios-dashboard.service", "aios-view.conf",
                 "aios-audit.service", "aios-submit.conf"):
        payload["aios-lab/" + item] = (0o100644, (Path("deploy") / item).read_bytes())
    payload["aios-lab/aios-monitor.service"] = (0o100644, Path("deploy/aios-monitor.service").read_bytes())
    payload["aios-lab/smoke.sh"] = (
        0o100755,
        Path("tools/vmware/smoke.sh").read_bytes().replace(b"\r\n", b"\n"),
    )
    payload["aios-lab/rust-tests"] = (0o100755, rust_tests.read_bytes())
    payload["aios-lab/aios-actuator"] = (0o100755, release.read_bytes())
    payload["aios-lab/smoke.service"] = (
        0o100644,
        b"""[Unit]
Description=AIOS isolated Linux compatibility run
ConditionKernelCommandLine=aios.smoke
After=local-fs.target
SuccessAction=poweroff-force
FailureAction=poweroff-force

[Service]
Type=oneshot
Delegate=cpu memory io
TimeoutStartSec=1200
NoNewPrivileges=yes
WorkingDirectory=/opt/aios
ExecStart=/bin/sh /opt/aios/smoke.sh
StandardOutput=tty
StandardError=inherit
TTYPath=/dev/ttyS0
""",
    )
    if persistence:
        mode, unit = payload["aios-lab/smoke.service"]
        payload["aios-lab/smoke.service"] = (mode, unit.replace(b"SuccessAction=poweroff-force", b"SuccessAction=none"))
    payload["scripts/init-bottom/ORDER"] = (
        0o100755,
        order(src / "initrd")
        + b"""
if grep -q aios.smoke /proc/cmdline; then
    echo AIOS_OVERLAY >/dev/ttyS0
    mkdir -p /root/opt /root/etc/systemd/system/multi-user.target.wants
    cp -r /aios-lab /root/opt/aios
    cp /aios-lab/smoke.service /root/etc/systemd/system/aios-smoke.service
    ln -s ../aios-smoke.service /root/etc/systemd/system/multi-user.target.wants/aios-smoke.service
fi
""",
    )
    payload["TRAILER!!!"] = (0, b"")
    (stage / "lab.cpio").write_bytes(archive(payload))
    subprocess.run(
        [
            "xorriso",
            "-as",
            "mkisofs",
            "-R",
            "-V",
            "AIOS_LAB",
            "-b",
            "boot/grub/i386-pc/eltorito.img",
            "-no-emul-boot",
            "-boot-load-size",
            "4",
            "-boot-info-table",
            "--grub2-boot-info",
            "-o",
            str(output),
            str(stage),
        ],
        check=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("extracted", "output", "rust_tests", "release"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--study", action="store_true", help="include bounded guest workloads")
    parser.add_argument("--reclaim", action="store_true", help="separate memory-only working set challenge")
    parser.add_argument("--ram-window", action="store_true", help="paired RAM leases only")
    parser.add_argument("--peer-lane", action="store_true", help="separate worker vCPUs in both arms")
    parser.add_argument("--reserve-peer", action="store_true", help="reserve guest CPU 1 for the matched peer")
    parser.add_argument("--deadlines", action="store_true", help="same RAM request with a burst-scoped workspace")
    parser.add_argument("--tail", action="store_true", help="test corroborated RAM pressure and private mapping")
    parser.add_argument("--direct-peer", action="store_true", help="cooperating background destination")
    parser.add_argument("--split-checks", action="store_true", help="one enrolled digest helper")
    parser.add_argument("--startup", action="store_true", help="bounded helper against the previous executor")
    parser.add_argument("--tiled", action="store_true", help="bounded half-MiB pieces")
    parser.add_argument("--paced", choices=("B", "R", "T"))
    parser.add_argument("--persistence", action="store_true", help="offline three-boot scratch trial")
    parser.add_argument("--policy", action="store_true", help="offline persistent enrollment")
    parser.add_argument("--operators", action="store_true", help="offline actuator review")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        build(args.extracted, args.output, args.rust_tests, args.release, Path(folder), args.study, args.reclaim, args.ram_window, args.peer_lane, args.reserve_peer, args.deadlines, args.tail, args.direct_peer, args.split_checks, args.startup, args.tiled, args.paced, args.persistence, args.operators, args.policy)
