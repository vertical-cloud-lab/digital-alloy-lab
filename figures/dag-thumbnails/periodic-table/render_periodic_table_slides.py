"""Slide-ready periodic tables: every element registered aluminum alloys add (slide
0, plain and with import reliance), four familiar printable Al alloys, then the
FLAIME search space that covers them, with one deliberate exception.

    0. Registered    periodic_table_slide_0_registered_elements.png
                     periodic_table_slide_0_registered_elements_nir.png
    1. AlSi10Mg      periodic_table_slide_1_alsi10mg.png
    2. Scalmalloy    periodic_table_slide_2_scalmalloy.png
    3. Al-HS1        periodic_table_slide_3_al_hs1.png
    4. 7A77.60L      periodic_table_slide_4_7a77.png
    5. Search space  periodic_table_slide_5_search_space.png

Each slide is a standard 18-column periodic table with the lanthanide and actinide
rows. Elements that are not used are plain light-gray tiles. A used element is
filled by its wt% and prints its symbol and that number. Al is the balance: it is
drawn in neutral gray, off the blue scale, and its wt% is printed on the tile.

All five slides share one colormap and one normalization, imported from
render_periodic_table_bounds.py (the strip), and the same color bar, so slide 5
reads as the envelope of slides 1-4. Slide 5 outlines (in orange) every element
that appears in any of the four alloys.

The one exception is on purpose: 7A77.60L's Zr midpoint (1.65 wt%) is above the
1 wt% Zr maximum, which shows a known printable alloy sitting just outside the
box. Slide 4 shows that Zr tile on the shared scale like any other. Slide 5 gives
Zr a dashed outline instead of a solid one, and a callout next to it, drawn over
unused (gray) tiles only. An alloy declares such elements in `exceeds`; any other
element outside the bounds, or a declared one that is not outside, is an error.

Compositions
------------
* The alloy's nominal composition, or the midpoint of its registered range where
  no nominal is listed (AlSi10Mg and Scalmalloy, as in the companion figure, and
  7A77.60L, whose HRL data sheet and Aluminum Association registration give
  ranges only).
* Intentional additions only: an element counts when the registration sets a
  minimum for it, or the source lists it as an addition. Impurity limits (Fe <=
  0.55 in EN AC-43000, the Fe and Si that Arena et al. call impurities, or Cr <
  0.1 in 7A77.60L) are neither shown nor judged.
* Al is the balance, 100 - sum(additions shown).

Slide 0 (registered elements)
-----------------------------
Each tile is the highest wt% that any active Aluminum Association registration
(Teal, Pink and Purple Sheets) allows for an element it gives a range or a
minimum, from aa_registered_element_maxima.csv (written by
extract_aa_registered_maxima.py, which documents the rule). Elements limited
only by a maximum (impurity limits) are not drawn. Values above the 12 wt% scale
get the darkest color and print their real value; the bar's last label is "12+".
The _nir version outlines in red (#C00000) every element whose 2025 U.S. net
import reliance is at least 80% in USGS MCS 2026 (element_import_reliance.csv).
A bound such as ">75" is used at its stated value; elements with no MCS figure
are not outlined and are named in the footer.

Format: 1920 x 1080 px at 144 dpi, so 2 px = 1 pt; Times New Roman; no title (the
deck supplies it). Element symbols are at least 28 pt, wt% numbers and color-bar
labels at least 20 pt. The top strip between H and He is left empty in case the
deck's title goes over the image.

Checks (the script exits non-zero if any fails):
  * every PNG is exactly 1920 x 1080 and every text uses Times New Roman;
  * font sizes meet the minimums above;
  * no two texts' ink overlaps, every tile text stays inside its tile, and no other
    text touches a tile or leaves the canvas (each text is rendered alone and its
    ink bounding box measured);
  * every filled tile's pixel color matches the color bar's pixel color at its
    value, and the strip's CMAP(NORM(value));
  * slide 5 prints every maximum in alloy_element_bounds.csv, and each alloy on
    slides 1-4 is inside those per-element bounds, except the elements it
    declares in `exceeds` (which must be outside them);
  * the slide 5 callout covers only unused tiles, and its text stays inside it;
  * AlSi10Mg and Scalmalloy match alloy_designations_vs_bounds.csv;
  * slide 0 prints every intentional element of aa_registered_element_maxima.csv
    and no impurity-only one, and red-outlines exactly the elements that
    element_import_reliance.csv marks >= 80%, with an import-reliance row (or
    an explicit "no MCS figure" row) for every plotted element.
"""

import sys
from itertools import combinations
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.font_manager as fm  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from PIL import Image  # noqa: E402

from render_periodic_table_bounds import (  # noqa: E402
    AL_MIN,
    CMAP,
    INK_PRIMARY,
    INK_SECONDARY,
    LOWER_BOUNDS,
    NORM,
    TILE_EDGE,
    UPPER_BOUNDS,
    VMAX,
    fmt_wt,
    text_color_on,
)

