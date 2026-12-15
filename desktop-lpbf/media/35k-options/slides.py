"""One 1920 x 1080 picture a scene for the $35,000 video (issue 445), drawn from the repo's own renders, bills and
CalculiX results. Scene order, titles and narration are in scenes.py; numbers are read by facts.py.

    python3 slides.py            # writes /tmp/35k/slides/<scene id>.png and out/contact.png (a contact sheet)

Type: Inter. Titles 64 px, everything else at least 48 px (the helpers refuse smaller), so the floor holds by
construction. Colors: the dataviz skill's reference palette, light mode, checked with its validate_palette.js
(blue #257de0, orange #f47230, aqua #00b894 on white: worst CVD dE 12.6 with --pairs all). Orange and aqua sit under
3:1 on white, so every mark in them carries a text label in ink, and text is never in a series color.
Renders are cropped of their title bands and labeled "Render".
"""
from __future__ import annotations

import json
import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.font_manager as fm  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import facts as FACTS  # noqa: E402
import scenes as SC  # noqa: E402

OUTDIR = pathlib.Path("/tmp/35k/slides")
W, H = 1920, 1080
TOP = 170                       # title area; the picture area is below it
MARGIN = 96
TITLE_PX, BODY_PX = 64, 48
INK, INK2, GRID, AXIS, MUTED, WASH = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#b4b4b4", "#f4f6f8"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
FONT_DIR = pathlib.Path("/usr/share/fonts/opentype/inter")
FONTS = {"regular": "Inter-Regular.otf", "medium": "Inter-Medium.otf", "semibold": "Inter-SemiBold.otf",
         "bold": "Inter-Bold.otf"}
PX_PER_PT = 100 / 72
WHITE = dict(fc="white", ec="none", pad=2)       # a text box that hides the grid and the $35,000 line behind it
TEXT_LOG = []                   # every text size drawn, checked at the end


def font(px, weight="regular"):
    return ImageFont.truetype(str(FONT_DIR / FONTS[weight]), int(px))


def pt(px):
    return px / PX_PER_PT


def text(d, xy, s, px=BODY_PX, weight="regular", fill=INK, anchor="la"):
    assert px >= BODY_PX, (s, px)
    TEXT_LOG.append(px)
    d.text(xy, s, font=font(px, weight), fill=fill, anchor=anchor)


def wrap(s, px, width, weight="regular"):
    f = font(px, weight)
    lines, cur = [], ""
    for w in s.split():
        t = (cur + " " + w).strip()
        if f.getlength(t) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def canvas(title):
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    if title:
        TEXT_LOG.append(TITLE_PX)
        d.text((MARGIN, 72), title, font=font(TITLE_PX, "semibold"), fill=INK, anchor="ls" if False else "lm")
    return im, d


def money(v):
    """Round to the nearest $500 above $1,000 (the issue's rule for the video)."""
    if abs(v) > 1000:
        v = round(v / 500) * 500
    return f"${v:,.0f}"


def mpl():
    for f in FONTS.values():
        fm.fontManager.addfont(str(FONT_DIR / f))
    plt.rcParams.update({
        "font.family": "Inter", "font.size": pt(BODY_PX), "text.color": INK, "axes.edgecolor": AXIS,
        "axes.labelcolor": INK2, "axes.labelsize": pt(BODY_PX), "axes.linewidth": 1.2,
        "axes.spines.top": False, "axes.spines.right": False, "xtick.color": INK2, "ytick.color": INK2,
        "xtick.labelsize": pt(BODY_PX), "ytick.labelsize": pt(BODY_PX), "xtick.major.size": 0,
        "ytick.major.size": 0, "xtick.major.pad": 12, "ytick.major.pad": 16, "grid.color": GRID,
        "grid.linewidth": 1.2, "figure.dpi": 100, "savefig.dpi": 100, "figure.facecolor": "white",
        "axes.facecolor": "white"})


def fig_area(h=H - TOP):
    fig = plt.figure(figsize=(W / 100, h / 100), dpi=100)
    return fig


def paste_fig(im, fig, y=TOP):
    p = OUTDIR / "_fig.png"
    fig.savefig(p, facecolor="white")
    plt.close(fig)
    im.paste(Image.open(p).convert("RGB"), (0, y))


