"""Build the two-page RAM comparison with all original and follow-up blocks."""

from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Table, TableStyle

from .ram_report import NAVY, TEAL, RUST
from .tail import DIRECT, ROOT, SPLIT, read_tail, study

OUT = ROOT.parent / "RAM-tail.pdf"


def make_pages():
    story = []

    def paragraph(value, size=10.5, bold=False, ink=NAVY, after=8):
        style = ParagraphStyle(
            "copy", fontName="Helvetica-Bold" if bold else "Helvetica",
            fontSize=size, textColor=HexColor(ink), leading=size * 1.34, spaceAfter=after,
        )
        story.append(Paragraph(value, style))

    for folder in (SPLIT, DIRECT, ROOT):
        direct = folder != ROOT
        split = folder == SPLIT
        if not split:
            story.append(PageBreak())
        records = [
            read_tail(folder / f"boot-{i}.txt", direct_peer=direct, split_checks=split) for i in range(1, 4)
        ]
        s = study(records, direct_peer=direct, split_checks=split)
        ok = s["passed"]
        verdict = "Passed" if ok else "Failed"
        name = "Cooperating peer" if direct else "Private mapping pilot"
        paragraph("AIOS    /    MEMORY CONTROL                                   UBUNTU 26.10    /    VMWARE",
                  10, True, TEAL, 18)
        if split:
            name = "Two checksum lanes on two guest CPUs"
        paragraph(name, 23, True, after=5)
        paragraph("Three guests on one host. Each arm served 810 requests. The first 30 requests in each "
                  "burst count toward both the early total and the full score.", after=15)
        paragraph(f"{s['missed']['T']} misses with T   /   {s['missed']['R']} with R   /   "
                  f"{s['missed']['B']} with B", 16, True, after=8)
        paragraph("B observed. R used the prior lease and mapping. T tested the updated gate "
                  + ("with a direct peer buffer." if direct else "with private foreground storage."))
        paragraph("A miss took over 25 ms from release. Every peer job copied 4 MiB during the 4.5 s schedule.")
        rows = [["Block", "B late", "R late", "T late", "T p95 ms", "B jobs", "R jobs", "T jobs", "T/B", "T/R"]]
        styles = [
            ("BACKGROUND", (0, 0), (-1, 0), HexColor(NAVY)),
            ("TEXTCOLOR", (0, 0), (-1, 0), white),
            ("TEXTCOLOR", (0, 1), (-1, -1), HexColor(NAVY)),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (3, 1), (3, -1), "Helvetica-Bold"),
            ("ALIGN", (0, 0), (-1, -1), "RIGHT"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [HexColor("#eef5f6"), white]),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 3),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ]
        for i, group in enumerate(s["boots"], 1):
            for p in group:
                row = [f"{i}.{p['block']}"]
                row.extend(str(p["missed"][a]) for a in "BRT")
                row.append(f"{p['p95']['T']:.3f}")
                row.extend(f"{p['jobs'][a]:,}" for a in "BRT")
                for j, arm in enumerate("BR", 8):
                    row.append(f"{p['retained'][arm]:.2f}%")
                    color = TEAL if p["floor"][arm] else RUST
                    styles.append(("TEXTCOLOR", (j, len(rows)), (j, len(rows)), HexColor(color)))
                rows.append(row)
        table = Table(rows, colWidths=[38, 40, 40, 40, 58, 53, 53, 53, 58, 58],
                      rowHeights=24, hAlign="LEFT", spaceAfter=16)
        table.setStyle(TableStyle(styles))
        story.append(table)
        paragraph(f"{verdict} the predeclared targets", 15, True, TEAL if ok else RUST)
        floor = s["peer_passes"]
        low = s["min_retained_pct"]
        paragraph(f"T reached 80% of B in {floor['B']}/9 pairs and 80% of R in {floor['R']}/9. "
                  f"The minima were {low['B']:.2f}% and {low['R']:.2f}%. Apply the floor to each pair before rounding.")
        paragraph(f"T admitted {s['applied']['T']}/9 bursts. Its first 30 arrivals accounted for "
                  f"{s['first_missed']['T']} misses. Median paired p95 changed {s['median_change_pct']:+.2f}% against B.")
        paragraph(f"The three loaded memory faults restored the original setting in at most "
                  f"{max(s['loaded_recovery_ms']):.2f} ms from verified application. The ordinary service observes only.")
        if split:
            paragraph("The foreground verified three ordered parts per request. Its one helper shared guest CPU 1 "
                      "with the uncapped background loop. Peer ratios count verified 4 MiB writes.")
        elif direct:
            paragraph("The enrolled peer wrote through a fixed-size view. All arms checked the complete 96 MiB "
                      "destination after timing. Ratios above 100% are additional completed copies.")
        else:
            paragraph("Guest 1, block 2 completed 6,253 copies against 8,117 under observation. "
                      "Guest 2, block 3 retained 3,879 of 7,886. Both losses count.", ink=RUST)
    return story


def footer(canvas, doc):
    canvas.setFont("Helvetica-Bold", 9)
    canvas.setFillColor(HexColor(TEAL))
    canvas.drawString(55, 33, "AIOS    /    research/RAM_TAIL.md    /    tools.vmware.tail")
    canvas.drawRightString(557, 33, str(doc.page) + " / 3")


if __name__ == "__main__":
    pdf = SimpleDocTemplate(str(OUT), pagesize=(612, 792), topMargin=42, bottomMargin=53,
                            leftMargin=49, rightMargin=49, title="AIOS | Memory and peer work",
                            invariant=1)
    pdf.build(make_pages(), onFirstPage=footer, onLaterPages=footer)