HERE = Path(__file__).resolve().parent
COMPANION_CSV = HERE / "alloy_designations_vs_bounds.csv"
REGISTERED_CSV = HERE / "aa_registered_element_maxima.csv"
NIR_CSV = HERE / "element_import_reliance.csv"
NIR_RED = "#C00000"  # MS&T deck red
NIR_THRESHOLD = 80.0  # % U.S. net import reliance

# ----------------------------------------------------------------------------
# Canvas: 1920 x 1080 px at 144 dpi -> 1 pt = 2 px (a 13.33 x 7.5 in slide).
# One axes covers the canvas, in pixels, y pointing down.
# ----------------------------------------------------------------------------
W_PX, H_PX = 1920, 1080
DPI = 144
FONT = "Times New Roman"

PT_SYMBOL = 28  # element symbols (>= 28 pt)
PT_NUMBER = 21  # wt% on tiles (>= 20 pt)
PT_BAR_TITLE = 22  # color-bar title (>= 20 pt)
PT_BAR_LABEL = 21  # color-bar tick labels and the Al key (>= 20 pt)
PT_LEGEND = 21  # slide 5 outline legend
PT_NOTE = 21  # slide 5 callout next to an element above its maximum
PT_SOURCE = 14  # source line, small, bottom-left corner
MIN_PT = {"symbol": 28, "number": 20, "bar": 20, "legend": 20, "note": 20,
          "source": 12}

# Tile grid: 18 columns x 7 periods, then the f-block rows (La-Lu, Ac-Lr) under
# groups 3-17 after a small gap.
PITCH_X, PITCH_Y = 105, 108
GAP = 6
TILE_W, TILE_H = PITCH_X - GAP, PITCH_Y - GAP
LEFT = (W_PX - (18 * PITCH_X - GAP)) / 2  # 18 px each side
TOP = 12
F_GAP = 16

UNUSED_FILL = "#e8e8e8"  # plain light gray
AL_FILL = "#5a5a5a"  # neutral gray: Al is the balance, off the blue scale
AL_EDGE = "#3d3d3d"
OUTLINE = "#f47230"  # slide 5: element appears in one of the four alloys
OUTLINE_LW_PX = 5
# Slide 5: an element above its maximum in one alloy. Same orange (it is still in
# the alloys), dashed instead of solid. Dash and gap in px.
EXCEED_DASH_PX = (13, 7)
NOTE_GAP_PX = 14  # gap between the outlined tile and its callout box
NOTE_PAD_X = 14  # minimum text inset inside the callout box
BAR_EDGE = "#c2c2c2"
SHOW_UNUSED_SYMBOLS = False  # True prints faint symbols on the gray tiles

# Symbol rows, period 1-7 (None = no tile; "*" = f-block placeholder).
PERIODS = [
    ["H"] + [None] * 16 + ["He"],
    ["Li", "Be"] + [None] * 10 + ["B", "C", "N", "O", "F", "Ne"],
    ["Na", "Mg"] + [None] * 10 + ["Al", "Si", "P", "S", "Cl", "Ar"],
    "K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr".split(),
    "Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe".split(),
    "Cs Ba * Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn".split(),
    "Fr Ra * Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og".split(),
]
LANTHANIDES = "La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu".split()
ACTINIDES = "Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr".split()


def tile_positions():
    """{key: (x, y)} top-left pixel of every tile; placeholders keyed '*6', '*7'."""
    pos = {}
    for p, row in enumerate(PERIODS):
        for g, sym in enumerate(row):
            if sym is None:
                continue
            key = f"*{p + 1}" if sym == "*" else sym
            pos[key] = (LEFT + g * PITCH_X, TOP + p * PITCH_Y)
    y_f = TOP + 7 * PITCH_Y + F_GAP
    for row_i, row in enumerate((LANTHANIDES, ACTINIDES)):
        for i, sym in enumerate(row):
            pos[sym] = (LEFT + (2 + i) * PITCH_X, y_f + row_i * PITCH_Y)
    return pos


POS = tile_positions()
assert len([k for k in POS if not k.startswith("*")]) == 118

# Color bar in the empty block above the transition metals (groups 3-12,
# periods 2-3). Row 1 between H and He stays empty for a deck title.
BAR_X0, BAR_X1 = 270, 930
BAR_Y0, BAR_Y1 = 180, 218
BAR_TITLE_BASELINE = 166
TICK_LEN = 8
TICK_LABEL_BASELINE = 260
BAR_TICKS = [0, 2, 4, 6, 8, 10, 12]
AL_KEY_X0, AL_KEY_X1 = 985, 1055  # Al key swatch, right of the bar's 12 end
AL_KEY_LABEL_X = 1067  # 'balance', right of the swatch, on the bar's line
LEGEND_BASELINE = 314
# 7A77.60L's Zr is shown only on slides 4 and 5; nothing else on the grid moves.