def render(path, crop_band=48):
    r = Image.open(ROOT / path).convert("RGB")
    return r.crop((0, crop_band, r.width, r.height))


def fit(r, w, h):
    s = min(w / r.width, h / r.height)
    return r.resize((int(r.width * s), int(r.height * s)), Image.LANCZOS)


def ink_px(px):
    return px


# ---- the pictures ------------------------------------------------------------------------------------------------
F = None


def v_render_ft1(s):
    im, d = canvas(s["title"])
    r = fit(render("desktop-lpbf/fast-track/img/cad-ft-1.png"), 1180, H - TOP - 40)
    im.paste(r, (MARGIN, TOP + 10))
    x = MARGIN + r.width + 60
    text(d, (x, TOP + 60), "Render", weight="semibold")
    for i, line in enumerate(["FT-1, the design", "B, K and C", "build on"]):
        text(d, (x, TOP + 140 + i * 66), line, fill=INK2)
    return im


def v_bars_purchases(s):
    im, d = canvas(s["title"])
    k = F["K"]["blocks"]
    rows = sorted(k.items(), key=lambda kv: kv[1])
    fig = fig_area()
    ax = fig.add_axes([0.40, 0.08, 0.44, 0.80])
    y = range(len(rows))
    ax.barh(list(y), [v for _, v in rows], height=0.62, color=BLUE, zorder=2)
    ax.set_yticks(list(y))
    ax.set_yticklabels([n for n, _ in rows], color=INK)
    ax.set_xlim(0, 11000)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.spines["left"].set_color(AXIS)
    for yy, (_, v) in zip(y, rows):
        ax.text(v + 180, yy, money(v), va="center", color=INK)
    paste_fig(im, fig)
    text(d, (W - MARGIN, TOP + 10), f"Design K, expected: {money(F['K']['total'])}", anchor="ra", fill=INK2)
    return im


def v_bill_lines(s):
    im, d = canvas(s["title"])
    lines = [x for x in F["K_lines"] if x["mid"] > 0]
    names = ["Laser, refurbished 200 W", "Chiller", "Scan head", "Control cabinet", "Scan-head frame"]
    fig = fig_area()
    ax = fig.add_axes([0.11, 0.10, 0.85, 0.80])
    ax.bar(range(len(lines)), [x["mid"] for x in lines], width=0.72, color=BLUE, zorder=2)
    ax.set_xlim(-1, len(lines))
    ax.set_xticks([])
    ax.set_ylim(0, 2900)
    ax.set_yticks([0, 1000, 2000])
    ax.set_yticklabels(["$0", "$1,000", "$2,000"])
    ax.grid(True, axis="y")
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    for i, n in enumerate(names):
        ty = 2650 - i * 330
        ax.annotate(n, (i, lines[i]["mid"]), (9 + i * 2.2, ty), va="center", ha="left", color=INK,
                    arrowprops=dict(arrowstyle="-", color=INK2, lw=1.6, shrinkA=4, shrinkB=4,
                                    connectionstyle="angle,angleA=180,angleB=90,rad=0"))
    paste_fig(im, fig)
    st = F["K_lines_stats"]
    text(d, (W - MARGIN, TOP + 10), f"{st['bought']} bought lines, largest first", anchor="ra", fill=INK2)
    return im


