"""Shared matplotlib style for the issue #323 materials-model figures."""
import matplotlib as mpl

COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
TEXT = "#191919"
TEXT2 = "#666666"
GRID = "#e6e6e6"


def apply_style():
    mpl.rcParams.update({
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
        "text.color": TEXT, "axes.labelcolor": TEXT, "axes.edgecolor": "#bdbdbd",
        "xtick.color": TEXT2, "ytick.color": TEXT2, "axes.titlecolor": TEXT,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "grid.linestyle": "-",
        "axes.axisbelow": True, "axes.spines.top": False, "axes.spines.right": False,
        "lines.linewidth": 2, "lines.solid_capstyle": "round", "font.size": 9.5,
        "legend.frameon": False,
    })