# ----------------------------------------------------------------------------
# Alloys (wt%). `ranges`: registered (min, max) of each intentional addition.
# AlSi10Mg and Scalmalloy are the same values as the companion figure.
# ----------------------------------------------------------------------------
ADDITIONS_NOTE = (
    "Intentional additions only; impurities and impurity limits are not shown. "
    "Al is the balance: 100 − the additions shown."
)
ALLOYS = [
    dict(
        key="alsi10mg", name="AlSi10Mg",
        nominal={"Si": 10.0, "Mg": 0.33},
        ranges={"Si": (9.0, 11.0), "Mg": (0.20, 0.45)},
        source=[
            "Composition: EN 1706, EN AC-43000 (AlSi10Mg): Si 9.0–11.0, "
            "Mg 0.20–0.45 wt%. No nominal is listed, so the tiles show the "
            "midpoints (Mg 0.325 → 0.33).",
            ADDITIONS_NOTE,
        ],
    ),
    dict(
        key="scalmalloy", name="Scalmalloy",
        nominal={"Mg": 4.7, "Sc": 0.76, "Mn": 0.45, "Zr": 0.30},
        ranges={"Mg": (4.50, 4.90), "Sc": (0.68, 0.84), "Mn": (0.20, 0.70),
                "Zr": (0.20, 0.40)},
        source=[
            "Composition: Scalmalloy powder spec, Nikon SLM Solutions data sheet: "
            "Mg 4.50–4.90, Sc 0.68–0.84, Mn 0.20–0.70, "
            "Zr 0.20–0.40 wt%. Tiles show the midpoints.",
            ADDITIONS_NOTE,
        ],
    ),
    dict(
        key="al_hs1", name="Al-HS1",
        nominal={"Mn": 5.0, "Cr": 0.8, "Zr": 0.6},
        ranges=None,
        source=[
            "Composition: Al-HS1 (Höganäs forAM®), Arena et al., "
            "Appl. Sci. 14, 4647 (2024), Table 1, doi:10.3390/app14114647.",
            "Intentional additions only: Fe 0.17 and Si 0.24 wt%, listed there as "
            "impurities, are not shown. Al is the balance: 100 − the additions shown.",
        ],
    ),
    dict(
        key="7a77", name="7A77.60L",
        nominal={"Zn": 5.3, "Mg": 2.35, "Cu": 1.6, "Zr": 1.65},
        ranges={"Zn": (4.5, 6.1), "Mg": (1.8, 2.9), "Cu": (1.1, 2.1),
                "Zr": (0.5, 2.8)},
        # Zr 1.65 > the 1 wt% Zr maximum: kept on purpose (see the docstring).
        exceeds={"Zr"},
        source=[
            "Composition: 7A77.60L (HRL Laboratories), HRL 7A77 data sheet and "
            "Aluminum Association registration: Zn 4.5–6.1, Mg 1.8–2.9, "
            "Cu 1.1–2.1, Zr 0.5–2.8 wt%.",
            "No nominal is listed, so the tiles show the midpoints. Cr (< 0.1 wt%) "
            "is an impurity-level limit and is not shown. "
            "Al is the balance: 100 − the additions shown.",
        ],
    ),
]
SEARCH_SOURCE = [
    "Search space: FLAIME per-element bounds (issue 71, alloy_element_bounds.csv). "
    "Each element is searched from 0 wt% up to the value on its tile.",
    f"Al is the balance, at least {fmt_wt(AL_MIN)} wt%. AlSi10Mg, Scalmalloy and "
    "Al-HS1 are inside these bounds, and so is 7A77.60L except for Zr "
    "(1.65 wt%, dashed outline).",
]


def fmt_alloy_wt(v: float) -> str:
    """10.0 -> '10', 0.33 -> '0.33', 4.7 -> '4.7'."""
    return f"{v:g}"


def fmt_al(v: float) -> str:
    return f"{v:.1f}"