def v_front(s):
    im, d = canvas(s["title"])
    p2 = json.load(open(ROOT / "desktop-lpbf/pareto/byu-built/out/phase2_safe.json"))
    picks = json.load(open(ROOT / "desktop-lpbf/pareto/byu-built/out/picks.json"))
    fig = fig_area()
    ax = fig.add_axes([0.11, 0.17, 0.60, 0.78])
    for e8, col in ((False, ORANGE), (True, BLUE)):
        q = [r for r in p2 if (r["design"]["bed"] in ("t3", "d40_then_t3")) == e8]
        ax.scatter([r["purchases"][1] / 1000 for r in q], [r["function"] for r in q], s=90, c=col, lw=1.2,
                   edgecolors="white", zorder=2)
    ax.axvline(35, color=INK, lw=2.2, ls=(0, (5, 4)), zorder=3)
    ax.text(34.7, 0.02, "$35,000", transform=ax.get_xaxis_transform(), va="bottom", ha="right", color=INK,
            bbox=dict(fc="white", ec="none", pad=2), zorder=5)
    lab = {"best": "B", "knee": "K", "cheapest_e8": "C"}
    off = {"best": (-3.2, 0.0), "knee": (-3.2, -0.04), "cheapest_e8": (-3.4, 0.07)}
    box = dict(boxstyle="round,pad=0.25", fc="white", ec=INK2, lw=1.4)
    for k, r in picks.items():
        x, yv = r["purchases"][1] / 1000, r["function"]
        ax.scatter([x], [yv], s=900, facecolors="none", edgecolors=INK, lw=3, zorder=4)
        dx, dy = off[k]
        ax.annotate(lab[k], (x, yv), (x + dx, yv + dy), fontsize=pt(56), fontweight="bold", color=INK,
                    ha="center", va="center", bbox=box, zorder=6,
                    arrowprops=dict(arrowstyle="-", color=INK2, lw=1.6, shrinkB=16))
    ax.set_xlim(30, 60)
    ax.set_xticks([30, 35, 40, 45, 50, 55, 60])
    ax.set_xticklabels(["$30k", "", "$40k", "", "$50k", "", "$60k"])
    ax.grid(True, axis="y")
    ax.set_axisbelow(True)
    ax.set_xlabel("Expected purchases")
    ax.set_ylabel("Function score")
    ys = [r["function"] for r in p2]
    ax.set_ylim(min(ys) - 0.03, max(ys) + 0.04)
    paste_fig(im, fig)
    # legend as direct labels, ink text beside a swatch
    x0, y0 = 1420, TOP + 160
    for i, (col, line1, line2) in enumerate(((BLUE, "Prints", "E8 bars"), (ORANGE, "Ø40 coupons", "only"))):
        yy = y0 + i * 190
        d.ellipse((x0, yy + 8, x0 + 34, yy + 42), fill=col)
        text(d, (x0 + 56, yy), line1)
        text(d, (x0 + 56, yy + 62), line2)
    text(d, (x0, y0 + 420), "Every dot passes", fill=INK2)
    text(d, (x0, y0 + 482), "the safety gate", fill=INK2)
    return im


def v_range(s, hi):
    im, d = canvas(s["title"])
    fig = fig_area()
    ax = fig.add_axes([0.10, 0.20, 0.66, 0.70])
    names = ["C", "K", "B"]
    for i, n in enumerate(names):
        b = F[n]
        col = BLUE if n == hi else MUTED
        ax.plot([b["low"] / 1000, b["high"] / 1000], [i, i], color=col, lw=14, solid_capstyle="round", zorder=2)
        ax.scatter([b["total"] / 1000], [i], s=900, c=INK if n == hi else "#8a8a8a", edgecolors="white", lw=3,
                   zorder=3)
        if n == hi:
            ax.text(b["low"] / 1000, i + 0.30, money(b["low"]), ha="center", va="bottom", color=INK)
            ax.text(b["high"] / 1000, i + 0.30, money(b["high"]), ha="center", va="bottom", color=INK)
            ax.text(b["total"] / 1000, i - 0.32, "expected " + money(b["total"]), ha="center", va="top",
                    color=INK, fontweight="semibold", bbox=WHITE, zorder=5)
    ax.axvline(35, color=INK, lw=2.2, ls=(0, (5, 4)), zorder=1)
    ax.text(35, 2.95, "$35,000", ha="center", va="bottom", color=INK, bbox=WHITE, zorder=5)
    ax.set_yticks(range(3))
    ax.set_yticklabels(names, fontsize=pt(60), fontweight="bold", color=INK)
    ax.set_ylim(-0.7, 3.2)
    ax.set_xlim(26, 50)
    ax.set_xticks([30, 40, 50])
    ax.set_xticklabels(["$30k", "$40k", "$50k"])
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("Purchases: low, expected, high")
    paste_fig(im, fig)
    x0 = 1560
    text(d, (x0, TOP + 70), "Chance of", fill=INK2)
    text(d, (x0, TOP + 132), "fitting", fill=INK2)
    for i, n in enumerate(names):
        yy = TOP + int((H - TOP) * (0.10 + 0.70 * (1 - (i + 0.7) / 3.9))) - 30
        text(d, (x0, yy), F["chance"][n], weight="semibold" if n == hi else "regular",
             fill=INK if n == hi else INK2)
    return im


