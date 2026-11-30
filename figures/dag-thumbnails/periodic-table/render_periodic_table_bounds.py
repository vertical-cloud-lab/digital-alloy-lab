"""Render the FLAIME composition-design-space thumbnail for DAG node inp_c.

Single-row 1xN strip of element tiles, one per non-Al element, sorted by the
maximum wt% the search allows for that element, highest (left) to lowest (right).
Each tile prints that maximum and is colored by it. Every element is searched
from 0 wt% up to its maximum; Al is the balance (at least 85 wt%).

The tiles and the color bar share one colormap and one normalization. Until
2026-11-30 the tiles used the colormap and the color bar used its reverse, with
the bar's axis inverted on top of that, so the two ran in opposite directions
(Si, at 12 wt%, showed the color the bar gave 0.1 wt%). The cyclic "twilight"
map was also replaced by a one-hue sequential ramp, light (0 wt%) to dark
(12 wt%), because twilight gets darker and then lighter again, so lightness
could not tell a reader which end is high.

`check_rendered_tiles()` reads every tile back from the rendered image and
checks it against alloy_element_bounds.csv: the printed number, and the tile's
pixel color against the color bar's pixel color at that value. The script exits
non-zero if any tile disagrees.

Source data: ./alloy_element_bounds.csv  (FLAIME bounds, issue #71 / PR #72)
Output PNG : ./periodic_table_bounds.png  (consumed by figures/flaime_pipeline_dag.py inp_c)
Companion  : ./render_alloy_designations_vs_bounds.py (familiar alloys vs these bounds)
"""

import sys
from pathlib import Path
from typing import Dict, List

import matplotlib

matplotlib.use("Agg")
import matplotlib.colors as mcolors  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.cm import ScalarMappable  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

HERE = Path(__file__).resolve().parent
BOUNDS_PATH = HERE / "alloy_element_bounds.csv"
OUT_PATH = HERE / "periodic_table_bounds.png"

UPPER_COL = "Recommended upper bound (wt%)"
LOWER_COL = "Lower bound (wt%)"

# One-hue sequential ramp (blue, steps 100 -> 700), light = low, dark = high.
SEQ_RAMP = [
    "#cce3fd", "#b6d5f8", "#9dc8f7", "#84b9f3", "#6aabf1", "#519ced", "#338ced",
    "#257de0", "#2370cd", "#1b64be", "#1757ac", "#0f4a96", "#0e3d7e",
]
CMAP = LinearSegmentedColormap.from_list("max_wt_pct", SEQ_RAMP, N=256)

INK_PRIMARY = "#191919"
INK_SECONDARY = "#666666"
TILE_EDGE = "#9dc8f7"  # hairline ring so the palest tiles still read as tiles


def load_bounds(path: Path = BOUNDS_PATH):
    df = pd.read_csv(path)
    upper = df.set_index("Element")[UPPER_COL].astype(float).to_dict()
    lower = df.set_index("Element")[LOWER_COL].astype(float).to_dict()
    return upper, lower


UPPER_BOUNDS, LOWER_BOUNDS = load_bounds()
AL_MIN = LOWER_BOUNDS["Al"]
ELEMENTS: List[str] = sorted(
    [el for el in UPPER_BOUNDS if el != "Al"], key=lambda e: -UPPER_BOUNDS[e]
)
VMAX = max(UPPER_BOUNDS[e] for e in ELEMENTS)
NORM = mcolors.Normalize(vmin=0.0, vmax=VMAX)


def fmt_wt(v: float) -> str:
    """12.0 -> '12', 0.8 -> '0.8', 0.0 -> '0'."""
    return f"{v:g}"


def _rel_luminance(rgb) -> float:
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (lin(c) for c in rgb[:3])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def text_color_on(fill) -> str:
    """Whichever of white / primary ink has the higher WCAG contrast on `fill`."""
    lum = _rel_luminance(fill)
    c_white = 1.05 / (lum + 0.05)
    c_ink = (lum + 0.05) / (_rel_luminance(mcolors.to_rgb(INK_PRIMARY)) + 0.05)
    return "white" if c_white >= c_ink else INK_PRIMARY


def tile_color(val: float):
    return CMAP(NORM(val))


CELL = 1.0
GAP = 0.08


