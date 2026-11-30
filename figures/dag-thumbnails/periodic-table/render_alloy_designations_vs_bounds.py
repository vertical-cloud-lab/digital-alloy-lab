"""Familiar aluminum alloys against the FLAIME search bounds, element by element.

Companion to periodic_table_bounds.png. Metallurgists read alloy designations
faster than a periodic table (feedback from the Oct 16 Ames Lab call), so this
figure lists familiar alloys with their nominal compositions and marks each
element inside or outside the maximum wt% the search allows for it.

Rules
-----
* Nominal composition: for registered alloys, the nominal the registrant lists,
  which is the midpoint of the registered range rounded (checked below: every
  nominal must sit inside its registered range). An element is part of the
  nominal composition only when the registration sets a minimum for it, i.e. it
  is an intentional addition. Elements with only a maximum (Fe <= 0.7 in 6061,
  for example) are impurity limits and are not shown or judged.
* Inside: lower bound <= nominal <= maximum searched, per element. Al is the
  balance, 100 - sum(nominal additions), and must be >= the Al minimum (85 wt%).
  The joint caps noted in PR #72 (Cu+Mg <= 5, Mg+Si <= 6, ...) are not part of
  alloy_element_bounds.csv and are not applied here.
* Element columns run in the same order as the strip (highest maximum first),
  and the header tiles use the strip's colors, so the two figures read together.

Bounds: ./alloy_element_bounds.csv (FLAIME set, issue #71), the same file the
strip uses. The set proposed in issue #146 (byu-vcl design_space_reachability.py,
DESIGN_SPACE at 11e5f86) is kept below for comparison only: it goes into the
CSV output and the printed summary, not into the figure.

Outputs:
  ./alloy_designations_vs_bounds.png
  ./alloy_designations_vs_bounds.csv  (one row per alloy x element, both bound sets)
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

from render_periodic_table_bounds import (  # noqa: E402
    AL_MIN,
    CMAP,
    ELEMENTS,
    INK_PRIMARY,
    INK_SECONDARY,
    LOWER_BOUNDS,
    NORM,
    UPPER_BOUNDS,
    fmt_wt,
    text_color_on,
)

HERE = Path(__file__).resolve().parent
OUT_PNG = HERE / "alloy_designations_vs_bounds.png"
OUT_CSV = HERE / "alloy_designations_vs_bounds.csv"

# ----------------------------------------------------------------------------
# Compositions (wt%). `ranges` are registered (min, max) limits for intentional
# additions; `nominal` is the listed nominal. Al-Ce alloys have no registration:
# their nominal is the composition the paper names.
# ----------------------------------------------------------------------------
AA_WROUGHT = (
    "Aluminum Association, International Alloy Designations and Chemical "
    "Composition Limits for Wrought Aluminum and Wrought Aluminum Alloys (Teal "
    "Sheets); nominal as listed in AA Aluminum Standards and Data"
)
ALLOYS = [
    dict(
        name="6061", sub="Al-Mg-Si, wrought", group="wrought", source=AA_WROUGHT,
        ranges={"Si": (0.40, 0.8), "Cu": (0.15, 0.40), "Mg": (0.8, 1.2), "Cr": (0.04, 0.35)},
        nominal={"Si": 0.6, "Cu": 0.28, "Mg": 1.0, "Cr": 0.20},
    ),
    dict(
        name="7075", sub="Al-Zn-Mg-Cu, wrought", group="wrought", source=AA_WROUGHT,
        ranges={"Zn": (5.1, 6.1), "Mg": (2.1, 2.9), "Cu": (1.2, 2.0), "Cr": (0.18, 0.28)},
        nominal={"Zn": 5.6, "Mg": 2.5, "Cu": 1.6, "Cr": 0.23},
    ),
    dict(
        name="2024", sub="Al-Cu-Mg, wrought", group="wrought", source=AA_WROUGHT,
        ranges={"Cu": (3.8, 4.9), "Mg": (1.2, 1.8), "Mn": (0.30, 0.9)},
        nominal={"Cu": 4.4, "Mg": 1.5, "Mn": 0.6},
    ),
    dict(
        name="2618", sub="Al-Cu-Mg-Fe-Ni, wrought", group="wrought", source=AA_WROUGHT,
        ranges={"Si": (0.10, 0.25), "Cu": (1.9, 2.7), "Mg": (1.3, 1.8),
                "Fe": (0.9, 1.3), "Ni": (0.9, 1.2), "Ti": (0.04, 0.10)},
        nominal={"Si": 0.18, "Cu": 2.3, "Mg": 1.6, "Fe": 1.1, "Ni": 1.0, "Ti": 0.07},
    ),
    dict(
        name="4047", sub="Al-12Si, filler; AlSi12 in AM", group="wrought", source=AA_WROUGHT,
        ranges={"Si": (11.0, 13.0)},
        nominal={"Si": 12.0},
    ),
    dict(
        name="AlSi10Mg", sub="EN AC-43000, cast and LPBF", group="cast",
        source="EN 1706, EN AC-43000 (also ASTM F3318 for L-PBF); nominal = range midpoint",
        ranges={"Si": (9.0, 11.0), "Mg": (0.20, 0.45)},
        nominal={"Si": 10.0, "Mg": 0.33},
    ),
    dict(
        name="F357.0", sub="Al-7Si-Mg, cast and LPBF", group="cast",
        source=("Aluminum Association casting registration (Pink Sheets) / ASTM B108; "
                "nominal from SAE AMS 4289 (7.0Si-0.55Mg-0.12Ti)"),
        ranges={"Si": (6.5, 7.5), "Mg": (0.40, 0.7), "Ti": (0.04, 0.20)},
        nominal={"Si": 7.0, "Mg": 0.55, "Ti": 0.12},
    ),
    dict(
        name="Scalmalloy", sub="Al-Mg-Sc-Zr, APWORKS, LPBF", group="proprietary",
        source=("APWORKS alloy, no AA registration; powder spec from the Nikon SLM "
                "Solutions Scalmalloy data sheet; nominal = range midpoint"),
        ranges={"Mg": (4.50, 4.90), "Sc": (0.68, 0.84), "Mn": (0.2, 0.7), "Zr": (0.2, 0.4)},
        nominal={"Mg": 4.7, "Sc": 0.76, "Mn": 0.45, "Zr": 0.30},
    ),
    dict(
        name="Al-10Ce", sub="UCF, J. Mater. Sci. 2020, LPBF", group="alce",
        source=("Laser powder bed fusion of Al-10 wt% Ce alloys, J. Mater. Sci. 55, 14611 (2020), "
                "doi:10.1007/s10853-020-05037-z"),
        nominal={"Ce": 10.0},
    ),
    dict(
        name="Al-11Ce-7Mg", sub="ORNL, Sci. Rep. 2021, LPBF", group="alce",
        source=("Microstructure and properties of additively manufactured Al-Ce-Mg alloys, "
                "Sci. Rep. 11, 6953 (2021), "
                "doi:10.1038/s41598-021-86370-4"),
        nominal={"Ce": 11.0, "Mg": 7.0},
    ),
    dict(
        name="Al-10Ce-8Mn", sub="ORNL, Acta Mater. 2020, LPBF", group="alce",
        source=("Microstructure and properties of a high temperature Al-Ce-Mn alloy produced by "
                "additive manufacturing, Acta Mater. 196, 595 (2020), "
                "doi:10.1016/j.actamat.2020.07.014"),
        nominal={"Ce": 10.0, "Mn": 8.0},
    ),
]
GROUP_TITLES = {
    "wrought": "Registered wrought alloys (Aluminum Association)",
    "cast": "Registered casting alloys, both also printed by LPBF",
    "proprietary": "Proprietary LPBF alloy",
    "alce": "Al-Ce alloys with no designation (compositions as published)",
}

# Issue #146 set, for comparison only (not drawn). byu-vcl
# powder-acquisition/design_space_reachability.py, DESIGN_SPACE, commit 11e5f86
# (2026-10-07), lower bound 0 for every solute, S_TOTAL = 20 -> Al >= 80 wt%.
ISSUE_146_UPPER = {
    "Mn": 5.0, "Cr": 2.0, "Zr": 2.0, "Mg": 6.0, "Si": 12.6, "Cu": 6.0, "Ti": 0.5,
    "Fe": 2.0, "Ni": 5.0, "Ce": 12.0, "Sc": 0.8, "Li": 3.0, "Er": 3.0, "Zn": 7.0,
    "Sn": 2.0,
}
ISSUE_146_AL_MIN = 80.0

# ----------------------------------------------------------------------------
# Colors: status pair for inside/outside (outside always carries an arrow icon
# as well, so color never carries it alone); header tiles reuse the strip ramp.
# ----------------------------------------------------------------------------
INSIDE_FILL = "#f2f2f2"
OUTSIDE_FILL = "#fbe1df"
OUTSIDE_EDGE = "#dc3c3d"
GOOD = "#0aac23"
CRITICAL = "#dc3c3d"
GRID = "#e7e7e7"
AL_HEADER_FILL = "#d9d9d9"


def fmt_nominal(v: float) -> str:
    """0.28 -> '0.28', 1.0 -> '1.0', 12.0 -> '12.0' (a wt% always shows a decimal)."""
    s = f"{v:g}"
    return s if "." in s else s + ".0"


def fmt_range(lo: float, hi: float) -> str:
    return f"{fmt_nominal(lo)}–{fmt_nominal(hi)}"


def evaluate(alloy, upper, al_min):
    """Per-element verdicts for one alloy under one bound set."""
    out = {}
    for el, v in alloy["nominal"].items():
        lo = LOWER_BOUNDS.get(el, 0.0)
        out[el] = lo <= v <= upper[el]
    al = 100.0 - sum(alloy["nominal"].values())
    out["Al"] = al >= al_min
    return out, al


def validate():
    for a in ALLOYS:
        for el, v in a["nominal"].items():
            assert el in UPPER_BOUNDS, f"{a['name']}: {el} is not in the bounds CSV"
            if "ranges" in a:
                lo, hi = a["ranges"][el]
                assert lo <= v <= hi, f"{a['name']} {el}: nominal {v} outside {lo}-{hi}"
        if "ranges" in a:
            assert set(a["ranges"]) == set(a["nominal"]), a["name"]


def write_csv():
    rows = []
    for a in ALLOYS:
        v_fl, al = evaluate(a, UPPER_BOUNDS, AL_MIN)
        v_146, _ = evaluate(a, ISSUE_146_UPPER, ISSUE_146_AL_MIN)
        for el in list(a["nominal"]) + ["Al"]:
            nominal = round(al, 2) if el == "Al" else a["nominal"][el]
            lo, hi = a.get("ranges", {}).get(el, (None, None))
            rows.append({
                "alloy": a["name"],
                "element": el,
                "nominal_wt_pct": nominal,
                "registered_min_wt_pct": lo,
                "registered_max_wt_pct": hi,
                "flaime_bound": (f">= {fmt_wt(AL_MIN)}" if el == "Al"
                                 else f"{fmt_wt(LOWER_BOUNDS[el])}-{fmt_wt(UPPER_BOUNDS[el])}"),
                "inside_flaime": v_fl[el],
                "issue146_bound": (f">= {fmt_wt(ISSUE_146_AL_MIN)}" if el == "Al"
                                   else f"0-{fmt_wt(ISSUE_146_UPPER[el])}"),
                "inside_issue146": v_146[el],
                "source": a["source"] if el != "Al" else "balance: 100 - sum of nominal additions",
            })
    df = pd.DataFrame(rows)
    df.to_csv(OUT_CSV, index=False)
    return df


def print_summary(df):
    print("\nPer-element maxima, FLAIME (#71, CSV) vs #146 (byu-vcl 11e5f86):")
    print(f"  {'El':<3} {'#71':>5} {'#146':>5}")
    print(f"  {'Al':<3} {'>=' + fmt_wt(AL_MIN):>5} {'>=' + fmt_wt(ISSUE_146_AL_MIN):>5}  differ")
    for el in ELEMENTS:
        a, b = UPPER_BOUNDS[el], ISSUE_146_UPPER[el]
        flag = "" if a == b else ("#146 wider" if b > a else "#146 narrower")
        print(f"  {el:<3} {fmt_wt(a):>5} {fmt_wt(b):>5}  {flag}")
    print("\nAlloy verdicts:")
    for a in ALLOYS:
        sub = df[df.alloy == a["name"]]
        out_fl = sub[~sub.inside_flaime].element.tolist()
        out_146 = sub[~sub.inside_issue146].element.tolist()
        print(f"  {a['name']:<12} outside #71: {', '.join(out_fl) or '-':<12} "
              f"outside #146: {', '.join(out_146) or '-'}")
    flips = df[df.inside_flaime != df.inside_issue146]
    print("\nCells whose verdict differs between the two sets:")
    for _, r in flips.iterrows():
        print(f"  {r.alloy} {r.element} {r.nominal_wt_pct}: #71 {r.flaime_bound} "
              f"({'in' if r.inside_flaime else 'out'}), #146 {r.issue146_bound} "
              f"({'in' if r.inside_issue146 else 'out'})")


# ----------------------------------------------------------------------------
# Figure
# ----------------------------------------------------------------------------
LABEL_W = 3.3      # alloy-name column
COL_W = 1.12       # element columns
AL_W = 1.25
SUM_W = 1.9
GAP = 0.06
ROW_H = 0.8
GROUP_H = 0.52
HEAD_H = 1.0


def _cell(ax, x, y, w, h, fill, edge=None, lw=0.0, z=1):
    ax.add_patch(FancyBboxPatch(
        (x + GAP / 2, y + GAP / 2), w - GAP, h - GAP,
        boxstyle="round,pad=0,rounding_size=0.06",
        facecolor=fill, edgecolor=edge or fill, linewidth=lw, zorder=z,
    ))


def render():
    cols = list(ELEMENTS)
    col_x = {}
    x = LABEL_W
    for el in cols:
        col_x[el] = x
        x += COL_W
    col_x["Al"] = x + 0.15
    x = col_x["Al"] + AL_W
    col_x["sum"] = x + 0.15
    total_w = col_x["sum"] + SUM_W

    # Row layout, top-down.
    layout = []
    y = 0.0
    last_group = None
    for a in ALLOYS:
        if a["group"] != last_group:
            layout.append(("group", a["group"], y))
            y += GROUP_H
            last_group = a["group"]
        layout.append(("alloy", a, y))
        y += ROW_H
    body_h = y
    total_h = HEAD_H + body_h

    fig_w = 17.0
    fig_h = fig_w * (total_h + 3.0) / (total_w + 0.4)
    fig = plt.figure(figsize=(fig_w, fig_h))
    ax = fig.add_axes([0.01, 0.01, 0.98, 0.98])
    ax.set_xlim(-0.2, total_w + 0.2)
    ax.set_ylim(total_h + 1.85, -1.15)   # y grows downward; room for title + footer
    ax.set_aspect("equal")
    ax.axis("off")

    # Title + legend --------------------------------------------------------
    ax.text(0.0, -0.78, "Familiar aluminum alloys vs. the maximum wt% searched",
            fontsize=19, fontweight="bold", color=INK_PRIMARY, va="center")
    ax.text(0.0, -0.22,
            "Nominal composition in wt% (registered range below it). "
            "Header tiles: the maximum searched for each element, as in the bounds strip.",
            fontsize=11.5, color=INK_SECONDARY, va="center")
    lx = total_w - 8.15
    _cell(ax, lx, -0.98, 0.62, 0.5, INSIDE_FILL)
    ax.text(lx + 0.75, -0.73, "inside our bounds", fontsize=11.5, va="center", color=INK_PRIMARY)
    _cell(ax, lx + 3.35, -0.98, 0.62, 0.5, OUTSIDE_FILL, OUTSIDE_EDGE, 1.4)
    ax.text(lx + 3.66, -0.73, "▲", fontsize=10, ha="center", va="center", color=CRITICAL)
    ax.text(lx + 4.1, -0.73, "above the maximum searched", fontsize=11.5, va="center",
            color=INK_PRIMARY)
    _cell(ax, lx + 3.35, -0.42, 0.62, 0.5, OUTSIDE_FILL, OUTSIDE_EDGE, 1.4)
    ax.text(lx + 3.66, -0.17, "▼", fontsize=10, ha="center", va="center", color=CRITICAL)
    ax.text(lx + 4.1, -0.17, f"Al below {fmt_wt(AL_MIN)} wt%", fontsize=11.5, va="center",
            color=INK_PRIMARY)

    # Header row ------------------------------------------------------------
    hy = 0.12
    hh = HEAD_H - 0.16
    for el in cols:
        fill = CMAP(NORM(UPPER_BOUNDS[el]))
        ink = text_color_on(fill)
        _cell(ax, col_x[el], hy, COL_W, hh, fill)
        ax.text(col_x[el] + COL_W / 2, hy + hh * 0.38, el, ha="center", va="center",
                fontsize=15, fontweight="bold", color=ink)
        ax.text(col_x[el] + COL_W / 2, hy + hh * 0.76, f"≤ {fmt_wt(UPPER_BOUNDS[el])}",
                ha="center", va="center", fontsize=10.5, color=ink)
    _cell(ax, col_x["Al"], hy, AL_W, hh, AL_HEADER_FILL)
    ax.text(col_x["Al"] + AL_W / 2, hy + hh * 0.38, "Al", ha="center", va="center",
            fontsize=15, fontweight="bold", color=INK_PRIMARY)
    ax.text(col_x["Al"] + AL_W / 2, hy + hh * 0.76, f"≥ {fmt_wt(AL_MIN)}",
            ha="center", va="center", fontsize=10.5, color=INK_PRIMARY)
    ax.text(col_x["sum"] + 0.12, hy + hh * 0.55, "Whole alloy", ha="left", va="center",
            fontsize=12, fontweight="bold", color=INK_PRIMARY)
    ax.text(LABEL_W - 0.15, hy + hh * 0.55, "Alloy", ha="right", va="center",
            fontsize=12, fontweight="bold", color=INK_PRIMARY)

    # Body ------------------------------------------------------------------
    for kind, item, ry in layout:
        y0 = HEAD_H + ry
        if kind == "group":
            ax.text(0.05, y0 + GROUP_H * 0.6, GROUP_TITLES[item], fontsize=11.5,
                    color=INK_SECONDARY, fontweight="bold", va="center")
            ax.plot([0.05, total_w], [y0 + GROUP_H - 0.02] * 2, color=GRID, lw=1.0, zorder=0)
            continue
        a = item
        verdicts, al = evaluate(a, UPPER_BOUNDS, AL_MIN)
        ax.text(0.05, y0 + 0.38 * ROW_H, a["name"], fontsize=14.5, fontweight="bold",
                color=INK_PRIMARY, va="center")
        ax.text(0.05, y0 + 0.76 * ROW_H, a["sub"], fontsize=10, color=INK_SECONDARY,
                va="center")
        ax.plot([0.05, total_w], [y0 + ROW_H] * 2, color=GRID, lw=0.6, zorder=0)

        for el, v in a["nominal"].items():
            inside = verdicts[el]
            cx = col_x[el]
            _draw_value_cell(ax, cx, y0, COL_W, v, inside, "▲",
                             a.get("ranges", {}).get(el))
        _draw_value_cell(ax, col_x["Al"], y0, AL_W, al, verdicts["Al"], "▼", None,
                         digits=1)

        n_out = sum(1 for ok in verdicts.values() if not ok)
        sx = col_x["sum"] + 0.12
        if n_out == 0:
            ax.text(sx, y0 + ROW_H / 2, "✓", fontsize=17, color=GOOD, va="center",
                    fontweight="bold")
            ax.text(sx + 0.42, y0 + ROW_H / 2, "inside", fontsize=12.5, va="center",
                    color=INK_PRIMARY)
        else:
            ax.text(sx, y0 + ROW_H / 2, "✗", fontsize=17, color=CRITICAL, va="center",
                    fontweight="bold")
            names = [e for e, ok in verdicts.items() if not ok]
            ax.text(sx + 0.42, y0 + 0.36 * ROW_H, "outside", fontsize=12.5, va="center",
                    color=INK_PRIMARY)
            ax.text(sx + 0.42, y0 + 0.74 * ROW_H, ", ".join(names), fontsize=10,
                    va="center", color=INK_SECONDARY)

    # Footer ----------------------------------------------------------------
    fy = total_h + 0.42
    foot = [
        "Bounds: alloy_element_bounds.csv, the same set as the bounds strip. Every element is "
        "searched from 0 wt%; Al is the balance.",
        "Nominal: as listed with the registration, or the midpoint of the registered range "
        "(AlSi10Mg, Scalmalloy). Impurity-only limits (e.g. Fe \u2264 0.7 in 6061) are not "
        "shown or judged.",
        "Sources: Aluminum Association registrations (F357.0 nominal: SAE AMS 4289); EN 1706 "
        "EN AC-43000; Nikon SLM Solutions Scalmalloy data sheet;",
        "J. Mater. Sci. 2020 (Al-10Ce); Sci. Rep. 2021 (Al-11Ce-7Mg); Acta Mater. 2020 "
        "(Al-10Ce-8Mn). Full citations with DOIs: alloy_designations_vs_bounds.csv.",
    ]
    for i, line in enumerate(foot):
        ax.text(0.05, fy + i * 0.4, line, fontsize=10, color=INK_SECONDARY, va="center")
    return fig


def _draw_value_cell(ax, x, y0, w, v, inside, icon, rng, digits=None):
    fill, edge, lw = (INSIDE_FILL, None, 0.0) if inside else (OUTSIDE_FILL, OUTSIDE_EDGE, 1.4)
    _cell(ax, x, y0, w, ROW_H, fill, edge, lw)
    txt = f"{v:.{digits}f}" if digits is not None else fmt_nominal(v)
    cy = y0 + (0.38 if rng else 0.5) * ROW_H
    if inside:
        ax.text(x + w / 2, cy, txt, ha="center", va="center", fontsize=13,
                color=INK_PRIMARY)
    else:
        ax.text(x + w / 2 + 0.09, cy, txt, ha="center", va="center", fontsize=13,
                color=INK_PRIMARY, fontweight="bold")
        ax.text(x + 0.15, y0 + 0.21 * ROW_H, icon, ha="center", va="center", fontsize=9,
                color=CRITICAL)
    if rng:
        ax.text(x + w / 2, y0 + 0.76 * ROW_H, fmt_range(*rng), ha="center", va="center",
                fontsize=9, color=INK_SECONDARY)


if __name__ == "__main__":
    validate()
    df = write_csv()
    print_summary(df)
    fig = render()
    fig.savefig(OUT_PNG, dpi=300, bbox_inches="tight", pad_inches=0.12, facecolor="white")
    print(f"\nSaved {OUT_PNG}\nSaved {OUT_CSV}")