def v_range_B(s):
    return v_range(s, "B")


def v_range_K(s):
    return v_range(s, "K")


def v_range_C(s):
    return v_range(s, "C")


def dotplot(s, rows, xlim, xticks, note=None, label_w=0.36):
    """rows: (label, value, value label); dots on one money axis with the $35,000 line."""
    im, d = canvas(s["title"])
    fig = fig_area()
    ax = fig.add_axes([label_w, 0.15, 0.80 - label_w, 0.76])
    n = len(rows)
    for i, (lab, v, vl) in enumerate(rows):
        yy = n - 1 - i
        ax.plot([xlim[0], v / 1000], [yy, yy], color=GRID, lw=2, zorder=1)
        ax.scatter([v / 1000], [yy], s=520, c=BLUE, edgecolors="white", lw=2.5, zorder=3)
        ax.text(v / 1000 + (xlim[1] - xlim[0]) * 0.025, yy, vl, va="center", color=INK, bbox=WHITE, zorder=5)
    ax.axvline(35, color=INK, lw=2.2, ls=(0, (5, 4)), zorder=2)
    ax.text(35, n - 0.35, "$35,000", ha="center", va="bottom", color=INK, bbox=WHITE, zorder=5)
    ax.set_yticks(range(n))
    ax.set_yticklabels([r[0] for r in rows][::-1], color=INK)
    ax.set_ylim(-0.6, n + 0.1)
    ax.set_xlim(*xlim)
    ax.set_xticks(xticks)
    ax.set_xticklabels([f"${t}k" for t in xticks])
    ax.spines["left"].set_visible(False)
    paste_fig(im, fig)
    if note:
        text(d, (MARGIN, H - 70), note, fill=INK2)
    return im


def v_lasers(s):
    rows = [("Used 300 W, as-is (B)", 34847, "$35,000"), ("Refurbished 200 W (K)", 34034, "$34,000"),
            ("New IPG 300 W", 46500, "$46,500, estimate"), ("New SPI 300 W", 50500, "$50,500, estimate")]
    return dotplot(s, rows, (30, 56), [30, 40, 50], note="Cheapest safe design with each laser. TRUMPF: no price.")


def v_asis_risk(s):
    b = F["B"]["total"]
    rows = [("As picked", b, "$150 under"), ("Import fees at $500", b + 250, "$100 over"),
            ("Laser dead on arrival", 39363, "$4,500 over")]
    return dotplot(s, rows, (32, 42), [35, 40], note="Design B's expected purchases")


def v_pushover(s):
    rows = [(lab, v, money(v)) for lab, v in [
        ("As picked", 34847), ("Tax on everything", 36121), ("CNC batch sent out", 36610),
        ("10 % contingency", 38332), ("Bench test set", 38347), ("An owned item fails", 38502),
        ("Laser dead on arrival", 39363), ("Field evaluation", 40847), ("Every price high", 45387)]]
    return dotplot(s, rows, (33, 48.5), [35, 40, 45], label_w=0.34)


def v_beds(s):
    im, d = canvas(s["title"])
    pics = [("desktop-lpbf/fast-track/img/cad-ft-1-bed-d40.png", "Ø40 bed: coupons", "In B, K and C"),
            ("desktop-lpbf/fast-track/img/cad-ft-1-bed-t3.png", "T3 bed: three E8 bars", "Added in C only")]
    w = (W - 2 * MARGIN - 48) // 2
    for i, (p, lab, sub) in enumerate(pics):
        r = fit(render(p), w, 700)
        x = MARGIN + i * (w + 48)
        im.paste(r, (x, TOP + 20))
        text(d, (x, TOP + 20 + r.height + 30), lab, weight="semibold")
        text(d, (x, TOP + 20 + r.height + 100), sub, fill=INK2)
    text(d, (W - MARGIN, TOP - 60), "Renders", anchor="ra", fill=INK2)
    return im


