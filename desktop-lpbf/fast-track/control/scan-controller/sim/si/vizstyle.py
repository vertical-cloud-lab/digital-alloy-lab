"""Plot style for the scan-controller simulations (issue 551): the dataviz skill's reference palette, thin marks,
recessive hairline grid, one axis per chart. Every figure is saved twice: img/<name>.png for the README and
img/video/<name>.png at 1920 x 1080 px with no text under 24 pt and titles at 40 pt."""
from __future__ import annotations

import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
INK, INK2 = "#191919", "#666666"
GRID, AXIS = "#e7e7e7", "#c2c2c2"
CRITICAL = "#dc3c3d"       # status: a limit or rating line (always labeled in text)
BLUE_RAMP = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
SEQ_BLUE = LinearSegmentedColormap.from_list("seq_blue", BLUE_RAMP)
# one-hue warm ramp for temperature (semantic heat, single hue: slot 2 orange, light -> dark)
SEQ_ORANGE = LinearSegmentedColormap.from_list("seq_orange", ["#fde6d9", "#f9b994", "#f68c5a", "#f47230", "#c9551b",
                                                               "#8f3a10"])
DIVERGING = LinearSegmentedColormap.from_list("div", ["#1757ac", "#6aabf1", "#efefef", "#f18a59", "#b8302f"])


def setup(video=False):
    base = 26 if video else 10.5
    matplotlib.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": base,
        "axes.titlesize": 40 if video else base + 2,      # video: titles 40 pt or more
        "axes.labelsize": base,
        "xtick.labelsize": base - (0 if video else 1),
        "ytick.labelsize": base - (0 if video else 1),
        "legend.fontsize": base - (0 if video else 1),
        "axes.edgecolor": AXIS,
        "axes.linewidth": 1.0,
        "axes.labelcolor": INK2,
        "axes.titlecolor": INK,
        "xtick.color": INK2,
        "ytick.color": INK2,
        "axes.grid": True,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "grid.linestyle": "-",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "lines.linewidth": 3.0 if video else 1.6,
        "lines.markersize": 11 if video else 6,
        "legend.frameon": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
    })


def figure(video=False, w=8.0, h=4.6):
    setup(video)
    if video:
        return plt.figure(figsize=(19.2, 10.8), dpi=100)
    return plt.figure(figsize=(w, h), dpi=150)


def save(fig, img_dir: pathlib.Path, name: str, video=False):
    d = img_dir / "video" if video else img_dir
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"{name}.png"
    if video:
        fig.savefig(p, dpi=100)
    else:
        fig.tight_layout()
        fig.savefig(p, dpi=150)
    plt.close(fig)
    return p
