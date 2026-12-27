"""Build the compact software review directly from complete RAM transcripts."""

from statistics import median
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor

from .matched import HOME
from .ram_window import evaluate, replay

ROOT = HOME.parent / "ram-window"
NAVY = "#103550"
BLUE = "#15558a"
TEAL = "#007d73"
RUST = "#a84020"


def build(peer_lane=False, reserve_peer=False):
    source = ROOT
    if reserve_peer:
        source = ROOT / "reserved"
    elif peer_lane:
        source = ROOT / "peer"
    runs = [
        replay(source / f"boot-{i}.txt", peer_lane=peer_lane, reserve_peer=reserve_peer)
        for i in range(1, 4)
    ]
    stats = evaluate(runs)
    pairs = [p for group in stats["boots"] for p in group]
    doc = Canvas(str(source / "RAM-window.pdf"), pagesize=(612, 792), invariant=1)
    doc.setTitle("AIOS | RAM response latency and competing work")

    def label(x, y, s, size=10, bold=False, ink=NAVY):
        face = "Helvetica-Bold" if bold else "Helvetica"
        doc.setFillColor(HexColor(ink))
        doc.setFont(face, size)
        if x + doc.stringWidth(s, face, size) > 587:
            raise ValueError(f"text outside print area: {s}")
        doc.drawString(x, y, s)

    def box(x, y, w, h, color):
        doc.setFillColor(HexColor(color))
        doc.rect(x, y, w, h, stroke=0, fill=1)

    def heading(page, title):
        label(
            38,
            750,
            "AIOS    /    RESOURCE CONTROL                                                UBUNTU 26.10   /   RAM",
            10,
            True,
            TEAL,
        )
        label(38, 709, title, 23, True)
        label(38, 28, "SOFTWARE ENGINEERING   /   ISOLATED VM STUDY", 9, True, TEAL)
        label(550, 28, f"{page} / 2", 9, True)

    def section(y, title, *lines):
        label(38, y, title, 14, True, TEAL)
        for i, line in enumerate(lines):
            label(38, y - 21 - 15 * i, line, 10.5)

    heading(
        1,
        "Reserved guest CPU   /   Full RAM window"
        if reserve_peer
        else "Separate vCPUs   /   Full-window RAM latency"
        if peer_lane
        else "RAM latency over the full request window",
    )
    label(
        38,
        682,
        "Three Ubuntu guest starts on one host   /   Nine randomized pairs   /   1,620 scheduled responses",
        11,
    )
    for i, (value, metric) in enumerate(
        [
            (f"{stats['median_pct']:+.2f}%", "Median paired p95 change"),
            (f"{stats['min_peer_pct']:.2f}%", "Minimum peer work retained"),
            (f"{stats['peer_passes']} / 9", "Pairs retaining at least 80%"),
        ]
    ):
        x = 38 + i * 181
        box(x, 601, 173, 59, "#eaf3f5")
        label(
            x + 9,
            631,
            value,
            19,
            True,
            TEAL if i == 0 or stats["min_peer_pct"] >= 80 else RUST,
        )
        label(x + 9, 612, metric, 9.7)
    label(38, 572, "Every block, including losses and abstentions", 14, True)
    label(
        38,
        551,
        "B observed. D used the revised gate. Both ran the collector, watchdog, actuator and competing job.",
        10,
    )
    cols = [45, 102, 182, 255, 333, 414, 493]
    box(38, 505, 535, 27, NAVY)
    for x, title in zip(
        cols, ["Pair", "B p95 ms", "D p95 ms", "Change", "B jobs", "D jobs", "Retained"]
    ):
        label(x, 515, title, 9, True, "#ffffff")
    for i, p in enumerate(pairs):
        y = 486 - i * 28
        box(38, y - 9, 535, 27, "#f1f6f8" if i % 2 == 0 else "#fafbfc")
        for j, (x, s) in enumerate(
            zip(
                cols,
                [
                    f"{i // 3 + 1}.{p['block']}",
                    f"{p['b_ms']:.3f}",
                    f"{p['d_ms']:.3f}",
                    f"{p['change_pct']:+.2f}%",
                    str(p["b_jobs"]),
                    str(p["d_jobs"]),
                    f"{p['peer_pct']:.2f}%",
                ],
            )
        ):
            ink = NAVY
            if j == 3:
                ink = TEAL if p["faster"] else RUST
            if j == 6:
                ink = TEAL if p["floor"] else RUST
            label(x, y, s, 10, j in (0, 3, 6), ink)
    section(
        220,
        "Decision against the frozen criteria",
        "Paired change uses all 90 scheduled responses, including queued work. Lower p95 is better.",
        "Each boot must have a negative median, the overall median must fall by at least 10%, and every",
        "pair must retain 80% of its background jobs in the same 4.5 seconds. Peer work is uncapped.",
        "Boot medians were "
        + ", ".join(f"{n:+.2f}%" for n in stats["boot_medians"])
        + ".",
    )
    label(
        38,
        120,
        "Study screen passed" if stats["passed"] else "Study screen failed",
        15,
        True,
        TEAL if stats["passed"] else RUST,
    )
    label(
        38,
        98,
        f"Full p95 improved in {stats['wins']}/9 pairs. Active leases covered {stats['applied']}/9 policy runs.",
        11,
    )
    label(
        38,
        80,
        f"The foreground missed {stats['b_missed']}/810 deadlines under B and {stats['d_missed']}/810 under D. The budget was 25 ms.",
        10.5,
    )
    doc.showPage()
    heading(2, "What changed during each burst")
    d = [r for run in runs for r in run["trials"] if r["arm"] == "D" and r["applied"]]
    b = [r for run in runs for r in run["trials"] if r["arm"] == "B"]
    section(
        665,
        "How the lab evaluates a temporary increase",
        "The foreground reads and hashes 12 MiB every 50 ms. Each of two eight-job histories must show",
        "at least 0.1% local memory stalls and a rise in high events. Two jobs across both histories must",
        "exceed 25 ms of active service. The Rust actor verifies enrollment, task identity and the permit.",
        "A verified RAM action raises memory.high from 64 to 160 MiB. Both arms use identical monitoring.",
    )
    label(38, 558, "Lease coverage in seconds after readback", 14, True, TEAL)
    for y, secs, caption, c in [
        (519, 2, "Previous lease", RUST),
        (491, 4.5, "Scheduled work", BLUE),
        (463, 6, "RAM profile", TEAL),
    ]:
        label(38, y, caption, 10, True)
        box(160, y - 2, secs * 55, 12, c)
        label(167 + secs * 55, y, f"{secs:g} s", 10, True)
    label(
        38,
        433,
        "Readback and scheduling add uncertainty. Each 90-response window starts after the decision.",
        9.8,
    )

    def bounds(nums):
        return f"{min(nums):,.2f} to {max(nums):,.2f}"

    faults = [r["trials"][-1] for r in runs]
    controls = [c for run in runs for c in run["controls"]]
    section(
        398,
        "Recovery while both workers were busy",
        f"Normal RAM leases took {bounds([r['lease_ms'] for r in d])} ms from observed application to observed journal clearance.",
        "The watchdog revoked every loaded permit after the audit fault. The actuator verified 64 MiB on recovery.",
        "Time from applied readback to recovery in ms by boot: "
        + ", ".join(str(r["lease_ms"]) for r in faults)
        + ".",
        "Polling from permit loss to readback and journal clearance in ms: "
        + ", ".join(str(r["revoke_to_restore_ms"]) for r in faults)
        + ".",
        f"The nine sleeping-target audit tests took {bounds([r['observed_ms'] for r in controls if r['fault']])} ms from change to recovery.",
    )
    section(
        277,
        "What the memory counters show",
        f"Median high-event increments in B and admitted D were {median(r['work']['high_delta'] for r in b)} and {median(r['work']['high_delta'] for r in d)} respectively.",
        f"The largest observed foreground footprint under an admitted lease was {max(r['peak_kib'] for r in d) / 1024:.2f} MiB.",
        "Each guest reported CPU 1 outside the scheduling domain and full tick suppression set for CPU 1."
        if reserve_peer
        else "Both arms used the same worker placement. Guest CPU affinity leaves host scheduling outside our control."
        if peer_lane
        else "The guest scheduler placed both workers freely. They share host caches and scheduling effects.",
        "An earlier pilot failed the timing check and one peer floor. Its data remain separate.",
    )
    section(
        166,
        "Reproduce the review",
        "See research/RAM_WINDOW_PLAN.md for the design and research/ram-window for the records.",
        "Run python3 -B -m unittest tools.vmware.test_ram_window to verify the entries and rebuild the scores.",
        "Each guest ran 31 Python and eight Rust actuator tests. Normal operation stays in observation mode.",
        "The six-second lease needs explicit RAM fixture enrollment. The ordinary actor keeps two seconds.",
    )
    doc.save()


if __name__ == "__main__":
    build()
    build(peer_lane=True)
    build(peer_lane=True, reserve_peer=True)