# ----------------------------------------------------------------------------
# Drawing
# ----------------------------------------------------------------------------
def new_canvas():
    plt.rcParams["font.family"] = FONT
    plt.rcParams["mathtext.fontset"] = "custom"
    fig = plt.figure(figsize=(W_PX / DPI, H_PX / DPI), dpi=DPI, facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_autoscale_on(False)
    ax.set_xlim(0, W_PX)
    ax.set_ylim(H_PX, 0)
    ax.axis("off")
    return fig, ax


def px_to_pt(px: float) -> float:
    return px * 72.0 / DPI


def draw_tile(ax, key, fill, edge, texts, tiles, symbol=None, number=None,
              ink=INK_PRIMARY, number_ink=None, lw_px=1.5):
    x, y = POS[key]
    ax.add_patch(Rectangle((x, y), TILE_W, TILE_H, facecolor=fill,
                           edgecolor=edge if edge else fill,
                           linewidth=px_to_pt(lw_px) if edge else 0, zorder=2))
    tiles[key] = dict(rect=(x, y, x + TILE_W, y + TILE_H), fill=fill)
    cx = x + TILE_W / 2
    if symbol is not None:
        t = ax.text(cx, y + 45, symbol, ha="center", va="baseline",
                    fontsize=PT_SYMBOL, fontweight="bold", color=ink, zorder=4)
        texts.append(dict(artist=t, role="symbol", tile=key))
    if number is not None:
        t = ax.text(cx, y + TILE_H - 9, number, ha="center", va="baseline",
                    fontsize=PT_NUMBER, color=number_ink or ink, zorder=4)
        texts.append(dict(artist=t, role="number", tile=key))


def dashes(lw_px):
    """Dash pattern for a patch: matplotlib scales dashes by the linewidth."""
    return (0, tuple(d / lw_px for d in EXCEED_DASH_PX))


def draw_outline(ax, key, dashed=False, color=OUTLINE):
    x, y = POS[key]
    # Drawn in the gap around the tile (the tile's text keeps its full margin);
    # it stops 1 px short of the neighbouring tile.
    off = OUTLINE_LW_PX / 2
    ax.add_patch(Rectangle((x - off, y - off), TILE_W + 2 * off, TILE_H + 2 * off,
                           facecolor="none", edgecolor=color,
                           linewidth=px_to_pt(OUTLINE_LW_PX), zorder=3,
                           joinstyle="miter", capstyle="butt",
                           linestyle=dashes(OUTLINE_LW_PX) if dashed else "solid"))


def draw_exceed_note(ax, texts, notes, key, lines):
    """Callout to the right of tile `key`, over the unused tiles beside it.

    A short solid connector joins the tile's dashed outline to a white box with
    the same dashed edge. Returns nothing; records the box in `notes` and the
    texts (role 'note', each bound to stay inside the box) in `texts`.
    """
    x, y = POS[key]
    off = OUTLINE_LW_PX
    bx0 = x + TILE_W + off + NOTE_GAP_PX
    by0, by1 = y + 3, y + TILE_H - 3
    baselines = [y + 45, y + 86]
    arts = []
    for line, base in zip(lines, baselines):
        t = ax.text(bx0, base, line, ha="center", va="baseline",
                    fontsize=PT_NOTE, color=INK_PRIMARY, zorder=6)
        arts.append(t)
    # Width: the widest line plus padding, then out to the right edge of the
    # tile column it ends in, so the box lines up with the grid. Text centered.
    fig = ax.figure
    fig.canvas.draw()
    inv = ax.transData.inverted()
    width = max(np.ptp(inv.transform(a.get_window_extent().get_points())[:, 0])
                for a in arts)
    need = bx0 + width + 2 * NOTE_PAD_X
    col = int(np.ceil((need - LEFT - TILE_W) / PITCH_X))
    bx1 = LEFT + col * PITCH_X + TILE_W
    for a in arts:
        a.set_x((bx0 + bx1) / 2)
    box = (bx0, by0, bx1, by1)
    ax.add_patch(Rectangle((bx0, by0), bx1 - bx0, by1 - by0, facecolor="white",
                           edgecolor=OUTLINE, linewidth=px_to_pt(3), zorder=5,
                           joinstyle="miter", capstyle="butt",
                           linestyle=dashes(3)))
    ym = y + TILE_H / 2
    ax.plot([x + TILE_W + off / 2, bx0], [ym, ym], color=OUTLINE,
            linewidth=px_to_pt(3), solid_capstyle="butt", zorder=5)
    for a in arts:
        texts.append(dict(artist=a, role="note", inside=box))
    notes.append(dict(key=key, rect=box))


def draw_color_bar(ax, texts, title, over=False):
    """over=True: values above VMAX are drawn at the top color; the last label
    reads e.g. '12+'."""
    grad = np.linspace(0.0, VMAX, 1341)[None, :]
    ax.imshow(grad, extent=(BAR_X0, BAR_X1, BAR_Y1, BAR_Y0), cmap=CMAP, norm=NORM,
              aspect="auto", interpolation="nearest", zorder=2)
    ax.add_patch(Rectangle((BAR_X0, BAR_Y0), BAR_X1 - BAR_X0, BAR_Y1 - BAR_Y0,
                           facecolor="none", edgecolor=BAR_EDGE,
                           linewidth=px_to_pt(1.5), zorder=3))
    t = ax.text(BAR_X0, BAR_TITLE_BASELINE, title, ha="left", va="baseline",
                fontsize=PT_BAR_TITLE, fontweight="bold", color=INK_PRIMARY)
    texts.append(dict(artist=t, role="bar"))
    for v in BAR_TICKS:
        x = bar_x(v)
        ax.plot([x, x], [BAR_Y1, BAR_Y1 + TICK_LEN], color=INK_SECONDARY,
                linewidth=px_to_pt(2), solid_capstyle="butt", zorder=3)
        label = fmt_wt(v) + ("+" if over and v == VMAX else "")
        t = ax.text(x, TICK_LABEL_BASELINE, label, ha="center", va="baseline",
                    fontsize=PT_BAR_LABEL, color=INK_PRIMARY)
        texts.append(dict(artist=t, role="bar"))
    # Al key: a swatch of the Al tile's gray just past the 12 end, off the scale.
    ax.add_patch(Rectangle((AL_KEY_X0, BAR_Y0), AL_KEY_X1 - AL_KEY_X0,
                           BAR_Y1 - BAR_Y0, facecolor=AL_FILL, edgecolor=AL_EDGE,
                           linewidth=px_to_pt(1.5), zorder=2))
    t = ax.text((AL_KEY_X0 + AL_KEY_X1) / 2, BAR_Y1 - 6, "Al", ha="center",
                va="baseline", fontsize=PT_BAR_LABEL, fontweight="bold",
                color="white", zorder=4)
    texts.append(dict(artist=t, role="bar", inside=(AL_KEY_X0, BAR_Y0, AL_KEY_X1, BAR_Y1)))
    t = ax.text(AL_KEY_LABEL_X, BAR_Y1 - 6, "balance", ha="left", va="baseline",
                fontsize=PT_BAR_LABEL, color=INK_PRIMARY)
    texts.append(dict(artist=t, role="bar"))


def bar_x(v: float) -> float:
    return BAR_X0 + (BAR_X1 - BAR_X0) * float(NORM(v))


def draw_source(ax, texts, lines):
    for i, line in enumerate(lines):
        t = ax.text(LEFT, 1032 + 34 * i, line, ha="left", va="baseline",
                    fontsize=PT_SOURCE, color=INK_SECONDARY)
        texts.append(dict(artist=t, role="source"))


def render_slide(values, al_label, bar_title, source_lines, outline=(),
                 legend=None, exceed=None, outline_color=OUTLINE, bar_over=False):
    """values: {element: wt%} for the filled tiles (not Al).

    exceed: {element: [note lines]} -- outlined dashed, with a callout.
    """
    exceed = exceed or {}
    fig, ax = new_canvas()
    texts, tiles, notes = [], {}, []
    for key in POS:
        if key == "Al":
            draw_tile(ax, key, AL_FILL, AL_EDGE, texts, tiles, symbol="Al",
                      number=al_label, ink="white")
        elif key in values:
            v = values[key]
            fill = CMAP(NORM(min(v, VMAX)))
            draw_tile(ax, key, fill, TILE_EDGE, texts, tiles, symbol=key,
                      number=fmt_alloy_wt(v), ink=text_color_on(fill))
            tiles[key]["value"] = v
        else:
            draw_tile(ax, key, UNUSED_FILL, None, texts, tiles)
            if SHOW_UNUSED_SYMBOLS and not key.startswith("*"):
                x, y = POS[key]
                ax.text(x + TILE_W / 2, y + 45, key, ha="center", va="baseline",
                        fontsize=PT_SYMBOL, fontweight="bold", color="#c4c4c4")
    for key in outline:
        draw_outline(ax, key, dashed=key in exceed, color=outline_color)
    for key, lines in exceed.items():
        draw_exceed_note(ax, texts, notes, key, lines)
    draw_color_bar(ax, texts, bar_title, over=bar_over)
    if outline:
        lx0, lx1 = BAR_X0, BAR_X0 + 52
        ly0, ly1 = LEGEND_BASELINE - 28, LEGEND_BASELINE + 2
        ax.add_patch(Rectangle((lx0, ly0), lx1 - lx0, ly1 - ly0, facecolor=UNUSED_FILL,
                               edgecolor=outline_color, linewidth=px_to_pt(OUTLINE_LW_PX),
                               zorder=3))
        t = ax.text(lx1 + 14, LEGEND_BASELINE, legend,
                    ha="left", va="baseline", fontsize=PT_LEGEND, color=INK_PRIMARY)
        texts.append(dict(artist=t, role="legend"))
    draw_source(ax, texts, source_lines)
    ax.set_xlim(0, W_PX)
    ax.set_ylim(H_PX, 0)
    return fig, ax, texts, tiles, notes


# ----------------------------------------------------------------------------
# Checks
# ----------------------------------------------------------------------------
def rgb_buffer(fig):
    fig.canvas.draw()
    return np.asarray(fig.canvas.buffer_rgba())[..., :3].astype(int).copy()


def ink_boxes(fig, texts):
    """Render each text alone; return its ink bounding box (x0, y0, x1, y1) in px."""
    for t in texts:
        t["artist"].set_visible(False)
    base = rgb_buffer(fig)
    for t in texts:
        t["artist"].set_visible(True)
        img = rgb_buffer(fig)
        t["artist"].set_visible(False)
        ys, xs = np.nonzero(np.abs(img - base).max(axis=2) > 24)
        t["ink"] = None if len(xs) == 0 else (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    for t in texts:
        t["artist"].set_visible(True)


def overlaps(a, b, pad=0):
    return not (a[2] + pad <= b[0] or b[2] + pad <= a[0] or
                a[3] + pad <= b[1] or b[3] + pad <= a[1])


def check_slide(name, fig, texts, tiles, expected_numbers, problems, notes=()):
    # Fonts and sizes.
    for t in texts:
        art = t["artist"]
        path = fm.findfont(art.get_fontproperties(), fallback_to_default=False)
        if "times" not in Path(path).name.lower():
            problems.append(f"{name}: '{art.get_text()}' renders in {Path(path).name}")
        if art.get_fontsize() < MIN_PT[t["role"]]:
            problems.append(f"{name}: '{art.get_text()}' is {art.get_fontsize()} pt, "
                            f"below {MIN_PT[t['role']]} pt for {t['role']}")
    # Printed numbers.
    for key, want in expected_numbers.items():
        got = [t["artist"].get_text() for t in texts
               if t.get("tile") == key and t["role"] == "number"]
        if got != [want]:
            problems.append(f"{name}: tile {key} prints {got}, expected {want!r}")
    # Ink collisions.
    ink_boxes(fig, texts)
    tile_rects = {k: v["rect"] for k, v in tiles.items()}
    bar_rects = [(BAR_X0, BAR_Y0, BAR_X1, BAR_Y1), (AL_KEY_X0, BAR_Y0, AL_KEY_X1, BAR_Y1)]
    for t in texts:
        label = f"{name}: '{t['artist'].get_text()[:40]}'"
        box = t["ink"]
        if box is None:
            problems.append(f"{label} has no ink")
            continue
        if box[0] < 4 or box[1] < 4 or box[2] > W_PX - 4 or box[3] > H_PX - 4:
            problems.append(f"{label} runs off the canvas: {box}")
        if "tile" in t:
            x0, y0, x1, y1 = tile_rects[t["tile"]]
            inset = (x0 + 4, y0 + 4, x1 - 4, y1 - 4)
            if not (box[0] >= inset[0] and box[1] >= inset[1] and
                    box[2] <= inset[2] and box[3] <= inset[3]):
                problems.append(f"{label} leaves its tile {t['tile']}: ink {box}, "
                                f"tile {tile_rects[t['tile']]}")
        elif "inside" in t:
            x0, y0, x1, y1 = t["inside"]
            if not (box[0] >= x0 + 2 and box[1] >= y0 + 2 and box[2] <= x1 - 2 and
                    box[3] <= y1 - 2):
                problems.append(f"{label} leaves its swatch: ink {box}")
        else:
            for k, r in tile_rects.items():
                if overlaps(box, r, pad=6):
                    problems.append(f"{label} touches tile {k}")
            for r in bar_rects:
                if overlaps(box, r, pad=4):
                    problems.append(f"{label} touches the color bar")
    # A callout may sit only on unused tiles, clear of every used tile and its
    # outline (outlines reach OUTLINE_LW_PX outside the tile), and on the canvas.
    for n in notes:
        r = n["rect"]
        if r[0] < 4 or r[1] < 4 or r[2] > W_PX - 4 or r[3] > H_PX - 4:
            problems.append(f"{name}: callout for {n['key']} runs off the canvas: {r}")
        for k, tile in tiles.items():
            if tile["fill"] != UNUSED_FILL and overlaps(r, tile["rect"],
                                                        pad=OUTLINE_LW_PX + 1):
                problems.append(f"{name}: callout for {n['key']} covers used tile {k}")
        for t in texts:
            if t.get("inside") != r and t["ink"] is not None and \
                    overlaps(t["ink"], r, pad=4):
                problems.append(f"{name}: callout for {n['key']} covers "
                                f"'{t['artist'].get_text()[:30]}'")
    for a, b in combinations(texts, 2):
        if a["ink"] is None or b["ink"] is None:
            continue
        if overlaps(a["ink"], b["ink"], pad=4):
            problems.append(f"{name}: '{a['artist'].get_text()[:30]}' and "
                            f"'{b['artist'].get_text()[:30]}' collide: {a['ink']} {b['ink']}")
    # Tile colors against the bar and the strip's colormap.
    img = rgb_buffer(fig)
    if img.shape[:2] != (H_PX, W_PX):
        problems.append(f"{name}: canvas is {img.shape[1]}x{img.shape[0]}")
    bar_y = int((BAR_Y0 + BAR_Y1) / 2)
    rows = []
    for key, tile in tiles.items():
        if "value" not in tile:
            continue
        v = tile["value"]
        x0, y0, _, _ = tile["rect"]
        tile_px = np.median(img[int(y0) + 5:int(y0) + 8, int(x0) + 5:int(x0) + 8]
                            .reshape(-1, 3), axis=0)
        bx = min(max(bar_x(v), BAR_X0 + 3), BAR_X1 - 3)
        bar_px = np.median(img[bar_y - 1:bar_y + 2, int(round(bx)) - 1:int(round(bx)) + 2]
                           .reshape(-1, 3), axis=0)
        want = np.round(np.array(CMAP(NORM(min(v, VMAX)))[:3]) * 255)
        d_bar = float(np.abs(tile_px - bar_px).max())
        d_map = float(np.abs(tile_px - want).max())
        ok = d_bar <= 12 and d_map <= 3
        rows.append((key, v, tuple(int(c) for c in tile_px),
                     tuple(int(c) for c in bar_px), d_bar, d_map, ok))
        if not ok:
            problems.append(f"{name}: tile {key} ({v}) color {tile_px} vs bar {bar_px} "
                            f"vs CMAP {want}")
    print(f"  {'El':<3} {'wt%':>5}  {'tile RGB':<16}{'bar RGB':<16}{'|d| bar':>7}{'|d| map':>8}")
    for key, v, tp, bp, db, dm, ok in sorted(rows, key=lambda r: -r[1]):
        print(f"  {key:<3} {fmt_wt(v):>5}  {str(tp):<16}{str(bp):<16}{db:7.1f}{dm:8.1f}"
              f"  {'OK' if ok else 'MISMATCH'}")
    return rows


def check_inputs(problems):
    comp = pd.read_csv(COMPANION_CSV)
    for a in ALLOYS:
        for el, v in a["nominal"].items():
            if el not in UPPER_BOUNDS:
                problems.append(f"{a['name']}: {el} is not in the bounds CSV")
                continue
            if a["ranges"]:
                lo, hi = a["ranges"][el]
                if not lo <= v <= hi:
                    problems.append(f"{a['name']} {el}: {v} outside {lo}-{hi}")
            inside = LOWER_BOUNDS[el] <= v <= UPPER_BOUNDS[el]
            declared = el in a.get("exceeds", ())
            if not inside and not declared:
                problems.append(f"{a['name']} {el} = {v} is outside the search bounds "
                                f"0-{fmt_wt(UPPER_BOUNDS[el])}; slide 5 would not cover it")
            if inside and declared:
                problems.append(f"{a['name']} {el} = {v} is declared in `exceeds` but "
                                f"is inside 0-{fmt_wt(UPPER_BOUNDS[el])}")
        for el in a.get("exceeds", ()):
            if el not in a["nominal"]:
                problems.append(f"{a['name']}: `exceeds` names {el}, not an addition")
        al = 100.0 - sum(a["nominal"].values())
        if al < AL_MIN:
            problems.append(f"{a['name']}: Al {al:.2f} < {AL_MIN}")
        rows = comp[comp["alloy"] == a["name"]]
        if len(rows):
            theirs = {r.element: r.nominal_wt_pct for r in rows.itertuples()
                      if r.element != "Al"}
            if theirs != a["nominal"]:
                problems.append(f"{a['name']}: {a['nominal']} differs from the companion "
                                f"CSV {theirs}")


REGISTERED_SOURCE = [
    "Data: active Aluminum Association registrations: Teal Sheets (wrought, 2018 + "
    "addenda), Pink Sheets (castings and ingot, 2025), Purple Sheets (powders, 2022).",
    "Each tile: the highest wt% any registered alloy allows for an element it gives a "
    "range or minimum. Max-only impurity limits are not shown. 12+: above the scale.",
]


def registered_slides(problems):
    """Slide 0, plain and with >= 80% import reliance outlined, plus its checks."""
    reg = pd.read_csv(REGISTERED_CSV)
    values = {r.element: float(r.max_wt_pct) for r in reg.itertuples()
              if r.kind == "intentional"}
    impurity = sorted(r.element for r in reg.itertuples() if r.kind == "impurity_only")
    for el in list(values) + impurity:
        if el not in POS:
            problems.append(f"slide 0: {el} has no tile")
    if "Al" in values or "Al" in impurity:
        problems.append("slide 0: Al is listed as an addition")
    nir = pd.read_csv(NIR_CSV, dtype=str, keep_default_na=False)
    nir_rows = {r.element: r for r in nir.itertuples()}
    red, no_figure, bounds = [], [], []
    for el in sorted(values) + ["Al"]:
        r = nir_rows.get(el)
        if r is None:
            problems.append(f"slide 0: {el} has no row in {NIR_CSV.name}")
            continue
        if r.nir_used_pct == "":
            no_figure.append(el)
            if r.ge_80 == "True":
                problems.append(f"slide 0: {el} has no MCS figure but ge_80 is True")
            continue
        v = float(r.nir_used_pct)
        if (v >= NIR_THRESHOLD) != (r.ge_80 == "True"):
            problems.append(f"slide 0: {el} ge_80={r.ge_80} disagrees with {v}%")
        if r.nir_2025_reported[:1] in "<>":
            bounds.append(f"{el} {r.nir_2025_reported.split()[0]}")
        if v >= NIR_THRESHOLD and el != "Al":
            red.append(el)
    bounds.sort(key=lambda b: -float(b.split()[-1].strip("<>")))
    extra = sorted(set(nir_rows) - set(values) - {"Al"})
    if extra:
        problems.append(f"slide 0: {NIR_CSV.name} has rows for unplotted {extra}")
    count = len(values) + 1
    print(f"Slide 0: {len(values)} intentional additions + Al = {count} tiles; "
          f"{len(impurity)} more as max-only limits ({', '.join(impurity)}), not drawn.")
    print(f"  >= {NIR_THRESHOLD:g}% import reliance: {', '.join(red)}; "
          f"bounds used as stated: {', '.join(bounds)}; no MCS figure: "
          f"{', '.join(no_figure)}")
    nir_source = [
        "Data: Aluminum Association registrations of active alloys (Teal Sheets 2018 "
        "and addenda, Pink 2025, Purple 2022): highest wt% given as a range or minimum.",
        f"Red: 2025 U.S. net import reliance ≥ {NIR_THRESHOLD:g}% (USGS MCS 2026). "
        "Bounds count as stated: " + ", ".join(bounds) + " are not red. "
        "No MCS figure: " + ", ".join(no_figure) + ".",
    ]
    expected = {**{el: fmt_alloy_wt(v) for el, v in values.items()}, "Al": "bal."}
    common = dict(values=values, al_label="bal.", bar_title="Highest wt% registered",
                  expected=expected, exceed=None, bar_over=True)
    return [
        dict(out=HERE / "periodic_table_slide_0_registered_elements.png",
             name="Registered elements", source=REGISTERED_SOURCE, outline=(),
             legend=None, outline_color=OUTLINE, **common),
        dict(out=HERE / "periodic_table_slide_0_registered_elements_nir.png",
             name="Registered elements, import reliance", source=nir_source,
             outline=red, outline_color=NIR_RED,
             legend=f"≥ {NIR_THRESHOLD:g}% U.S. net import reliance (USGS MCS 2026)",
             **common),
    ]


def main():
    problems = []
    check_inputs(problems)
    union = sorted({el for a in ALLOYS for el in a["nominal"]} | {"Al"})
    names = [a["name"] for a in ALLOYS]
    legend = "In " + ", ".join(names[:-1]) + " or " + names[-1]
    exceed = {}
    for a in ALLOYS:
        for el in sorted(a.get("exceeds", ())):
            assert el not in exceed, f"{el} exceeds in more than one alloy"
            exceed[el] = [f"{a['name']}: {fmt_alloy_wt(a['nominal'][el])} wt%",
                          "above this maximum"]
    slides = registered_slides(problems)
    for i, a in enumerate(ALLOYS, start=1):
        al = 100.0 - sum(a["nominal"].values())
        slides.append(dict(
            out=HERE / f"periodic_table_slide_{i}_{a['key']}.png", name=a["name"],
            values=a["nominal"], al_label=fmt_al(al), bar_title="Nominal wt%",
            source=a["source"], outline=(), legend=None, exceed=None,
            expected={**{el: fmt_alloy_wt(v) for el, v in a["nominal"].items()},
                      "Al": fmt_al(al)},
        ))
    search = {el: v for el, v in UPPER_BOUNDS.items() if el != "Al"}
    al_label = f"≥{fmt_wt(AL_MIN)}"
    slides.append(dict(
        out=HERE / f"periodic_table_slide_{len(ALLOYS) + 1}_search_space.png",
        name="Search space",
        values=search, al_label=al_label, bar_title="Maximum wt% searched",
        source=SEARCH_SOURCE, outline=union, legend=legend, exceed=exceed,
        expected={**{el: fmt_wt(v) for el, v in search.items()}, "Al": al_label},
    ))
    for s in slides:
        print(f"{s['name']}: {s['out'].name}")
        fig, ax, texts, tiles, notes = render_slide(
            s["values"], s["al_label"], s["bar_title"], s["source"], s["outline"],
            s["legend"], s["exceed"], s.get("outline_color", OUTLINE),
            s.get("bar_over", False))
        check_slide(s["name"], fig, texts, tiles, s["expected"], problems, notes)
        fig.savefig(s["out"], dpi=DPI, facecolor="white")
        plt.close(fig)
        with Image.open(s["out"]) as im:  # opaque RGB for slide software
            rgb = im.convert("RGB")
        rgb.save(s["out"], optimize=True)
        if rgb.size != (W_PX, H_PX):
            problems.append(f"{s['out'].name} is {rgb.size}, not {(W_PX, H_PX)}")
    print(f"Outlined on slide {len(ALLOYS) + 1}:", ", ".join(union),
          "| dashed (above its maximum):", ", ".join(exceed) or "none")
    if problems:
        print("\nPROBLEMS:")
        for p in problems:
            print(" -", p)
        sys.exit(1)
    print("All checks passed.")


if __name__ == "__main__":
    main()