def table(s, header, rows, colx, aligns, row_h=104, y0=TOP + 40):
    im, d = canvas(s["title"])
    for x, h, a in zip(colx, header, aligns):
        text(d, (x, y0), h, fill=INK2, anchor="ra" if a == "r" else "la")
    y = y0 + 90
    for row in rows:
        d.line((MARGIN, y - 18, W - MARGIN, y - 18), fill=GRID, width=2)
        for x, c, a in zip(colx, row, aligns):
            text(d, (x, y), c, anchor="ra" if a == "r" else "la")
        y += row_h
    return im, d


def v_owned(s):
    rows = [("Explosion-proof vacuum", "$3,000", "Nameplate, maker's OK"),
            ("Class D extinguisher", "$920", "Mount it"),
            ("Spare argon regulator", "$334", "Fitting and range"),
            ("Respirators, filters", "$131", "Fit test each user"),
            ("Bambu H2D printer", "$0 already", "None")]
    im, d = table(s, ["Owned item", "Saves", "Check first"], rows, [MARGIN, 1080, 1180], ["l", "r", "l"])
    text(d, (MARGIN, H - 110), "The three checks are worth about $3,500 together.", fill=INK2)
    return im


def v_makebuy(s):
    im, d = canvas(s["title"])
    rows = [("Students, manual mill and lathe", 9), ("Prototyping Lab's CNC", 9),
            ("Outside: honed or lapped", 3), ("Laser cutters: flat pieces", 27)]
    fig = fig_area()
    ax = fig.add_axes([0.45, 0.22, 0.40, 0.68])
    y = list(range(len(rows)))[::-1]
    ax.barh(y, [v for _, v in rows], height=0.6, color=BLUE, zorder=2)
    ax.set_yticks(y)
    ax.set_yticklabels([n for n, _ in rows], color=INK)
    for yy, (_, v) in zip(y, rows):
        ax.text(v + 0.6, yy, f"{v}", va="center", color=INK)
    ax.set_xlim(0, 30)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    paste_fig(im, fig)
    text(d, (W - MARGIN, TOP + 10), "Design C's made pieces", anchor="ra", fill=INK2)
    text(d, (MARGIN, H - 110), "Stages built at BYU instead of bought: about $4,500 saved.", fill=INK2)
    return im


def v_k_picture(s):
    im, d = canvas(s["title"])
    r = fit(render("desktop-lpbf/fast-track/img/cad-section-ft-1.png"), 1180, H - TOP - 30)
    im.paste(r, (MARGIN, TOP + 10))
    x = MARGIN + r.width + 60
    text(d, (x, TOP + 60), "Render", weight="semibold")
    for i, line in enumerate(["FT-1 section,", "bought stages", "and T3 bed"]):
        text(d, (x, TOP + 140 + i * 66), line, fill=INK2)
    for i, line in enumerate(["K: Ø40 bed,", "stages built", "at BYU, not", "drawn yet"]):
        text(d, (x, TOP + 420 + i * 66), line)
    return im


PRINTABLE = [          # (label on screen, product in ../../fast-track/printed/high-temp/sources/filaments-h2d.csv)
    ("PC", "Bambu PC"), ("PPA-CF", "Bambu PPA-CF"), ("PPS-CF", "Bambu PPS-CF"),
    ("PPS-GF20", "Polymaker Fiberon PPS-GF20"), ("PEI 9085", "Intamsys PEI 9085"),
    ("LMPAEK", "VICTREX AM 200 FIL"), ("PEKK-A", "Kimya PEKK-A"), ("PPSU", "Kimya PPSU-S"),
]


def ranges(txt):
    import re
    m = re.match(r"\s*(\d+)\s*[-–]\s*(\d+)", txt or "")
    if m:
        return float(m.group(1)), float(m.group(2))
    m = re.match(r"\s*(\d+)", txt or "")
    return (float(m.group(1)),) * 2 if m else None


