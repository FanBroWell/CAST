"""Figure 4: maximum drawdown of all methods.

One panel per market; the 17 methods of Table II sorted by maximum drawdown,
smallest on top. CKF and CAST are highlighted.

Run from the supplementary-code folder:
    python3 figures/fig4_mdd_bars.py
Output: figures/out/fig4_mdd_bars.pdf and .png
"""
from __future__ import annotations

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

from table2_values import DATASETS, OURS, rows_for
from style import apply_style, FULLWIDTH, OURS_COLOR, BASELINE_BAR_COLOR

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
_PANEL_TAG = ["(a)", "(b)", "(c)", "(d)"]


def main() -> None:
    apply_style()
    fig, axes = plt.subplots(2, 2, figsize=(FULLWIDTH, 6.5))

    for k, (ax, ds) in enumerate(zip(axes.flat, DATASETS)):
        # ascending by MDD; smallest (best) drawn at the top
        rows = sorted(rows_for(ds, "MDD"), key=lambda r: r[1])
        names = [r[0] for r in rows]
        values = [r[1] for r in rows]
        y = list(range(len(rows)))
        colors = [OURS_COLOR if m in OURS else BASELINE_BAR_COLOR for m in names]

        bars = ax.barh(y, values, height=0.72, color=colors, zorder=3)
        for m, bar in zip(names, bars):
            if m in OURS:
                bar.set_edgecolor("black")
                bar.set_linewidth(0.8)

        ax.set_yticks(y)
        ax.set_yticklabels(names)
        for lbl, m in zip(ax.get_yticklabels(), names):
            if m in OURS:
                lbl.set_fontweight("bold")
                lbl.set_color(OURS_COLOR)
        ax.invert_yaxis()                        # smallest MDD at the top

        # value labels at the bar ends (for cross-checking against the table)
        xmax = max(values)
        for yi, v in zip(y, values):
            ax.text(v + xmax * 0.015, yi, f"{v:.3f}", va="center",
                    fontsize=6, zorder=4)
        ax.set_xlim(0, xmax * 1.18)

        ax.grid(axis="y", visible=False)
        ax.set_title(f"{_PANEL_TAG[k]} {ds}", fontweight="bold")
        if k // 2 == 1:
            ax.set_xlabel("Max Drawdown (lower is better)")

    handles = [
        Patch(facecolor=OURS_COLOR, edgecolor="black", linewidth=0.8,
              label="Ours (CKF, CAST)"),
        Patch(facecolor=BASELINE_BAR_COLOR, label="Baseline"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=2, frameon=False,
               bbox_to_anchor=(0.5, -0.01), fontsize=9)

    fig.tight_layout(rect=(0, 0.04, 1, 1))

    os.makedirs(OUT_DIR, exist_ok=True)
    for ext in ("pdf", "png"):
        path = os.path.join(OUT_DIR, f"fig4_mdd_bars.{ext}")
        fig.savefig(path)
        print(f"saved figures/out/fig4_mdd_bars.{ext}")


if __name__ == "__main__":
    main()
