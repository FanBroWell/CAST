"""Shared matplotlib styling for the paper figures.

Conference-paper defaults (serif fonts to match LaTeX body text, TrueType
font embedding, colorblind-safe palette). Import ``apply_style()`` once at the
top of each figure script.
"""
from __future__ import annotations

import matplotlib as mpl

# Full text width of a 2-column conference template (inches) — for `figure*`.
FULLWIDTH = 7.0

# --- colorblind-safe palette (Okabe-Ito) -----------------------------------
CATEGORY_COLOR = {
    "Transformer": "#0072B2",  # blue
    "Linear/MLP":  "#E69F00",  # orange
    "Financial":   "#009E73",  # green
    "DSA":         "#CC79A7",  # purple
    "SOTA":        "#999999",  # gray
}
OURS_COLOR = "#D55E00"          # vermillion — reserved for CKF / CAST
BASELINE_BAR_COLOR = "#B0B0B0"  # uniform gray for baseline bars (Figure 4)

CATEGORY_MARKER = {
    "Transformer": "o",
    "Linear/MLP":  "s",
    "Financial":   "^",
    "DSA":         "D",
    "SOTA":        "v",
}
OURS_MARKER = "*"


def apply_style() -> None:
    """Set global rcParams for paper-quality output."""
    mpl.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "font.size": 9,
        "axes.titlesize": 9,
        "axes.labelsize": 9,
        "legend.fontsize": 7.5,
        "xtick.labelsize": 7.5,
        "ytick.labelsize": 7.5,
        "axes.linewidth": 0.8,
        "axes.grid": True,
        "grid.alpha": 0.3,
        "grid.linewidth": 0.5,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "pdf.fonttype": 42,   # TrueType — avoids Type-3 fonts rejected by venues
        "ps.fonttype": 42,
    })
