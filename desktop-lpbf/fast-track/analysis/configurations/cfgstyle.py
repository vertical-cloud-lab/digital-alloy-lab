"""Shared plot style and paths for the configuration comparison (PR 294, 2026-12-11).

Every plot is 1920 x 1080 px (19.2 x 10.8 in at 100 dpi) with a title of 34 pt and labels of 26 pt, so the decision
video can use it as it is. Save with save(fig, name): it never uses bbox_inches='tight', which would change the size.

    import cfgstyle as st
    fig, ax = st.fig()              # one axes; st.fig(1, 2) for a row of two
    ax.plot(x, y, color=st.C["blue"], lw=st.LW)
    st.save(fig, "process-window-alsi10mg.png")
"""
from __future__ import annotations

import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent                 # .../fast-track/analysis/configurations
FT = HERE.parents[1]                                            # .../fast-track
OUT = FT / "analysis" / "out" / "configurations"
PLOTS = OUT / "plots"

# Okabe-Ito colors (colorblind-safe)
C = dict(blue="#0072B2", orange="#E69F00", green="#009E73", red="#D55E00", purple="#CC79A7", sky="#56B4E9",
         yellow="#F0E442", black="#000000", gray="#7F7F7F")
CYCLE = [C["blue"], C["orange"], C["green"], C["red"], C["purple"], C["sky"], C["gray"], C["black"]]
LW = 4.0
MS = 14

TITLE, LABEL, TICK, LEGEND, NOTE = 34, 26, 22, 22, 20


def apply():
    plt.rcParams.update({
        "figure.figsize": (19.2, 10.8), "figure.dpi": 100, "savefig.dpi": 100,
        "font.size": TICK, "font.family": "DejaVu Sans",
        "axes.titlesize": TITLE, "axes.titleweight": "bold", "axes.titlepad": 18,
        "axes.labelsize": LABEL, "axes.labelpad": 10, "axes.linewidth": 1.8,
        "xtick.labelsize": TICK, "ytick.labelsize": TICK, "xtick.major.size": 8, "ytick.major.size": 8,
        "xtick.major.width": 1.8, "ytick.major.width": 1.8,
        "legend.fontsize": LEGEND, "legend.frameon": True, "legend.framealpha": 0.92,
        "lines.linewidth": LW, "lines.markersize": MS,
        "axes.grid": True, "grid.alpha": 0.35, "grid.linewidth": 1.2,
        "axes.prop_cycle": matplotlib.cycler(color=CYCLE),
        "axes.spines.top": False, "axes.spines.right": False,
    })


def fig(nrows: int = 1, ncols: int = 1, **kw):
    apply()
    f, ax = plt.subplots(nrows, ncols, figsize=(19.2, 10.8), dpi=100, **kw)
    return f, ax


def save(f, name: str, rect=(0.0, 0.03, 1.0, 0.97), sub: str = ""):
    """Write PLOTS/name at exactly 1920 x 1080 px. `sub` is a small source line at the bottom left."""
    PLOTS.mkdir(parents=True, exist_ok=True)
    if sub:
        f.text(0.012, 0.012, sub, fontsize=NOTE - 4, color=C["gray"], ha="left", va="bottom")
    try:
        f.tight_layout(rect=rect)
    except Exception:
        pass
    p = PLOTS / name
    f.savefig(p, dpi=100)
    plt.close(f)
    return p
