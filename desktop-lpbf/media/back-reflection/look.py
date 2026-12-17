"""Shared look for the back-reflection video's slides and animations (issue 451).

One message a slide, Doumont style: a headline sentence, one visual, few words. Every frame is 1920 x 1080, drawn
by matplotlib as a 13.33 x 7.5 in slide at 144 dpi, so a point is a point on a standard 16:9 slide. No text is
smaller than 24 pt (48 px): save() refuses to write a frame that breaks the floor.

Colors: the dataviz skill's reference palette, light mode, checked with its validate_palette.js (blue #257de0,
orange #f47230, aqua #00b894 on white, all pairs: worst CVD dE 12.6, normal-vision dE 23.0, all checks pass).
Orange and aqua sit under 3:1 on white, so every mark in them carries a label in ink, and text is never in a series
color. Magnitudes use one hue, the reference blue ramp, light to dark.
"""
from __future__ import annotations

import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.text as mtext  # noqa: E402
from matplotlib import font_manager as fm  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BR = ROOT / "desktop-lpbf" / "analysis" / "optics" / "back-reflection"
SCR = Path(os.environ.get("BRV_SCRATCH", "/tmp/brv"))
DPI = 144
W_IN, H_IN = 1920 / DPI, 1080 / DPI
MIN_PT = 24
H1 = 38                                   # headline
BODY = 28
SMALL = 24

INK, INK2, GRID, AXIS, WASH = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#f4f6f8"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
RAMP = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#257de0", "#1b64be", "#0f4a96", "#0e3d7e"]
SEQ = LinearSegmentedColormap.from_list("blue_ramp", ["#ffffff"] + RAMP)
GLASS = "#9fd6e6"
METAL = "#c9ced6"
DARK = "#3b4048"

for f in Path("/usr/share/fonts/opentype/inter").glob("Inter-*.otf"):
    fm.fontManager.addfont(str(f))
plt.rcParams.update({
    "font.family": "Inter", "font.size": BODY, "text.color": INK, "axes.labelcolor": INK2,
    "axes.edgecolor": AXIS, "xtick.color": INK2, "ytick.color": INK2, "axes.linewidth": 1.2,
    "xtick.labelsize": SMALL, "ytick.labelsize": SMALL, "axes.labelsize": SMALL, "legend.fontsize": SMALL,
    "axes.spines.top": False, "axes.spines.right": False, "svg.fonttype": "none",
    "xtick.major.size": 0, "ytick.major.size": 0, "xtick.minor.size": 0, "ytick.minor.size": 0,
    "axes.titlesize": BODY, "axes.titleweight": "semibold", "axes.titlecolor": INK,
    "mathtext.fontset": "custom", "mathtext.rm": "Inter", "mathtext.it": "Inter:italic",
})


def new(title: str | None, tag: str | None = None):
    """A blank 1920 x 1080 slide with its headline (top left) and its source tag (bottom left)."""
    fig = plt.figure(figsize=(W_IN, H_IN), dpi=DPI)
    fig.patch.set_facecolor("white")
    if title:
        fig.text(0.042, 0.915, title, fontsize=H1, weight="semibold", color=INK, va="center", ha="left")
    if tag:
        fig.text(0.042, 0.045, tag, fontsize=SMALL, color=INK2, va="center", ha="left")
    return fig


def check_fonts(fig):
    bad = [(t.get_text()[:40], t.get_fontsize()) for t in fig.findobj(mtext.Text)
           if t.get_text().strip() and t.get_visible() and t.get_fontsize() < MIN_PT - 1e-6]
    assert not bad, f"text under {MIN_PT} pt: {bad}"


def save(fig, path):
    check_fonts(fig)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=DPI, facecolor="white")
    plt.close(fig)
    return path


def plain(ax):
    ax.set_facecolor("white")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0, pad=8)
    return ax


def off(ax):
    ax.set_axis_off()
    return ax


def fmt_w(w: float) -> str:
    """Watts as spoken on screen: 3 significant figures at most, no trailing zeros."""
    if w >= 100:
        return f"{w:.0f}"
    if w >= 10:
        return f"{w:.0f}" if abs(w - round(w)) < 0.05 else f"{w:.1f}"
    if w >= 1:
        return f"{w:.2g}" if w < 9.95 else f"{w:.0f}"
    if w >= 0.01:
        return f"{w:.2g}"
    return f"{w:.1g}"