def v_printable(s):
    import csv as _csv
    im, d = canvas(s["title"])
    rows = {r["product"]: r for r in _csv.DictReader(open(ROOT / "desktop-lpbf/fast-track/printed/high-temp/sources/"
                                                          "filaments-h2d.csv"))}
    show = [(lab, rows[p]) for lab, p in PRINTABLE if p in rows]
    fig = fig_area()
    n = len(show)
    for k, (col, lim, xl, ticks, unit) in enumerate((("nozzle_C", 350, (250, 440), [300, 400], "Nozzle"),
                                                    ("chamber_C", 65, (0, 240), [0, 100, 200], "Chamber"))):
        ax = fig.add_axes([0.17 + k * 0.45, 0.22, 0.32, 0.66])
        for i, (lab, r) in enumerate(show):
            yy = n - 1 - i
            rg = ranges(r[col])
            if not rg:
                continue
            ok = rg[0] <= lim
            ax.plot([rg[0], rg[1]], [yy, yy], color=BLUE if ok else ORANGE, lw=16, solid_capstyle="butt", zorder=2)
        ax.axvline(lim, color=INK, lw=2.2, ls=(0, (5, 4)), zorder=3)
        ax.text(lim, n - 0.45, f"H2D {lim} °C", ha="center", va="bottom", color=INK, bbox=WHITE, zorder=5)
        ax.set_xlim(*xl)
        ax.set_xticks(ticks)
        ax.set_xticklabels([f"{t} °C" for t in ticks])
        ax.set_ylim(-0.6, n + 0.15)
        ax.set_yticks(range(n))
        ax.set_yticklabels([lab for lab, _ in show][::-1] if k == 0 else [], color=INK)
        ax.spines["left"].set_visible(False)
        ax.set_xlabel(unit + ", the maker's range")
    paste_fig(im, fig)
    text(d, (W - MARGIN, TOP - 62), "Blue: the H2D reaches it", anchor="ra", fill=INK2)
    text(d, (W - MARGIN, TOP + 0), "Orange: it doesn't", anchor="ra", fill=INK2)
    return im


def v_printed_fea(s):
    im, d = canvas(s["title"])
    rows = [("6061 aluminum", "6061-T6"), ("PPS-CF, black", "PPS-CF (FDM)"),
            ("PPS-CF, aluminum tape", "PPS-CF, Al tape (FDM)"), ("PPS-CF, white paint", "PPS-CF, white coat (FDM)"),
            ("PPS-CF, paint sooted", "PPS-CF, fouled coat (FDM)")]
    sc = {r["material"]: r for r in F["fea_scatter"]}
    fig = fig_area()
    ax = fig.add_axes([0.33, 0.17, 0.50, 0.76])
    n = len(rows)
    for i, (lab, key) in enumerate(rows):
        r = sc[key]
        yy = n - 1 - i
        ax.plot([r["arm_mean_C"], r["arm_max_C"]], [yy, yy], color=BLUE, lw=10, solid_capstyle="round", alpha=0.35,
                zorder=2)
        ax.scatter([r["arm_mean_C"]], [yy], s=600, c=BLUE, edgecolors="white", lw=2.5, zorder=3)
        ax.text(r["arm_max_C"] + 4, yy, f"{r['arm_mean_C']:.0f} °C", va="center", color=INK,
                bbox=dict(fc="white", ec="none", pad=1), zorder=4)
    ax.axvline(100, color=INK, lw=2.2, ls=(0, (5, 4)))
    ax.text(100, n - 0.4, "PPS-CF Tg 100 °C", ha="center", va="bottom", color=INK,
            bbox=dict(fc="white", ec="none", pad=2), zorder=5)
    ax.set_yticks(range(n))
    ax.set_yticklabels([r[0] for r in rows][::-1], color=INK)
    ax.set_xlim(30, 150)
    ax.set_xticks([40, 80, 120])
    ax.set_xticklabels(["40 °C", "80 °C", "120 °C"])
    ax.set_ylim(-0.6, n + 0.2)
    ax.spines["left"].set_visible(False)
    paste_fig(im, fig)
    text(d, (MARGIN, H - 70), "CalculiX: parked recoater arm, mean (dot) to hottest point", fill=INK2)
    return im


