"""Render paired point estimates. Each dot represents a block within one boot."""

import json

from .matched import HOME, score


def render(data):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    colors = ["#066e80", "#c25424", "#594993"]
    rows = [(r, arm) for r in ("cpu", "memory", "io") for arm in "CAD"]
    labels = {"cpu": "CPU", "io": "I/O", "memory": "RAM"}
    names = {"A": "Legacy", "C": "Fixed", "D": "Revised"}
    fig, panels = plt.subplots(1, 2, figsize=(12, 6.8))
    for panel, key, title, goal in zip(
        panels,
        ("change_pct", "peer_pct"),
        ("Change in foreground p95 (%)", "Background work retained (%)"),
        (-10, 80),
    ):
        for i, (resource, arm) in enumerate(rows):
            values = data[resource]["paired"][arm + "-B"][key]
            for k, value in enumerate(values):
                panel.scatter(
                    value,
                    8 - i + (k // 3 - 1) * 0.2,
                    marker=("o", "s", "^")[k // 3],
                    s=33,
                    color=colors[k // 3],
                    linewidth=0.4,
                    edgecolors="white",
                    zorder=4,
                )
        panel.set_yticks(
            range(8, -1, -1), [labels[r] + "   " + names[arm] for r, arm in rows]
        )
        if key == "change_pct":
            panel.set_xscale("symlog", linthresh=20)
            ticks = [-50, -10, 0, 20, 100, 500, 2500]
            panel.set_xticks(ticks, [str(t) for t in ticks])
            panel.set_xlabel("Linear within 20%, log beyond", fontsize=9)
        panel.axvline(goal, color="#495965", ls="--", lw=1.35)
        panel.axvline(0 if key == "change_pct" else 100, color="#8898a2", lw=0.95)
        panel.set_ylim(-0.55, 8.6)
        panel.set_title(title, fontsize=13, pad=14, weight="bold", loc="left")
        panel.grid(axis="x", color="#e5eaee")
        panel.spines[["top", "right", "left"]].set_visible(False)
        panel.tick_params(length=0, pad=7)
    fig.subplots_adjust(left=0.148, right=0.965, top=0.79, bottom=0.195, wspace=0.49)
    fig.text(
        0.042,
        0.925,
        "Four matched arms on three fresh Ubuntu 26.10 boots",
        size=19,
        color="#123b56",
        weight="bold",
    )
    fig.text(
        0.042,
        0.875,
        "Each point compares one arm with observation in the same block. Legacy and revised issued no leases.",
        size=11,
    )
    fig.legend(
        handles=[
            Line2D([], [], ls="", color=c, marker=m, label=f"Boot {i + 1}")
            for i, (c, m) in enumerate(zip(colors, "os^"))
        ],
        loc="lower left",
        bbox_to_anchor=(0.03, 0.015),
        frameon=False,
        ncol=3,
    )
    fig.text(
        0.38,
        0.047,
        "Dashed lines mark the 10% latency target and 80% peer floor.",
        size=10,
    )
    fig.savefig(HOME / "pairs.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    render(score(json.loads((HOME / "results.json").read_text())["boots"]))
