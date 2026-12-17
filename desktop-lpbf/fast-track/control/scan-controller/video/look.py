"""Shared look for the scan controller video's slides (issue 551), adapted from desktop-lpbf/media/back-reflection.

One message a slide: a headline sentence, one visual, few words. Every frame is 1920 x 1080, drawn by matplotlib as
a 13.33 x 7.5 in slide at 144 dpi, so a point is a point on a standard 16:9 slide. No text is smaller than 24 pt
(48 px): save() refuses to write a frame that breaks the floor.

Colors: the dataviz skill's reference palette, light mode (blue #257de0, orange #f47230, aqua #00b894 on white), as
the back-reflection video. Orange and aqua sit under 3:1 on white, so every mark in them carries a label in ink, and
text is never in a series color. The four isolation domains get four fixed colors, used for every domain mark.
"""
from __future__ import annotations

import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.text as mtext  # noqa: E402
from matplotlib import font_manager as fm  # noqa: E402

HERE = Path(__file__).resolve().parent
SC = HERE.parent                                  # desktop-lpbf/fast-track/control/scan-controller
ROOT = HERE.parents[4]                            # the repository
SCR = Path(os.environ.get("SCV_SCRATCH", "/tmp/scv"))
DPI = 144
W_IN, H_IN = 1920 / DPI, 1080 / DPI
MIN_PT = 24
H1 = 38                                   # headline
BODY = 28
SMALL = 24
LEAD, TAIL = 0.4, 0.6                     # seconds of picture before and after each passage (compose.py, captions.py)

INK, INK2, GRID, AXIS, WASH = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#f4f6f8"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
# the four isolation domains (fills are light tints; edges and labels in ink or the darker shade)
DOMAIN = {
    "LOGIC": dict(fill="#e3effc", edge="#257de0", label="Logic"),
    "HEAD": dict(fill="#fde9df", edge="#c2531b", label="Head"),
    "LASER": dict(fill="#fbe3e3", edge="#b3261e", label="Laser"),
    "FIELD": dict(fill="#dff5ee", edge="#00805f", label="Field"),
}

FONT = "DejaVu Sans"
for f in list(Path("/usr/share/fonts/opentype/inter").glob("Inter-*.otf")) + \
        list(Path("/usr/share/fonts/truetype/inter").glob("Inter*.ttf")):
    fm.fontManager.addfont(str(f))
    FONT = "Inter"
plt.rcParams.update({
    "font.family": FONT, "font.size": BODY, "text.color": INK, "axes.labelcolor": INK2,
    "axes.edgecolor": AXIS, "xtick.color": INK2, "ytick.color": INK2, "axes.linewidth": 1.2,
    "xtick.labelsize": SMALL, "ytick.labelsize": SMALL, "axes.labelsize": SMALL, "legend.fontsize": SMALL,
    "axes.spines.top": False, "axes.spines.right": False, "svg.fonttype": "none",
    "xtick.major.size": 0, "ytick.major.size": 0, "xtick.minor.size": 0, "ytick.minor.size": 0,
    "axes.titlesize": BODY, "axes.titleweight": "semibold", "axes.titlecolor": INK,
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


SAFE_X, SAFE_Y = 24, 12      # px: text keeps at least this far from the frame's sides, top and bottom


def check_bounds(fig):
    """Every piece of text lies inside the frame with a small margin (a headline or label that runs off the edge, or
    touches it, is an error)."""
    r = fig.canvas.get_renderer()
    W, H = fig.bbox.width, fig.bbox.height
    bad = []
    for t in fig.findobj(mtext.Text):
        if t.get_text().strip() and t.get_visible():
            bb = t.get_window_extent(r)
            if bb.x0 < SAFE_X or bb.y0 < SAFE_Y or bb.x1 > W - SAFE_X or bb.y1 > H - SAFE_Y:
                bad.append(t.get_text()[:40])
    assert not bad, f"text off the frame or too close to its edge: {bad}"


def save(fig, path):
    check_fonts(fig)
    check_bounds(fig)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=DPI, facecolor="white")
    plt.close(fig)
    return path


def off(ax):
    ax.set_axis_off()
    return ax
