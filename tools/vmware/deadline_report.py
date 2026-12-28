"""Build the defense handout from validated guest evidence."""

from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

from .deadlines import ROOT, evaluate, read_boot
from .ram_report import NAVY, RUST, TEAL


def build():
    stats = evaluate([read_boot(ROOT / f"boot-{i}.txt") for i in range(1, 4)])
    doc = Canvas(str(ROOT / "RAM-deadlines.pdf"), pagesize=(612, 792), invariant=1)
    doc.setTitle("AIOS | RAM deadlines and background copies")

    def label(x, y, value, size=10, bold=False, color=NAVY, right=False):
        font = "Helvetica-Bold" if bold else "Helvetica"
        width = doc.stringWidth(value, font, size)
        if right:
            x -= width
        if x < 30 or x + width > 582:
            raise ValueError(f"out of bounds: {value}")
        doc.setFillColor(HexColor(color))
        doc.setFont(font, size)
        doc.drawString(x, y, value)

    def band(y, height, ink):
        doc.setFillColor(HexColor(ink))
        doc.rect(36, y, 540, height, fill=1, stroke=0)

    label(36, 748, "AIOS    /    RAM CONTROL                                      UBUNTU 26.10    /    VMWARE", 11, True, TEAL)
    label(36, 698, "Can buffer reuse reduce deadline misses?", 23, True)
    label(36, 672, "Three fresh guests on one host. Nine randomized blocks. Each arm served 810 requests.")
    band(586, 65, "#eaf3f5")
    for x, arm, desc in zip((46, 219, 404), "BDR", ("B   Observation", "D   Previous lease", "R   Lease and reuse")):
        label(x, 623, str(stats["missed"][arm]) + " misses", 17, True, TEAL if arm == "R" else NAVY)
        label(x, 601, desc, 10)

    label(36, 554, "Every block counts, including policy abstentions", 14, True)
    label(36, 533, "Misses use scheduled arrival plus 25 ms. Peer work counts completed 4 MiB copies in 4.5 s.")
    band(489, 26, NAVY)
    cols = [85, 145, 196, 247, 321, 384, 448, 510, 566]
    for x, title in zip(cols, ["Block", "B late", "D late", "R late", "R p95 ms", "B jobs", "D jobs", "R jobs", "R / B"]):
        label(x, 498, title, 9, True, "#ffffff", True)
    for i, row in enumerate(p for group in stats["boots"] for p in group):
        y = 470 - i * 25
        if i % 2 == 0:
            band(y - 7, 24, "#f1f6f8")
        cells = [f"{i // 3 + 1}.{row['block']}"]
        cells.extend(str(row["missed"][k]) for k in "BDR")
        cells.append(f"{row['p95_ms']['R']:.3f}")
        cells.extend(f"{row['jobs'][k]:,}" for k in "BDR")
        cells.append(f"{row['peer_vs_b_pct']:.2f}%")
        for j, (x, cell) in enumerate(zip(cols, cells)):
            color = (TEAL if row["floor"] else RUST) if j == 8 else NAVY
            label(x, y, cell, 10, j in (3, 8), color, True)

    status = "passed" if stats["passed"] else "failed"
    label(36, 230, f"Predeclared comparison {status}", 15, True, TEAL if stats["passed"] else RUST)
    lines = [
        f"R retained at least 80% of B in {stats['peer_passes']}/9 blocks. Minimum R/B was {stats['min_peer_pct']:.2f}%. Minimum R/D was {stats['min_peer_vs_d_pct']:.2f}%.",
        f"Median paired p95 change against B was {stats['median_pct']:+.2f}%. The earlier lease missed {stats['previous_misses']} of 810.",
        f"R admitted {stats['applied']['R']}/9 bursts. One 4 MiB mapping served the same 270 reads and SHA-256 checks.",
        "Boot 2, block 3 missed 61 deadlines after the pressure gate declined the lease. D missed two.",
        "Each guest restored CPU, RAM and I/O settings after expiry and watchdog withdrawal.",
        f"Loaded RAM rollback took at most {max(stats['loaded_recovery_ms']):.2f} ms from verified application.",
        "Only the synthetic guest worker reused memory. The ordinary service runs in observation mode.",
    ]
    for i, line in enumerate(lines):
        label(36, 204 - i * 19, line, 10.3)
    band(58, 1, TEAL)
    label(36, 35, "SOURCE    /    research/RAM_DEADLINES.md    +    tools/vmware/deadlines.py", 9, True)
    doc.save()


if __name__ == "__main__":
    build()
