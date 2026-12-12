"""Look of the decision video (PR 294): one canvas, one type scale, one palette.

Sizes are in pixels on the 1920 x 1080 frame. "Points" here are matplotlib's at 100 dpi (1 pt = 100/72 px), the same
definition the simulation run's plots use, so 24 pt = 33.3 px and 32 pt = 44.4 px. Every text helper refuses a size under
MIN_BODY_PX, and titles under MIN_TITLE_PX, so the floor holds by construction (`slides.TEXT_LOG` records every size drawn).

Colors are the dataviz skill's reference palette (light mode), validated with its `validate_palette.js`:
categorical slots 1-4 pass every gate on the adjacent pairlist (worst CVD dE 11.8); orange, aqua and yellow sit under
3:1 on white, so every mark in those hues carries a direct text label (the skill's relief rule). Text is always ink,
never a series color.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from PIL import ImageFont

W, H = 1920, 1080
FPS = 30
BAND = 180                       # title band height; the picture area is 1920 x 900 below it
PIC_W, PIC_H = W, H - BAND
MARGIN = 80
PX_PER_PT = 100.0 / 72.0
MIN_BODY_PX = 34                 # 24.5 pt: the first whole pixel size over 24 pt (33.3 px)
MIN_TITLE_PX = 45                # 32.4 pt: the first over 32 pt (44.4 px)

SURFACE = "#ffffff"
INK = "#191919"
INK2 = "#666666"
GRID = "#e7e7e7"
AXIS = "#c2c2c2"
MUTED = "#b4b4b4"                # de-emphasis marks (context series in an emphasis chart)
WASH = "#f4f6f8"                 # panel fill behind tiles and table rows
# categorical slots, fixed order (never cycled)
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED = (
    "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647")
ACCENT = BLUE
BLUE_LIGHT = "#cce3fd"           # sequential step 100: the wash behind an emphasized row
# status (reserved: only where the color means good / bad, always with a word beside it)
GOOD, WARNING, SERIOUS, CRITICAL = "#0aac23", "#fbb315", "#f18a59", "#dc3c3d"

FONT_DIR = Path("/usr/share/fonts/opentype/inter")
FONTS = {"regular": "Inter-Regular.otf", "medium": "Inter-Medium.otf", "semibold": "Inter-SemiBold.otf",
         "bold": "Inter-Bold.otf"}


@lru_cache(maxsize=256)
def font(px: int, weight: str = "regular") -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / FONTS[weight]), int(px))


def pt(px: float) -> float:
    """Pixels on the frame -> matplotlib points at 100 dpi."""
    return px / PX_PER_PT


def rgb(hexcolor: str):
    h = hexcolor.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mpl_setup():
    """Matplotlib defaults for a 1920-wide picture: Inter, ink colors, hairline grid, no chart junk."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.font_manager as fm
    import matplotlib.pyplot as plt
    for f in FONTS.values():
        fm.fontManager.addfont(str(FONT_DIR / f))
    plt.rcParams.update({
        "font.family": "Inter", "font.size": pt(34), "text.color": INK,
        "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "axes.labelsize": pt(34), "axes.titlesize": pt(36),
        "axes.linewidth": 1.0, "axes.spines.top": False, "axes.spines.right": False,
        "xtick.color": INK2, "ytick.color": INK2, "xtick.labelsize": pt(34), "ytick.labelsize": pt(34),
        "xtick.major.size": 0, "ytick.major.size": 0, "xtick.major.pad": 10, "ytick.major.pad": 12,
        "grid.color": GRID, "grid.linewidth": 1.0, "grid.linestyle": "-",
        "legend.frameon": False, "legend.fontsize": pt(34),
        "figure.dpi": 100, "savefig.dpi": 100, "figure.facecolor": SURFACE, "axes.facecolor": SURFACE,
        "svg.fonttype": "none",
    })
    return plt
