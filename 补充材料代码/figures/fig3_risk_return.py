"""Figure 3: risk-return profile.

Maximum drawdown (x) vs annualised Sharpe ratio (y), one panel per market,
from the values of Table II. CKF and CAST are drawn as stars.

Run from the supplementary-code folder:
    python3 figures/fig3_risk_return.py
Output: figures/out/fig3_risk_return.pdf and .png
"""
from __future__ import annotations

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from table2_values import DATASETS, RESULTS, CATEGORIES, OURS, METRICS
from style import (apply_style, FULLWIDTH, CATEGORY_COLOR, CATEGORY_MARKER,
                   OURS_COLOR, OURS_MARKER)

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
_MDD = METRICS.index("MDD")
_ASR = METRICS.index("ASR")
_PANEL_TAG = ["(a)", "(b)", "(c)", "(d)"]


def main() -> None:
    apply_style()
    fig, axes = plt.subplots(2, 2, figsize=(FULLWIDTH, 5.6))

    for k, (ax, ds) in enumerate(zip(axes.flat, DATASETS)):
        # baselines, grouped by category (one scatter call per category)
        for cat, methods in CATEGORIES.items():
            if cat == "Ours":
                continue
            xs = [RESULTS[m][ds][_MDD] for m in methods]
            ys = [RESULTS[m][ds][_ASR] for m in methods]
            ax.scatter(xs, ys, s=38, alpha=0.85, edgecolors="none",
                       color=CATEGORY_COLOR[cat], marker=CATEGORY_MARKER[cat],
                       zorder=3)

        # our methods — highlighted stars + labels
        for m in CATEGORIES["Ours"]:
            x, y = RESULTS[m][ds][_MDD], RESULTS[m][ds][_ASR]
            ax.scatter([x], [y], s=220, marker=OURS_MARKER, color=OURS_COLOR,
                       edgecolors="black", linewidths=0.8, zorder=5)
            ax.annotate(m, (x, y), textcoords="offset points", xytext=(7, 3),
                        fontsize=7, fontweight="bold", color=OURS_COLOR,
                        zorder=6)

        ax.axhline(0, color="black", lw=0.6, alpha=0.5, zorder=1)

        # x-axis from 0 (drawdowns are non-negative)
        max_mdd = max(RESULTS[m][ds][_MDD] for m in RESULTS)
        ax.set_xlim(0, max_mdd * 1.12)

        # "better" direction cue — toward the upper-left corner
        ax.annotate("", xy=(0.05, 0.95), xytext=(0.26, 0.72),
                    xycoords="axes fraction",
                    arrowprops=dict(arrowstyle="->", color="gray",
                                    lw=1.0, alpha=0.7))
        ax.text(0.27, 0.70, "better", transform=ax.transAxes, fontsize=7,
                style="italic", color="gray", ha="left", va="top")

        ax.set_title(f"{_PANEL_TAG[k]} {ds}", fontweight="bold")
        if k % 2 == 0:
            ax.set_ylabel("Annualized Sharpe")
        if k // 2 == 1:
            ax.set_xlabel("Max Drawdown")

    # shared legend below the panels
    handles = [
        Line2D([], [], linestyle="none", marker=CATEGORY_MARKER[c],
               markerfacecolor=CATEGORY_COLOR[c], markeredgecolor="none",
               markersize=6, label=c)
        for c in CATEGORY_COLOR
    ]
    handles.append(
        Line2D([], [], linestyle="none", marker=OURS_MARKER,
               markerfacecolor=OURS_COLOR, markeredgecolor="black",
               markersize=11, label="Ours (CKF, CAST)")
    )
    fig.legend(handles=handles, loc="lower center", ncol=6, frameon=False,
               bbox_to_anchor=(0.5, -0.02), fontsize=8.5)

    fig.tight_layout(rect=(0, 0.06, 1, 1))

    os.makedirs(OUT_DIR, exist_ok=True)
    for ext in ("pdf", "png"):
        path = os.path.join(OUT_DIR, f"fig3_risk_return.{ext}")
        fig.savefig(path)
        print(f"saved figures/out/fig3_risk_return.{ext}")


if __name__ == "__main__":
    main()