def v_printed_stiff(s):
    im, d = canvas(s["title"])
    rr = {(r["material"]): r for r in F["fea_recoater"]}
    base = None
    for k, r in rr.items():
        if k.startswith("6061"):
            base = abs(r["drag_z_um_per_N"])
    rows = [("6061 aluminum, 45 °C", "6061-T6"), ("PPA-CF, taped, 60 °C", "PPA-CF, Al tape (FDM)"),
            ("PPS-CF, taped, 60 °C", "PPS-CF, Al tape (FDM)"), ("PPS-CF, black, 100 °C", "PPS-CF (FDM)"),
            ("PC, white, 59 °C", "PC, white coat (FDM)")]
    fig = fig_area()
    ax = fig.add_axes([0.33, 0.26, 0.50, 0.68])
    n = len(rows)
    for i, (lab, key) in enumerate(rows):
        v = abs(rr[key]["drag_z_um_per_N"])
        yy = n - 1 - i
        ax.barh([yy], [v], height=0.6, color=BLUE if not key.startswith("6061") else AQUA, zorder=2)
        ax.text(v + 1.2, yy, "1×" if key.startswith("6061") else f"{v / base:.0f}×", va="center", color=INK)
    ax.set_yticks(range(n))
    ax.set_yticklabels([r[0] for r in rows][::-1], color=INK)
    ax.set_xlim(0, 64)
    ax.set_xticks([0, 20, 40, 60])
    ax.set_xlabel("Blade movement, µm per newton of drag")
    ax.spines["left"].set_visible(False)
    ax.grid(True, axis="x")
    ax.set_axisbelow(True)
    paste_fig(im, fig)
    text(d, (MARGIN, H - 70), "CalculiX, at each arm's temperature in the scatter", fill=INK2)
    return im


def v_open_questions(s):
    im, d = canvas(s["title"])
    items = [("Prototyping Lab", "A research batch with no fee?", "about $2,000"),
             ("Financial Services", "Small card orders tax-free?", "about $1,000"),
             ("Field evaluation", "Paid from the $35,000?", "$2,500 to $20,000")]
    y = TOP + 50
    text(d, (W - MARGIN, y), "At stake", anchor="ra", fill=INK2)
    y += 100
    for who, q, worth in items:
        d.line((MARGIN, y - 24, W - MARGIN, y - 24), fill=GRID, width=2)
        text(d, (MARGIN, y), who, weight="semibold")
        text(d, (MARGIN, y + 70), q, fill=INK2)
        text(d, (W - MARGIN, y), worth, anchor="ra")
        y += 210
    return im


def v_qcard(s):
    im, d = canvas(None)
    n = s["title"]
    TEXT_LOG.append(220)
    d.text((MARGIN, 300), n, font=font(220, "bold"), fill=BLUE, anchor="ls")
    lines = wrap(s["q"], 80, W - 2 * MARGIN, "semibold")
    for i, line in enumerate(lines):
        TEXT_LOG.append(80)
        d.text((MARGIN, 450 + i * 104), line, font=font(80, "semibold"), fill=INK, anchor="ls")
    text(d, (MARGIN, H - 120), f"Reply in a comment that starts with {n}", fill=INK2)
    return im


def v_close(s):
    im, d = canvas(s["title"])
    qs = [x for x in SC.SCENES if x["visual"] == "qcard"]
    y = TOP + 20
    for x in qs:
        text(d, (MARGIN, y), x["title"], weight="bold", fill=BLUE if False else INK)
        text(d, (MARGIN + 120, y), x["q"])
        y += 92
    text(d, (MARGIN, H - 90), "Bills, designs and simulations: linked in the description", fill=INK2)
    return im


VISUALS = {k[2:]: v for k, v in globals().items() if k.startswith("v_")}


def main(only=None):
    global F
    OUTDIR.mkdir(parents=True, exist_ok=True)
    mpl()
    FACTS.main()
    F = json.loads((HERE / "out" / "facts.json").read_text())
    made = []
    for s in SC.SCENES:
        if only and s["id"] not in only:
            continue
        im = VISUALS[s["visual"]](s)
        p = OUTDIR / f"{s['id']}.png"
        im.save(p)
        made.append(p)
        print("wrote", p)
    assert min(TEXT_LOG) >= BODY_PX, min(TEXT_LOG)
    if not only:
        thumbs = [Image.open(p).resize((480, 270)) for p in made]
        cols = 4
        sheet = Image.new("RGB", (cols * 480 + (cols - 1) * 8, ((len(thumbs) + cols - 1) // cols) * 278), "#999999")
        for i, t in enumerate(thumbs):
            sheet.paste(t, ((i % cols) * 488, (i // cols) * 278))
        sheet.save(OUTDIR / "contact.png")
        print("contact sheet", OUTDIR / "contact.png")


if __name__ == "__main__":
    main(sys.argv[1:] or None)
