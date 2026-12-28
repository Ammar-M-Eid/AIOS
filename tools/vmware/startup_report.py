"""Render all startup scores from the two verified three-boot cohorts."""

from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Table, TableStyle

from .ram_report import NAVY, RUST, TEAL
from .tail import STARTUP, TILES, read_tail, study

OUT = STARTUP.parent / "RAM-startup.pdf"


def make_pages():
    story = []

    def paragraph(value, size=10.3, bold=False, ink=NAVY, after=8):
        style = ParagraphStyle(
            "text", fontName="Helvetica-Bold" if bold else "Helvetica", fontSize=size,
            textColor=HexColor(ink), leading=size * 1.34, spaceAfter=after,
        )
        story.append(Paragraph(value, style))

    for tiled, directory in ((True, TILES), (False, STARTUP)):
        if not tiled:
            story.append(PageBreak())
        options = dict(direct_peer=True, split_checks=True, startup=True, tiled=tiled)
        launches = [read_tail(directory / f"boot-{i}.txt", **options) for i in (1, 2, 3)]
        stats = study(launches, **options)
        good = stats["passed"]
        ink = TEAL if good else RUST
        paragraph("AIOS     /     FIRST RESPONSE                                  UBUNTU 26.10     /     VMWARE",
                  10, True, TEAL, 17)
        paragraph("Two 512 KiB buffers" if tiled else "Queue with two 4 MiB buffers", 23, True)
        paragraph("Three fresh guests on one physical host. Each block kept 90 arrivals per arm, "
                  "including the first allocation and the last join. The target was 25 ms from scheduled release.")
        paragraph(f"{stats['first_missed']['T']} early misses out of 270     /     "
                  f"{stats['missed']['T']} total out of 810", 16, True, ink)
        paragraph("B observed. R used the previous executor. T tested the revised helper. "
                  "Early counts are the first 30 releases per burst. Each peer job copied 4 MiB.")
        rows = [["Block", "R early", "T early", "R total", "T total", "T init", "T first", "B jobs", "R jobs", "T jobs"]]
        styles = [
            ("BACKGROUND", (0, 0), (-1, 0), HexColor(NAVY)),
            ("TEXTCOLOR", (0, 0), (-1, 0), white),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [HexColor("#ebf4f5"), white]),
            ("TEXTCOLOR", (0, 1), (-1, -1), HexColor(NAVY)),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (4, 1), (4, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ALIGN", (0, 0), (-1, -1), "RIGHT"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 3),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ]
        for n, burst in enumerate(stats["boots"], 1):
            for p in burst:
                r = [f"{n}.{p['block']}"]
                for metric in ("first_missed", "missed"):
                    r.extend(str(p[metric][arm]) for arm in "RT")
                r.extend(f"{p[k]['T']:.3f}" for k in ("setup_ms", "first_ms"))
                r.extend(f"{p['jobs'][a]:,}" for a in "BRT")
                color = TEAL if all(p["floor"].values()) else RUST
                styles.append(("TEXTCOLOR", (9, len(rows)), (9, len(rows)), HexColor(color)))
                rows.append(r)
        table = Table(rows, colWidths=[37, 47, 46, 41, 41, 50, 53, 55, 55, 57], rowHeights=24,
                      hAlign="LEFT", spaceBefore=7, spaceAfter=13)
        table.setStyle(TableStyle(styles))
        story.append(table)
        paragraph("Setup and first completion are in ms. Totals include early misses. "
                  "Admission happened before the first release. The same 50 ms rhythm held for both treatments.")
        paragraph(("Passed" if good else "Failed") + " the registered comparison", 15, True, ink)
        floors = stats["peer_passes"]
        minimum = stats["min_retained_pct"]
        paragraph(f"The peer retained at least 80% of B in {floors['B']}/9 blocks and R in {floors['R']}/9. "
                  f"Minimum retention was {minimum['B']:.2f}% of B and {minimum['R']:.2f}% of R.")
        paragraph(f"The earlier series missed 22 early and 25 overall. Here R missed {stats['first_missed']['R']} "
                  f"early and {stats['missed']['R']} overall. T missed the first request in "
                  f"{stats['first_request_misses']['T']}/9 blocks. T admitted {stats['applied']['T']}/9 bursts.")
        paragraph(f"Median first response was {stats['median_first_ms']['T']:.3f} ms versus "
                  f"{stats['median_first_ms']['R']:.3f} ms with R. The watchdog restored the original memory "
                  f"threshold in at most {max(stats['loaded_recovery_ms']):.2f} ms on the three loaded faults.")
        paragraph("Results cover the enrolled checksum application and peer on two guest CPUs. "
                  "The verifier shares CPU 1 with the uncapped copy loop. Each burst reads and hashes 1,080 MiB.")
        if tiled:
            paragraph("The CPU check changed for one sample. See the trace amendment. "
                      "The first bursts on boots 2 and 3 each missed ten deadlines.", 9, True, RUST)
    return story


def footer(canvas, doc):
    canvas.setFont("Helvetica-Bold", 9)
    canvas.setFillColor(HexColor(TEAL))
    canvas.drawString(55, 33, "AIOS    /    research/RAM_STARTUP.md    /    tools.vmware.tail")
    canvas.drawRightString(557, 33, f"{doc.page} / 2")


if __name__ == "__main__":
    doc = SimpleDocTemplate(str(OUT), pagesize=(612, 792), topMargin=42, bottomMargin=53,
                            leftMargin=47, rightMargin=47, title="AIOS | Startup and useful copy work",
                            invariant=1)
    doc.build(make_pages(), onFirstPage=footer, onLaterPages=footer)
