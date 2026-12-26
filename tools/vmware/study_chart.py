"""Plot the recorded paired changes without requiring a live guest."""

import json
from pathlib import Path

from .study_results import summarize

DEST = Path("research/workload")


def draw(analysis):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, panels = plt.subplots(1, 2, figsize=(11.4, 5.2))
    colors = ["#166473", "#BD542A"]
    for panel, key, title, cutoff in zip(
        panels,
        ("p95_change_pct", "peer_retained_pct"),
        ("Foreground p95 change (%)", "Background work retained (%)"),
        (-10, 80),
    ):
        labels = []
        for i, resource in enumerate(("cpu", "memory", "io")):
            for j, (tag, label) in enumerate((("C-B", "Fixed"), ("D-B", "Gated"))):
                values = analysis[resource]["paired"][tag][key]
                if None in values:
                    raise ValueError("no peer baseline")
                pos = 6 - i * 2.4 - j
                panel.plot(
                    [min(values), max(values)],
                    [pos] * 2,
                    lw=2,
                    color=colors[j],
                    alpha=0.55,
                )
                panel.scatter(values, [pos] * 3, s=45, color=colors[j], zorder=3)
                labels.append((pos, ("CPU", "Memory", "I/O")[i] + "   " + label))
        panel.axvline(cutoff, color="#405769", lw=1.5, ls="--")
        panel.set_yticks([k for k, v in labels], [v for k, v in labels])
        panel.set_title(title, loc="left", size=13, pad=13, weight="bold")
        panel.spines[["right", "left", "top"]].set_visible(False)
        panel.grid(axis="x", color="#dbe1e6")
        panel.tick_params(axis="both", length=0, pad=6)
        panel.set_ylim(-0.35, 6.7)
    fig.subplots_adjust(left=0.14, right=0.97, wspace=0.48, top=0.77, bottom=0.19)
    fig.text(
        0.04,
        0.905,
        "How each setting compared with observation",
        size=19,
        weight="bold",
        color="#173d53",
    )
    fig.text(
        0.04,
        0.06,
        "Each dot represents one paired block. Dashed lines mark the 10% reduction target and the 80% peer floor.",
        size=11,
    )
    fig.savefig(DEST / "paired.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    draw(
        summarize(
            json.loads((DEST / "results.json").read_text(encoding="utf8"))["trials"]
        )
    )