def render():
    n = len(ELEMENTS)
    strip_w = n * CELL + (n - 1) * GAP

    fig = plt.figure(figsize=(18, 3.9))
    # Tiles axes (data units: one tile = 1 x 1) and colour-bar axes above it.
    ax = fig.add_axes([0.02, 0.06, 0.96, 0.46])
    ax.set_xlim(-0.05, strip_w + 0.05)
    ax.set_ylim(-0.02, CELL + 0.02)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")

    tiles: Dict[str, dict] = {}
    for i, el in enumerate(ELEMENTS):
        x = i * (CELL + GAP)
        val = UPPER_BOUNDS[el]
        fill = tile_color(val)
        ink = text_color_on(fill)
        patch = plt.Rectangle(
            (x, 0.0), CELL, CELL, facecolor=fill, edgecolor=TILE_EDGE, linewidth=0.8
        )
        ax.add_patch(patch)
        ax.text(x + CELL / 2, 0.60, el, ha="center", va="center", fontsize=22,
                color=ink, fontweight="bold")
        label = ax.text(x + CELL / 2, 0.22, fmt_wt(val), ha="center", va="center",
                        fontsize=15, color=ink)
        tiles[el] = {"patch": patch, "label": label, "value": val, "fill": fill}

    # Colour bar: same CMAP and NORM as the tiles, spanning the tile strip, axis
    # inverted so it reads high (left) -> low (right) like the tiles below it.
    fig.canvas.draw()
    pos = ax.get_position()
    x0_fig = pos.x0 + (0 - ax.get_xlim()[0]) / np.ptp(ax.get_xlim()) * pos.width
    x1_fig = pos.x0 + (strip_w - ax.get_xlim()[0]) / np.ptp(ax.get_xlim()) * pos.width
    cbar_ax = fig.add_axes([x0_fig, pos.y1 + 0.13, x1_fig - x0_fig, 0.07])
    cbar = fig.colorbar(
        ScalarMappable(norm=NORM, cmap=CMAP), cax=cbar_ax, orientation="horizontal"
    )
    cbar.outline.set_edgecolor("#c2c2c2")
    cbar_ax.set_xlim(VMAX, 0.0)  # invert: 12 on the left, 0 on the right

    unique_vals = sorted({UPPER_BOUNDS[e] for e in ELEMENTS})
    ticks = sorted(set([0.0, VMAX] + unique_vals))
    cbar.set_ticks(ticks)
    cbar.set_ticklabels([fmt_wt(v) for v in ticks])
    cbar_ax.tick_params(which="both", length=4, labelsize=11, colors=INK_SECONDARY,
                        labelcolor=INK_PRIMARY)
    cbar_ax.xaxis.set_ticks_position("bottom")
    _thin_colliding_ticklabels(fig, cbar_ax)

    cbar_ax.set_title(
        "Maximum wt% searched",
        fontsize=17, color=INK_PRIMARY, pad=30, fontweight="bold",
    )
    cbar_ax.text(
        0.5, 1.12,
        f"Each element is searched from 0 wt% up to the value on its tile. "
        f"Al is the balance (at least {fmt_wt(AL_MIN)} wt%).",
        transform=cbar_ax.transAxes, ha="center", va="bottom", fontsize=12,
        color=INK_SECONDARY,
    )
    return fig, ax, cbar, tiles


def _thin_colliding_ticklabels(fig, cbar_ax):
    """Blank a tick label that would overlap its neighbour (keep the tick mark).

    Labels are visited right to left (0 first, since the axis is inverted), so
    the 0 endpoint is kept and the next label that crowds it is blanked.
    """
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    labels = cbar_ax.get_xticklabels()
    items = sorted(
        ((lbl.get_window_extent(renderer), lbl) for lbl in labels if lbl.get_text()),
        key=lambda t: -t[0].x0,
    )
    last = None
    for bbox, lbl in items:
        if last is not None and bbox.x1 + 4 > last.x0:
            lbl.set_text("")
            continue
        last = bbox
    cbar_ax.set_xticklabels([lbl.get_text() for lbl in labels])


def check_rendered_tiles(fig, cbar, tiles, tol: float = 12.0) -> bool:
    """Check every tile against the CSV and against the colour bar, from pixels.

    For each element: the tile's printed number must equal the CSV maximum, and
    the tile's rendered RGB (sampled away from its text) must match the colour
    bar's rendered RGB at the same value. Returns True when all tiles pass.
    """
    fig.canvas.draw()
    img = np.asarray(fig.canvas.buffer_rgba())[..., :3].astype(float)
    h = img.shape[0]
    csv_upper, _ = load_bounds()

    def px(x_disp, y_disp):
        return img[int(round(h - y_disp)), int(round(x_disp))]

    ok_all = True
    rows = []
    for el, t in tiles.items():
        csv_val = csv_upper[el]
        printed = t["label"].get_text()
        num_ok = printed == fmt_wt(csv_val)
        # Sample the tile 12% in from its lower-left corner, clear of text and edge.
        (x0, y0) = t["patch"].get_xy()
        tile_px = px(*t["patch"].axes.transData.transform((x0 + 0.12, y0 + 0.08)))
        bar_x, _ = cbar.ax.transData.transform((csv_val, 0.0))
        _, bar_y = cbar.ax.transAxes.transform((0.0, 0.5))
        # At the very ends, step inside the bar's outline.
        if csv_val >= cbar.norm.vmax:
            bar_x = cbar.ax.transAxes.transform((0.004, 0.5))[0]
        bar_px = px(bar_x, bar_y)
        diff = float(np.abs(tile_px - bar_px).max())
        color_ok = diff <= tol
        ok = num_ok and color_ok
        ok_all &= ok
        rows.append((el, csv_val, printed, tile_px, bar_px, diff, ok))

    print(f"{'El':<3} {'CSV max':>7} {'tile':>5}  {'tile RGB':<15} {'bar RGB @ max':<15} {'max|d|':>6}  ok")
    for el, v, printed, tp, bp, d, ok in rows:
        print(f"{el:<3} {fmt_wt(v):>7} {printed:>5}  {str(tuple(int(c) for c in tp)):<15} "
              f"{str(tuple(int(c) for c in bp)):<15} {d:6.1f}  {'OK' if ok else 'MISMATCH'}")
    missing = set(csv_upper) - set(tiles) - {"Al"}
    if missing:
        print("Elements in the CSV with no tile:", sorted(missing))
        ok_all = False
    return ok_all


if __name__ == "__main__":
    fig, ax, cbar, tiles = render()
    ok = check_rendered_tiles(fig, cbar, tiles)
    fig.savefig(OUT_PATH, dpi=300, bbox_inches="tight", pad_inches=0.08, facecolor="white")
    print(f"Saved {OUT_PATH}")
    if not ok:
        sys.exit("Tile check failed: a tile does not match the CSV or the colour bar.")
