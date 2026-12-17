"""Static slides for the back-reflection video (issue 451): one 1920 x 1080 picture a scene, each one message.

    /tmp/venv312/bin/python slides.py [visual ...]     # $BRV_SCRATCH/slides/<scene id>.png (default /tmp/brv)

Every number is read from issue 451's tables in desktop-lpbf/analysis/optics/back-reflection/out/ (loaded below),
or, where the README states a value its tables don't hold directly (the worst cases with the V-coated slide, §10.9),
quoted from the README with the section named in the slide's tag. Each slide's tag says whether its numbers are
simulated or estimates. Renders come from render3d.py (the study's tracer in the FT-1 CAD) and are labeled.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import look as L  # noqa: E402
from look import AQUA, BLUE, INK, INK2, ORANGE, plt  # noqa: E402

from matplotlib.colors import LogNorm  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, Polygon, Rectangle  # noqa: E402

OUT = L.BR / "out"
SIM = L.BR / "sim"
sys.path.insert(0, str(SIM))
SLIDES = L.SCR / "slides"
STILLS = L.SCR / "stills"


def J(name):
    return json.loads((OUT / name).read_text())


AX = (0.0, -30.0)                                   # lens axis on the bed (beamline.AXIS)
PLATE = (-56.0, 56.0, -17.0, 34.0)                  # T3 plate (returns.PLATE)
BLANKS = ((-52.0, 52.0, -14.0, -1.0), (-52.0, 52.0, 2.0, 15.0), (-52.0, 52.0, 18.0, 31.0))


# ---------------------------------------------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------------------------------------------
def outline(ax, keepout=True, lw=2.0):
    x0, x1, y0, y1 = PLATE
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec=INK, lw=lw, zorder=4))
    for a, b, c, d in BLANKS:
        ax.add_patch(Rectangle((a, c), b - a, d - c, fill=False, ec=INK2, lw=1.2, ls=(0, (3, 3)), zorder=4))
    if keepout:
        ax.add_patch(Circle(AX, 15.0, fill=False, ec=ORANGE, lw=2.4, ls=(0, (4, 3)), zorder=5))
    ax.plot(*AX, marker="+", ms=18, mew=3, color=ORANGE, zorder=6)


def blanks_mask(xs, ys):
    X, Y = np.meshgrid(xs, ys)
    m = np.zeros(X.shape, bool)
    for a, b, c, d in BLANKS:
        m |= (X >= a) & (X <= b) & (Y >= c) & (Y <= d)
    return m


def core_map(ax, key, norm):
    z = np.load(OUT / "core_maps.npz")
    xs, ys = z["xs"], z["ys"]
    im = ax.pcolormesh(xs, ys, np.clip(z[key], 1e-4, None), cmap=L.SEQ, norm=norm, shading="auto",
                       rasterized=True)
    outline(ax)
    ax.set_aspect("equal")
    ax.set_xlim(xs[0], xs[-1])
    ax.set_ylim(ys[0], 44.0)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    return im, float(z[key][blanks_mask(xs, ys)].max()), float(z[key].max())


def still(name):
    p = STILLS / name
    if p.exists():
        return plt.imread(p)
    return None


def anchors(name):
    p = STILLS / name
    return json.loads(p.read_text()) if p.exists() else {}


def bg_image(fig, img, rect=(0, 0, 1, 1), alpha=1.0):
    ax = fig.add_axes(rect)
    ax.imshow(img, alpha=alpha)
    ax.set_axis_off()
    return ax


def callout(fig, img_ax, xy_px, text, xytext, ha="left"):
    """A label in figure coordinates with a thin leader to a pixel position in an image axes."""
    img_ax.annotate(text, xy=xy_px, xycoords="data", xytext=xytext, textcoords="figure fraction",
                    fontsize=L.SMALL, color=INK, ha=ha, va="center",
                    bbox=dict(fc="white", ec="none", alpha=0.85, pad=3),
                    arrowprops=dict(arrowstyle="-", color=INK, lw=1.5, shrinkA=4, shrinkB=2))


# ---------------------------------------------------------------------------------------------------------------
# 1. Why aluminum is the problem
# ---------------------------------------------------------------------------------------------------------------
def s_hero(path):
    fig = L.new(None)
    img = still("hero.png")
    if img is not None:
        bg_image(fig, img, rect=(0.18, 0, 1, 1))           # the render's subject moved clear of the title
    fig.text(0.042, 0.88, "Back reflection on FT-1", fontsize=56, weight="semibold", color=INK, va="center")
    fig.text(0.042, 0.80, "Where the light comes back,\nand how we keep it out of the laser", fontsize=L.BODY,
             color=INK, va="top", linespacing=1.3)
    fig.text(0.042, 0.10, "Our numbers are simulated or estimated; none is measured", fontsize=L.SMALL, color=INK2,
             va="center")
    fig.text(0.042, 0.05, "Ray trace: the study's model in the FT-1 CAD", fontsize=L.SMALL, color=INK2,
             va="center")
    return L.save(fig, path)


def s_reflectance(path):
    fig = L.new("At 1,070 nm, aluminum is a mirror", "Published values and estimates · README §1.1, §10.4")
    ax = L.plain(fig.add_axes([0.27, 0.22, 0.36, 0.58]))
    rows = [  # label, low, high, central, kind, note
        ("Polished plate", 0.85, 0.94, 0.90, "mirror", "mirror"),
        ("Melt pool", 0.88, 0.96, 0.88, "mirror", "mirror, estimate"),
        ("Machined plate", 0.80, 0.80, 0.80, "lobe", "fanned out"),
        ("Blasted plate", 0.70, 0.70, 0.70, "diffuse", "scattered, estimate"),
        ("Powder layer", 0.39, 0.59, 0.50, "diffuse", "scattered"),
    ]
    col = {"mirror": BLUE, "lobe": L.RAMP[2], "diffuse": L.RAMP[0]}
    for i, (lab, lo, hi, c, kind, note) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.barh(y, c * 100, height=0.56, color=col[kind], edgecolor="white", linewidth=2)
        if hi > lo:
            ax.plot([lo * 100, hi * 100], [y, y], color=INK, lw=3, solid_capstyle="butt")
            ax.plot([lo * 100, hi * 100], [y, y], "|", color=INK, ms=26, mew=3)
        ax.text(-3, y, lab, ha="right", va="center", fontsize=L.BODY, color=INK)
        rng = f"{lo * 100:.0f}–{hi * 100:.0f} %" if hi > lo else f"{c * 100:.0f} %"
        if lab.startswith("Melt"):
            rng = "about 88 %"
        ax.text(103, y, f"{rng}, {note}", ha="left", va="center", fontsize=L.SMALL, color=INK)
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.set_yticks([])
    ax.set_xticks([0, 50, 100])
    ax.set_xticklabels(["0", "50 %", "100 %"])
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("share of the light reflected", fontsize=L.SMALL, labelpad=10)
    return L.save(fig, path)


def s_fiber_end(path):
    fig = L.new("What breaks is the laser, not the mirrors",
                "Simulated, published and estimated · README §1.3, §2, §3, §10.7")
    ax = L.off(fig.add_axes([0.02, 0.30, 0.58, 0.52]))
    ax.set_xlim(-10, 110)
    ax.set_ylim(-34, 34)
    ax.set_aspect("equal")
    # fiber: coating, cladding, core, coming from the laser on the left, end face at x = 40
    ax.add_patch(Rectangle((-10, -7), 50, 14, fc="#e9ebee", ec="none"))
    ax.add_patch(Rectangle((-10, -4.5), 50, 9, fc="#d6eef5", ec="none"))
    ax.add_patch(Rectangle((-10, -1.0), 50, 2.0, fc=BLUE, ec="none"))
    ax.text(-8, 10.5, "to the laser", fontsize=L.SMALL, color=INK2, va="bottom")
    ax.annotate("", xy=(-9, 9), xytext=(6, 9), arrowprops=dict(arrowstyle="-|>", color=INK2, lw=2))
    # collimator lens and housing
    ax.add_patch(Rectangle((40, -17), 46, 34, fill=False, ec=L.DARK, lw=3))
    lens = Polygon([[76, -10], [79, -6], [79, 6], [76, 10], [73, 6], [73, -6]], fc=L.GLASS, ec=L.DARK, lw=2)
    ax.add_patch(lens)
    ax.text(63, 19, "collimator", fontsize=L.SMALL, color=INK2, ha="center", va="bottom")
    # three returns from the right
    ax.annotate("", xy=(40.5, 0), xytext=(108, 0), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=3.5))
    ax.annotate("", xy=(40.5, 2.8), xytext=(108, 6.5),
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=3.5, connectionstyle="arc3,rad=0"))
    ax.annotate("", xy=(86.5, -14), xytext=(108, -14), arrowprops=dict(arrowstyle="-|>", color=INK, lw=3.5))
    rows = [(BLUE, "In the core: back into the laser"), (ORANGE, "In the cladding: stripped off as heat"),
            (INK, "Missed: heats the collimator housing")]
    y = 0.255
    for c, t in rows:
        fig.patches.append(Rectangle((0.045, y - 0.012), 0.03, 0.024, transform=fig.transFigure, fc=c, ec="none"))
        fig.text(0.09, y, t, fontsize=L.BODY, color=INK, va="center")
        y -= 0.07
    # right: the mirrors' margin
    x = 0.66
    fig.text(x, 0.78, "Scan mirrors", fontsize=L.BODY, weight="semibold", color=INK)
    fig.text(x, 0.715, "full return 3.5 kW/cm²", fontsize=L.SMALL, color=INK)
    fig.text(x, 0.672, "simulated", fontsize=L.SMALL, color=INK2)
    fig.text(x, 0.61, "coatings take 10 MW/cm²", fontsize=L.SMALL, color=INK)
    fig.text(x, 0.567, "published CW test", fontsize=L.SMALL, color=INK2)
    fig.text(x, 0.48, "Isolator", fontsize=L.BODY, weight="semibold", color=INK)
    fig.text(x, 0.425, "none in the makers' sheets", fontsize=L.SMALL, color=INK)
    fig.text(x, 0.37, "free-space: $5,000–15,000", fontsize=L.SMALL, color=INK)
    fig.text(x, 0.327, "estimate", fontsize=L.SMALL, color=INK2)
    fig.text(x, 0.25, "No maker publishes a\nreturned-power limit.", fontsize=L.BODY, color=INK,
             weight="semibold", va="top", linespacing=1.3)
    return L.save(fig, path)


# ---------------------------------------------------------------------------------------------------------------
# 2. Geometry is everything
# ---------------------------------------------------------------------------------------------------------------
def s_center(path):
    import beamline as B
    fig = L.new("The center of the field is the worst place",
                "Simulated · 400 W · polished plate, full trace · README §10.3")
    # left: side view (y, z) with the real chief rays at k 0.72, the bottom 125 mm to scale
    ax = L.off(fig.add_axes([0.03, 0.12, 0.40, 0.70]))
    cfg = B.Config(k2=0.72)
    ys = [-30.0, -14.0, 8.0, 31.0]
    ch = B.chief_angles(cfg, np.array([[0.0, y] for y in ys]))
    ztop = 125.0
    ax.plot([-30, -30], [-4, ztop + 4], color=INK2, lw=1.8, ls=(0, (6, 4)))
    ax.add_patch(Rectangle((PLATE[2], -6), PLATE[3] - PLATE[2], 6, fc=L.METAL, ec=L.DARK, lw=1.5))
    ax.text((PLATE[2] + PLATE[3]) / 2, -10, "plate", ha="center", va="top", fontsize=L.SMALL, color=INK)
    ax.text(-30, ztop + 7, "lens axis", ha="center", va="bottom", fontsize=L.SMALL, color=INK2)
    ax.text(-62, ztop / 2, "to the lens\n(298 mm up)", ha="center", va="center", fontsize=L.SMALL,
            color=INK2, rotation=90, linespacing=1.1)
    for (y, p, d) in zip(ys, ch["p"], ch["d"]):
        # chief ray down from the lens exit to the bed (straight in image space; the glass's small step ignored)
        t = (ztop - p[2]) / (-d[2])
        top = p - t * d
        ax.plot([top[1], p[1]], [top[2], 0], color=ORANGE, lw=3)
        # mirror return from a level plate: z component flipped
        r = np.array([d[0], d[1], -d[2]])
        t2 = (ztop - 0) / r[2]
        end = p + t2 * r
        ax.plot([p[1], end[1]], [0, end[2]], color=BLUE, lw=2.5, ls=(0, (5, 3)))
    ax.set_xlim(-75, 62)
    ax.set_ylim(-24, ztop + 18)
    ax.set_aspect("equal")
    fig.text(0.329, 0.815, "beam", fontsize=L.SMALL, color=INK, va="center")
    fig.text(0.429, 0.815, "flat mirror's return", fontsize=L.SMALL, color=INK, va="center")
    fig.lines.append(plt.Line2D([0.300, 0.322], [0.815, 0.815], transform=fig.transFigure, color=ORANGE, lw=3))
    fig.lines.append(plt.Line2D([0.400, 0.422], [0.815, 0.815], transform=fig.transFigure, color=BLUE, lw=2.5,
                                ls=(0, (3, 2))))
    # right: the polished plate's core map
    ax2 = fig.add_axes([0.47, 0.14, 0.40, 0.62])
    norm = LogNorm(1e-3, 400)
    im, wb, wmax = core_map(ax2, "polished", norm)
    ax2.text(20, -38, "276 W on\nthe lens axis", fontsize=L.SMALL, color=INK, ha="left", va="center",
             linespacing=1.1)
    ax2.text(-60, 38, f"≤ {L.fmt_w(wb)} W over the blanks", ha="left", va="bottom", fontsize=L.BODY, color=INK)
    ax2.text(-58, -38, "15 mm\nkeep-out", ha="left", va="center", fontsize=L.SMALL, color=INK, linespacing=1.1)
    cax = fig.add_axes([0.90, 0.22, 0.012, 0.44])
    cb = fig.colorbar(im, cax=cax, ticks=[1e-3, 1, 100])
    cb.ax.set_yticklabels(["1 mW", "1 W", "100 W"])
    cb.outline.set_visible(False)
    fig.text(0.90, 0.70, "watts into\nthe core", ha="center", fontsize=L.SMALL, color=INK2, linespacing=1.1)
    return L.save(fig, path)


def s_maps_finish(path):
    fig = L.new("Blasted beats polished, and machined is worst",
                "Simulated · into the core · surfaces are estimates · README §10.3")
    norm = LogNorm(1e-3, 400)
    d = J("design.json")
    burst = d["plate_burst"]
    panels = [("polished", "Polished", None), ("milled_x", "Machined", burst["milled_x"]),
              ("blasted", "Blasted", None), ("powder", "Powder", None)]
    for i, (key, name, b) in enumerate(panels):
        ax = fig.add_axes([0.035 + i * 0.225, 0.20, 0.21, 0.42])
        im, wb, _ = core_map(ax, key, norm)
        ax.set_title(name, fontsize=L.SMALL, weight="semibold", loc="left", pad=46)
        ax.text(-60, 46, f"≤ {L.fmt_w(wb)} W", ha="left", va="bottom", fontsize=L.BODY, color=INK)
        if b:
            ax.text(-60, -54, f"{L.fmt_w(b)} W in 1 %\nof spots", ha="left", va="top", fontsize=L.SMALL,
                    color=INK, linespacing=1.1)
    fig.text(0.035, 0.75, "worst over the blanks", fontsize=L.SMALL, color=INK2)
    cax = fig.add_axes([0.925, 0.25, 0.010, 0.32])
    cb = fig.colorbar(im, cax=cax, ticks=[1e-3, 1, 100])
    cb.ax.set_yticklabels(["1 mW", "1 W", "100 W"])
    cb.outline.set_visible(False)
    return L.save(fig, path)


# ---------------------------------------------------------------------------------------------------------------
# 3. The melt pool and the keyhole
# ---------------------------------------------------------------------------------------------------------------
def s_hatch(path):
    d = J("pool_direction.json")
    fig = L.new("Hatch toward the lens axis", "Simulated · 400 W · smooth pool · README §10.4")
    ax = L.plain(fig.add_axes([0.10, 0.20, 0.58, 0.58]))
    ang = np.array(d["angle_from_outward_deg"])
    want = [((16, 20), "16–20 mm"), ((25, 30), "25–30 mm"), ((50, 81), "50–81 mm")]
    shades = [L.RAMP[7], L.RAMP[4], L.RAMP[2]]
    ax.axvspan(90, 180, color=AQUA, alpha=0.10, lw=0)
    ax.axvline(90, color=AQUA, lw=2)
    ax.text(95, 60, "ftctl's rule:\n90° or more from outward", fontsize=L.SMALL, color=INK, va="top",
            linespacing=1.2)
    bands = [tuple(b) for b in d["bands_mm"]]
    ypos = {(16, 20): 1.0, (25, 30): 1.18, (50, 81): 0.80}
    for (band, lab), c in zip(want, shades):
        w = np.array(d["worst_W"][bands.index(band)])
        ax.plot(ang, w, color=c, lw=3.5, marker="o", ms=9, mec="white", mew=1.5)
        ax.annotate(f"{lab}: {L.fmt_w(w[-1])} W", (180, w[-1]), xytext=(182, w[-1] * ypos[band]),
                    textcoords="data", fontsize=L.SMALL, color=INK, va="center", annotation_clip=False)
        if band == (16, 20):
            ax.annotate(f"{L.fmt_w(w[0])} W", (0, w[0]), xytext=(10, 14), textcoords="offset points",
                        fontsize=L.SMALL, color=INK, va="bottom", ha="left")
    ax.set_yscale("log")
    ax.set_ylim(0.5, 60)
    ax.set_xlim(0, 180)
    ax.set_xticks([0, 90, 180])
    ax.set_xticklabels(["outward", "sideways", "toward\nthe axis"])
    ax.set_yticks([1, 10])
    ax.set_yticklabels(["1 W", "10 W"])
    ax.grid(axis="y", color=L.GRID, lw=1)
    fig.text(0.10, 0.81, "watts into the core, by distance from the lens axis", fontsize=L.SMALL, color=INK2)
    return L.save(fig, path)


def s_ripple(path):
    d = J("pool_ripple.json")
    rows = d["rows"]
    lev = d["configs"][0]
    fig = L.new("Ripples don't change the rule", "Simulated · ripples are estimates · ±1 SE · README §10.4")
    ax = L.plain(fig.add_axes([0.36, 0.22, 0.52, 0.58]))
    labels, w, se = [], [], []
    for r in rows:
        if r["Rq_um"] == 0:
            labels.append("smooth (a mirror)")
        else:
            wave = "short waves" if r["lc_um"] < 30 else "long waves"
            labels.append(f"{wave}, {r['Rq_um']:g} µm")
        w.append(r[lev]["worst_core_W_direction_rule"])
        se.append(r[lev]["worst_core_W_direction_rule_standard_error"])
    y = np.arange(len(rows))[::-1]
    w, se = np.array(w), np.array(se)
    ax.axvline(w[0], color=INK2, lw=1.5, ls=(0, (4, 4)))
    ax.errorbar(w, y, xerr=[np.minimum(se, w * 0.95), se], fmt="o", ms=14, color=BLUE, ecolor=BLUE,
                elinewidth=3, capsize=0, mec="white", mew=2)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=L.SMALL, color=INK)
    ax.set_xlim(0, 8)
    ax.set_xticks([0, 2, 4, 6, 8])
    ax.set_xticklabels(["0", "2", "4", "6", "8 W"])
    ax.spines["left"].set_visible(False)
    ax.grid(axis="x", color=L.GRID, lw=1)
    ax.set_xlabel("worst watts into the core, hatch rule on", fontsize=L.SMALL, labelpad=8)
    ax.text(w[0] + 0.15, y[0] + 0.55, f"smooth: {L.fmt_w(w[0])} W", fontsize=L.SMALL, color=INK, va="bottom")
    ax.set_ylim(-0.6, len(rows) - 0.1)
    return L.save(fig, path)


# ---------------------------------------------------------------------------------------------------------------
# 4. The traps
# ---------------------------------------------------------------------------------------------------------------
def s_sign(path):
    db = J("wedge.json")["design_basis"]["core"]
    head = J("design.json")["head"]
    pts = [(-3.0, head["3 deg the wrong way"]["pool_with_direction_rule_W"]),
           (-1.0, db["head tilted 1 deg the wrong way"]["worst_with_direction_rule_W"]),
           (0.0, db["level"]["worst_with_direction_rule_W"]),
           (0.5, db["head tilted 0.5 deg the right way"]["worst_with_direction_rule_W"]),
           (1.0, db["head tilted 1 deg the right way"]["worst_with_direction_rule_W"]),
           (3.0, db["head tilted 3 deg the right way"]["worst_with_direction_rule_W"])]
    fig = L.new("Trap 2: a head tilted the wrong way", "Simulated · 400 W · uncoated slide · README §10.4, §10.8")
    ax = L.plain(fig.add_axes([0.10, 0.20, 0.55, 0.58]))
    ax.axvspan(-3.4, 0, color=ORANGE, alpha=0.08, lw=0)
    x, w = zip(*pts)
    ax.plot(x, w, color=BLUE, lw=3.5, marker="o", ms=13, mec="white", mew=2, zorder=3)
    for xi, wi in pts:
        off, va = ((0, -22), "top") if xi == 0.5 else ((0, 18), "bottom")
        if xi == -3.0:
            off, va = ((22, 0), "center")
        ax.annotate(f"{L.fmt_w(wi)} W", (xi, wi), xytext=off, textcoords="offset points",
                    ha="left" if xi == -3.0 else "center", va=va, fontsize=L.SMALL, color=INK)
    ax.set_yscale("log")
    ax.set_ylim(0.5, 600)
    ax.set_xlim(-3.4, 3.4)
    ax.set_xticks([-3, -1, 0, 1, 3])
    ax.set_xticklabels(["3°", "1°", "level", "1°", "3°"])
    ax.set_yticks([1, 10, 100])
    ax.set_yticklabels(["1 W", "10 W", "100 W"])
    ax.grid(axis="y", color=L.GRID, lw=1)
    ax.text(-1.3, 450, "the wrong way", ha="center", va="top", fontsize=L.SMALL, color=INK)
    ax.text(1.7, 450, "the right way", ha="center", va="top", fontsize=L.SMALL, color=INK)
    fig.text(0.10, 0.81, "worst watts into the core from the melt pool", fontsize=L.SMALL, color=INK2)
    pol = J("returns.json")["head_tilt"]["rows"]
    wrong = [r["worst_W"] for r in pol if r["surface"] == "polished" and r["head_tilt_deg"] == -3.0]
    fig.text(0.71, 0.66, "Polished plate,\n3° the wrong way", fontsize=L.BODY, color=INK, va="top",
             linespacing=1.25)
    fig.text(0.71, 0.52, f"{min(wrong):.0f}–{max(wrong):.0f} W", fontsize=44, weight="semibold", color=INK,
             va="top")
    fig.text(0.71, 0.43, "into the core", fontsize=L.SMALL, color=INK2, va="top")
    return L.save(fig, path)


def s_skim(path):
    s = J("sensitivity.json")["blasted"]
    d = J("design.json")
    fig = L.new("Trap 4: a plate with a sheen", "Simulated · surfaces are estimates · README §10.3")
    ax = L.plain(fig.add_axes([0.27, 0.22, 0.30, 0.58]))

    def rng(slope):
        ws = [r["worst_W"] for r in s if abs(r["rms_slope_rad"] - slope) / slope < 0.12]
        ps = [r["worst_p99_W"] for r in s if abs(r["rms_slope_rad"] - slope) / slope < 0.12]
        return min(ws), max(ws), min(ps), max(ps)

    rows = [("Machined", d["plate_mean"]["milled_x"], d["plate_burst"]["milled_x"], L.RAMP[7]),
            ("Ground", d["plate_mean"]["ground_x"], d["plate_burst"]["ground_x"], L.RAMP[7])]
    for slope, name, c in ((0.05, "Light blast, sheen", L.RAMP[5]), (0.1, "Medium blast", L.RAMP[3]),
                           (0.2, "Heavier blast", L.RAMP[1])):
        lo, hi, plo, phi = rng(slope)
        rows.append((name, hi, phi, c))
    rows.append(("Matte blast", d["plate_mean"]["blasted"], d["plate_burst"]["blasted"], L.RAMP[0]))
    y = np.arange(len(rows))[::-1]
    for yi, (lab, w, b, c) in zip(y, rows):
        ax.barh(yi, b, height=0.6, color="#f1f2f4", edgecolor="none")
        ax.barh(yi, w, height=0.6, color=c, edgecolor="white", linewidth=2)
        ax.text(-0.25, yi, lab, ha="right", va="center", fontsize=L.SMALL, color=INK)
        ax.text(max(b, w) + 0.4, yi, f"{L.fmt_w(w)} W · {L.fmt_w(b)} W", ha="left", va="center",
                fontsize=L.SMALL, color=INK)
    ax.set_xlim(0, 24)
    ax.set_yticks([])
    ax.set_xticks([0, 10, 20])
    ax.set_xticklabels(["0", "10", "20 W"])
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("watts into the core: worst · in 1 % of spots", fontsize=L.SMALL, labelpad=8)
    fig.text(0.79, 0.70, "As drawn:", fontsize=L.SMALL, weight="semibold", color=INK, va="top")
    fig.text(0.79, 0.64, "even matte\nRa 1.5–3 µm\nno facing marks\nno lamp\nreflection", fontsize=L.SMALL,
             color=INK, va="top", linespacing=1.25)
    return L.save(fig, path)


# ---------------------------------------------------------------------------------------------------------------
# 5. Stray light
# ---------------------------------------------------------------------------------------------------------------
def s_ghost(path):
    import beamline as B
    th = J("thermal.json")["ghosts"]["uncoated slide, level"]
    up = [r for r in th if r["face"] == "slide, upper face"]
    bare = [r for r in up if r["on"] == "bare 6061"][0]
    anod = [r for r in up if r["on"] == "black anodize"][0]
    gh = J("stray.json")["ghosts"]
    unc = [g for g in gh["uncoated slide, level"] if g["face"] == "slide, upper face"][0]
    vco = [g for g in gh["V-coated slide, level"] if g["face"] == "slide, upper face"][0]
    fig = L.new("Ghosts: why the beam tube is bare inside", "Simulated · rises are estimates · README §10.6")
    ax = L.off(fig.add_axes([0.03, 0.115, 0.40, 0.745]))
    # side view with real heights (mm): slide 130-131, window 152-157, tube to the lens exit at 298
    zs = B.SLIDE_Z[1]
    ax.add_patch(Rectangle((-51, B.SLIDE_Z[0]), 102, 1.6, fc=L.GLASS, ec=L.DARK, lw=1))
    ax.add_patch(Rectangle((-50, B.WIN_Z[0]), 100, 5, fc=L.GLASS, ec=L.DARK, lw=1))
    for x in (-44, 44):
        ax.add_patch(Rectangle((x - (4 if x > 0 else 0), 160), 4, B.LENS_BOT - 164, fc=L.METAL, ec="none"))
    ax.add_patch(Rectangle((-40, B.LENS_BOT), 80, 30, fc="#eef0f3", ec=L.DARK, lw=2))
    ax.text(0, B.LENS_BOT + 15, "lens", ha="center", va="center", fontsize=L.SMALL, color=INK)
    ax.text(-58, (B.SLIDE_Z[0] + B.SLIDE_Z[1]) / 2, "cover slide", ha="right", va="center",
            fontsize=L.SMALL, color=INK)
    ax.text(-58, (B.WIN_Z[0] + B.WIN_Z[1]) / 2 + 6, "window", ha="right", va="center", fontsize=L.SMALL,
            color=INK)
    ax.text(-58, 230, "beam\ntube", ha="right", va="center", fontsize=L.SMALL, color=INK, linespacing=1.1)
    ax.add_patch(Rectangle((-56, -8), 112, 8, fc=L.METAL, ec=L.DARK, lw=1))
    ax.text(0, -14, "plate (focus)", ha="center", va="top", fontsize=L.SMALL, color=INK)
    # forward cone to the focus at z = 0 (half-width at the lens exit from the beam: 2.5 mm x 298/254)
    hw = 2.5 * B.LENS_BOT / B.F * 3.0                    # drawn 3x wider so it reads
    ax.add_patch(Polygon([[-hw, B.LENS_BOT], [hw, B.LENS_BOT], [0, 0]], fc=ORANGE, alpha=0.35, ec="none"))
    # ghost: reflected at the slide's upper face, focusing at the mirror image of the focus, 2 x 131 = 262
    zg = 2 * zs
    wz = hw * (B.LENS_BOT - zs) / B.LENS_BOT
    xg = wz * (zg - zs) / zs
    ax.add_patch(Polygon([[-wz, zs], [wz, zs], [0, zg]], fc=BLUE, alpha=0.45, ec="none"))
    ax.plot([0], [zg], marker="*", ms=26, color=BLUE, mec="white", mew=1.5)
    ax.text(10, zg, "ghost focus", ha="left", va="center", fontsize=L.SMALL, color=INK)
    ax.set_xlim(-110, 75)
    ax.set_ylim(-30, B.LENS_BOT + 40)
    ax.set_aspect("equal")
    # right: the numbers
    x0 = 0.47
    fig.text(x0, 0.78, "Uncoated slide", fontsize=L.BODY, weight="semibold", color=INK)
    fig.text(x0, 0.72, f"{unc['P_W']:.0f} W, up to {unc['worst_Wcm2'] / 1e3:.0f} kW/cm²", fontsize=L.SMALL, color=INK)
    fig.text(x0, 0.62, "V-coated slide", fontsize=L.BODY, weight="semibold", color=INK)
    fig.text(x0, 0.56, f"{vco['P_W']:.2f} W, up to {vco['worst_Wcm2'] / 1e3:.0f} kW/cm²", fontsize=L.SMALL,
             color=INK)
    fig.text(x0, 0.44, "If parked (uncoated slide)", fontsize=L.BODY, weight="semibold", color=INK)
    fig.text(x0, 0.38, f"black anodize  +{round(anod['parked_dT_K'], -1):.0f} K", fontsize=L.SMALL, color=INK)
    fig.text(x0, 0.33, f"bare aluminum  +{round(bare['parked_dT_K'], -1):.0f} K", fontsize=L.SMALL, color=INK)
    fig.text(x0, 0.20, "Tilting the glass moves the ghost;\nit doesn't dim it.", fontsize=L.SMALL, color=INK,
             linespacing=1.25)
    return L.save(fig, path)


def s_parts(path):
    fig = L.new("Parts to keep an eye on", "Simulated and estimated · README §10.5, §10.7")
    img = still("parts.png")
    an = anchors("parts_anchors.json")
    if img is not None:
        iax = bg_image(fig, img, rect=(0.02, 0.10, 0.58, 0.74))
        h, w = img.shape[:2]
        lab = {"o_rings": ("O-rings: 1.3–3.8 W on their\nring; limit 204 °C", (0.64, 0.74)),
               "camera_port": ("Camera port: 0.6 W; its\nfilter blocks 1,070 nm", (0.64, 0.58))}
        for k, (t, xy) in lab.items():
            if k in an:
                callout(fig, iax, an[k], t, xy)
    else:
        fig.text(0.64, 0.74, "O-rings: 1.3–3.8 W on their\nring; limit 204 °C", fontsize=L.SMALL, va="center")
        fig.text(0.64, 0.58, "Camera port: 0.6 W; its\nfilter blocks 1,070 nm", fontsize=L.SMALL, va="center")
    fig.text(0.64, 0.44, "O₂ sensor: outside the box", fontsize=L.SMALL, color=INK, va="center")
    fig.text(0.64, 0.36, "Printed parts: none inside", fontsize=L.SMALL, color=INK, va="center")
    fig.text(0.64, 0.24, "Box air: up to 44 °C, an upper\nbound; ftctl holds at 45 °C", fontsize=L.SMALL,
             color=INK, va="center", linespacing=1.25)
    return L.save(fig, path)


# ---------------------------------------------------------------------------------------------------------------
# 6. What we do about it
# ---------------------------------------------------------------------------------------------------------------
def s_made(path):
    d = J("design.json")
    base = d["baseline"]
    steps = d["steps"]
    rows = [("Before the changes", base["worst_core_W"], base["worst_cladding_W"], "parked keyhole"),
            ("+ speed floor", steps[0]["worst_core_W"], steps[0]["worst_cladding_W"], "melt pool"),
            ("+ hatch rule", steps[1]["worst_core_W"], steps[1]["worst_cladding_W"], "machined plate"),
            ("+ blasted plates", steps[2]["worst_core_W"], steps[2]["worst_cladding_W"], "melt pool"),
            ("+ V-coated slide", steps[3]["worst_core_W"], steps[3]["worst_cladding_W"], "melt pool")]
    fig = L.new("Already in ftctl and the design", "Simulated · 400 W · worst over the blanks · README §10.8")
    ax = L.plain(fig.add_axes([0.30, 0.18, 0.41, 0.60]))
    y = np.arange(len(rows))[::-1] * 1.0
    for yi, (lab, core, clad, why) in zip(y, rows):
        ax.barh(yi + 0.19, core, height=0.34, color=BLUE, edgecolor="white", linewidth=2)
        ax.barh(yi - 0.19, clad, height=0.34, color=ORANGE, edgecolor="white", linewidth=2)
        ax.text(-0.03, yi + 0.19, lab, ha="right", va="center", fontsize=L.SMALL, color=INK,
                transform=ax.get_yaxis_transform())
        ax.text(-0.03, yi - 0.22, f"worst: {why}", ha="right", va="center", fontsize=L.SMALL, color=INK2,
                transform=ax.get_yaxis_transform())
        cw = f"{core:.3g}" if 1 <= core < 10 else L.fmt_w(core)
        ax.text(core * 1.15, yi + 0.21, f"{cw} W", va="center", fontsize=L.SMALL, color=INK)
        ax.text(clad * 1.15, yi - 0.21, f"{L.fmt_w(clad)} W", va="center", fontsize=L.SMALL, color=INK)
    ax.set_xscale("log")
    ax.set_xlim(0.3, 400)
    ax.set_yticks([])
    ax.set_xticks([1, 10, 100])
    ax.set_xticklabels(["1 W", "10 W", "100 W"])
    ax.spines["left"].set_visible(False)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    fig.text(0.33, 0.81, "into the core", fontsize=L.SMALL, color=INK, va="center")
    fig.text(0.53, 0.81, "into the cladding", fontsize=L.SMALL, color=INK, va="center")
    fig.patches.append(Rectangle((0.312, 0.80), 0.012, 0.022, transform=fig.transFigure, fc=BLUE, ec="none"))
    fig.patches.append(Rectangle((0.512, 0.80), 0.012, 0.022, transform=fig.transFigure, fc=ORANGE, ec="none"))
    fig.text(0.78, 0.74, "Also done", fontsize=L.SMALL, weight="semibold", color=INK, va="top")
    fig.text(0.78, 0.68, "15 mm keep-out\nbit 3 checked\nbefore arming\nbare beam tube", fontsize=L.SMALL,
             color=INK, va="top", linespacing=1.3)
    fig.text(0.78, 0.36, "In the procedure", fontsize=L.SMALL, weight="semibold", color=INK, va="top")
    fig.text(0.78, 0.30, "ladder plates\nlean away", fontsize=L.SMALL, color=INK, va="top", linespacing=1.3)
    return L.save(fig, path)


def s_tilt1(path):
    d = J("design.json")
    ho = {(h["head_tilt"], h["slide"]): h for h in d["head_options"]}
    lev = ho[("none", "V-coated")]
    one = ho[("1 deg the right way", "V-coated")]
    wrong1 = ho[("1 deg the wrong way", "V-coated")]
    fig = L.new("Proposed: tilt the head 1°, about the bed", "Simulated · V-coated slide · README §10.8, §10.9")
    # left: the numbers
    fig.text(0.05, 0.77, "Melt pool, worst", fontsize=L.BODY, weight="semibold", color=INK)
    fig.text(0.05, 0.70, f"core {lev['worst_core_W']:.2f} → {one['worst_core_W']:.1f} W", fontsize=L.BODY,
             color=INK)
    fig.text(0.05, 0.64, f"cladding {lev['worst_cladding_W']:.0f} → {one['worst_cladding_W']:.1f} W",
             fontsize=L.BODY, color=INK)
    fig.text(0.05, 0.53, f"1° the wrong way:\n{wrong1['worst_core_W']:.0f} W into the core", fontsize=L.BODY,
             color=INK, va="top", linespacing=1.25)
    fig.text(0.05, 0.36, "A shim, plus the head\nmoved 6 mm back,\naway from the plate", fontsize=L.BODY,
             color=INK, va="top", linespacing=1.25)
    # right: the guide-beam sign check
    ax = L.off(fig.add_axes([0.44, 0.06, 0.50, 0.52]))
    ax.set_xlim(-60, 75)
    ax.set_ylim(-12, 95)
    ax.set_aspect("equal")
    ax.add_patch(Rectangle((-55, -6), 110, 6, fc=L.METAL, ec=L.DARK, lw=1.5))
    ax.text(-57, -3, "plate", ha="right", va="center", fontsize=L.SMALL, color=INK)
    ax.add_patch(Rectangle((-51, 0), 32, 50, fc="#f1f2f4", ec=L.DARK, lw=1.5))
    ax.text(-35, 25, "50 mm\nblock", ha="center", va="center", fontsize=L.SMALL, color=INK, linespacing=1.1)
    ax.plot([-50, 40], [50.5, 50.5], color=INK, lw=3)
    ax.text(42, 50.5, "card", va="center", fontsize=L.SMALL, color=INK)
    # guide beam leaning outward (+y to the right): the level head's lean, and with the tilt (angles exaggerated)
    for lean, c, ls, lab in ((math.radians(8.0), INK2, (0, (5, 3)), "level"),
                             (math.radians(16.0), ORANGE, "-", "tilted")):
        x_plate = 22.0
        xc = x_plate - math.tan(lean) * 50.5
        ax.plot([x_plate - math.tan(lean) * 90, x_plate], [90, 0], color=c, lw=3, ls=ls)
        ax.plot([xc], [50.5], "o", ms=11, color=c, mec="white", mew=1.5, zorder=5)
    ax.plot([22], [0], "o", ms=11, color=INK, mec="white", mew=1.5, zorder=5)
    ax.text(13.5, 80, "level", fontsize=L.SMALL, color=INK, va="center", ha="left")
    ax.text(11, 25, "tilted", fontsize=L.SMALL, color=INK, va="center", ha="right")
    ax.text(30, 4, "mark on the plate", fontsize=L.SMALL, color=INK, va="bottom")
    ax.text(-58, 92, "angles\nexaggerated", fontsize=L.SMALL, color=INK2, va="top", linespacing=1.1)
    fig.text(0.44, 0.80, "Mark with the head level, then tilted.\nRight way: the offset grows by 0.87 mm.\n"
             "Shrinks: wrong sign.", fontsize=L.SMALL, color=INK, va="top", linespacing=1.25)
    return L.save(fig, path)


def s_watch(path):
    ring = J("ring.json")
    fig = L.new("Proposed: catch what's left, and ask IPG",
                "Simulated · costs are estimates · README §10.7, §10.8")
    img = still("inputblock.png")
    an = anchors("inputblock_anchors.json")
    if img is not None:
        iax = bg_image(fig, img, rect=(0.02, 0.10, 0.50, 0.74))
        if "port_face" in an:
            callout(fig, iax, an["port_face"], "return ring here", (0.40, 0.80))
    items = [("Return ring, Ø12 bore", "collimator face: 65 → 9.6 W; ~$50"),
             ("Two thermocouples", "trip at +10 K; ~$200"),
             ("Return photodiode", "microseconds; ~$1,000"),
             ("Ask IPG (serial number)", "core and cladding limits")]
    y = 0.76
    for head, sub in items:
        fig.text(0.56, y, head, fontsize=L.BODY, weight="semibold", color=INK, va="top")
        fig.text(0.56, y - 0.065, sub, fontsize=L.SMALL, color=INK2, va="top")
        y -= 0.165
    _ = ring
    return L.save(fig, path)


def s_worst(path):
    fig = L.new("What's left: a few watts from the melt pool", "Simulated · 400 W · V-coated slide · README §10.9")
    rows = [("Melt pool, smooth", "4.65", "18"),
            ("Melt pool, rippled", "1.9–5.2", "up to 23"),
            ("Head tilted 1° (proposed)", "1.3", "9.2"),
            ("Moving keyhole", "0.63", "3.9"),
            ("Blasted plate", "0.061", "0.82"),
            ("Powder", "0.018", "0.35")]
    x0, x1, x2 = 0.05, 0.55, 0.72
    y = 0.74
    fig.text(x1, y + 0.07, "core", fontsize=L.SMALL, color=INK2, ha="right")
    fig.text(x2, y + 0.07, "cladding", fontsize=L.SMALL, color=INK2, ha="right")
    for i, (a, b, c) in enumerate(rows):
        wt = "semibold" if i == 0 else "regular"
        fig.text(x0, y, a, fontsize=L.BODY, color=INK, weight=wt, va="center")
        fig.text(x1, y, f"{b} W", fontsize=L.BODY, color=INK, weight=wt, va="center", ha="right")
        fig.text(x2, y, f"{c} W", fontsize=L.BODY, color=INK, weight=wt, va="center", ha="right")
        if i < len(rows) - 1:
            fig.lines.append(plt.Line2D([x0, x2], [y - 0.05, y - 0.05], transform=fig.transFigure, color=L.GRID,
                                        lw=1.5))
        y -= 0.10
    fig.text(0.77, 0.74, "Before: 150 W\n(parked keyhole)", fontsize=L.SMALL, color=INK, va="top",
             linespacing=1.3)
    fig.text(0.77, 0.52, "Ripples:\nestimates", fontsize=L.SMALL, color=INK, va="top", linespacing=1.3)
    fig.text(0.77, 0.32, "No maker\npublishes\na limit", fontsize=L.SMALL, color=INK, va="top",
             linespacing=1.3)
    return L.save(fig, path)


# ---------------------------------------------------------------------------------------------------------------
# 7. Checklist
# ---------------------------------------------------------------------------------------------------------------
def s_checklist(path):
    fig = L.new("Checklist", "From README §5.5, §5.6 and §10.8")
    left = ["Ask IPG, with the serial number", "Status at power-up: bit 3 off",
            "Telecentricity: 50 W, 2 heights", "First light: 50 W lines, blasted",
            "Head tilt: sign and pivot checks"]
    right = ["Matte blasted plate, no sheen", "First layers on powder", "Every mark through ftctl",
             "Ladder plates lean away", "Camera filter in", "No printed parts in the box",
             "Bit 3 trips: stop, find out why"]
    fig.text(0.05, 0.80, "At startup", fontsize=L.BODY, weight="semibold", color=INK, va="top")
    fig.text(0.53, 0.80, "Every build", fontsize=L.BODY, weight="semibold", color=INK, va="top")
    for x, items in ((0.05, left), (0.53, right)):
        y = 0.70
        for t in items:
            ind = t.startswith("    ")
            if not ind:
                fig.patches.append(Rectangle((x, y - 0.028), 0.016, 0.028, transform=fig.transFigure,
                                             fill=False, ec=INK, lw=2))
            fig.text(x + 0.03, y - 0.014, t.strip(), fontsize=L.SMALL, color=INK, va="center")
            y -= 0.075
    return L.save(fig, path)


def s_outro(path):
    fig = L.new("Where it all comes from", None)
    lines = [("The two studies, with every number in this video", "issue 451 · desktop-lpbf/analysis/optics/back-reflection/"),
             ("The scripts that made this video", "desktop-lpbf/media/back-reflection/"),
             ("Questions", "comment on issue 451"),
             ("Narration", "Kokoro TTS, voice af_heart"),
             ("Ray traces", "the study's sim/beamline.py, in the FT-1 CAD")]
    y = 0.74
    for a, b in lines:
        fig.text(0.06, y, a, fontsize=L.BODY, weight="semibold", color=INK, va="top")
        fig.text(0.06, y - 0.065, b, fontsize=L.SMALL, color=INK2, va="top")
        y -= 0.14
    return L.save(fig, path)


SLIDES_FN = {"hero": s_hero, "reflectance": s_reflectance, "fiber_end": s_fiber_end, "center": s_center,
             "maps_finish": s_maps_finish, "hatch": s_hatch, "ripple": s_ripple, "sign": s_sign, "skim": s_skim,
             "ghost": s_ghost, "parts": s_parts, "made": s_made, "tilt1": s_tilt1, "watch": s_watch,
             "worst": s_worst, "checklist": s_checklist, "outro": s_outro}


def main(names):
    import scenes as SC
    todo = [s for s in SC.SCENES if s["visual"] in SLIDES_FN and (not names or s["visual"] in names)]
    for s in todo:
        p = SLIDES_FN[s["visual"]](SLIDES / f"{s['id']}.png")
        print("wrote", p, flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
