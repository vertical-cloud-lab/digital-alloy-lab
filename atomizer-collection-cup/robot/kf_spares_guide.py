"""The spare KF parts, drawn: where the calipers go on a spare KF blank, centering ring and clamp, and which reading
means KF-50.

    python robot/kf_spares_guide.py     # writes robot/out/img/kf_spares_guide.png

This is item 5 on the current measuring sheet (measuring_sheet.py's MACHINE list) and item 18 on the Dec 24 one
(commit 4b624328). kf_clamp_guide.py does the same for the clamp on the cone (item 8 now, item 5 on Dec 24). The lab
has spare KF blanks, clamps and centering rings in the cabinet (issue 646, Dec 23 status), not yet confirmed as KF-50. If they are, a standard-bore ring replaces
the catalog cup's BOM line K8 (catalog/BOM.md), a blank is what item 9 levels on, and a clamp is a spare for the
machine. The parts are drawn to scale from params.py's KF50 (vendor drawings: Lesker, McMaster, A&N, in
bom/vendor_dims.json); the other sizes' flange ODs are ISO 2861's.
"""

import sys
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, Polygon, Rectangle, Wedge  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import params as P  # noqa: E402

OUT = HERE / "out" / "img" / "kf_spares_guide.png"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})

RED, BLUE, GRAY, INK = "#c0392b", "#1f5fa8", "#777777", "#111111"
STEEL, STEEL_DK, JAW, ORING = "#d5d9de", "#aab1b9", "#4a4f55", "#6b4226"

K = P.KF50
R_FL = K.flange_od / 2                  # 37.47: KF-50 flange OD 74.93 (ISO 2861: 75.0)
R_HUB = K.hub_od / 2                    # 29.3: where the 15 deg back taper meets the hub
T_HUB, T_RIM = K.lip, 2.9               # 5.08 at the hub, 2.9 at the rim (bom/vendor_dims.json)
R_BORE = K.ring_id / 2                  # 24.85: ring bore 49.4 (Lesker) to 50.0 (McMaster, A&N)
R_BODY = K.ring_body_od / 2             # 25.95: the ring's body
R_RIB = K.ring_od / 2                   # 26.67: its rib = the O-ring's ID (AS568-330, 53.34 x 5.33)
CS = K.oring_cs                         # 5.33
ORING_OD = K.ring_od + 2 * CS           # 64.0
RING_H = 7.98                           # the ring body's height (McMaster 4518K65)
CONE_BORE = P.CONE_KF.bore              # 48.88: the cone's bore, measured 2026-12-04
R_CLAMP, W_CLAMP = 47.0, 22.0           # a clamp's band (vendors: 82-94 OD, 16-26.4 wide)


def arrow(ax, p0, p1, color=RED, lw=1.6):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="<|-|>", mutation_scale=11, lw=lw, color=color, shrinkA=0,
                                 shrinkB=0, zorder=9))


def blade(ax, x_face, y0, y1, side, w=5.0, tip=4.0):
    """A caliper jaw: measuring face at x_face, from y0 (the tip) to y1; the jaw lies on `side` (-1 left, +1 right)."""
    xo = x_face + side * w
    tip_y = y0 + tip if y1 > y0 else y0 - tip
    ax.add_patch(Polygon([(x_face, y0), (x_face, y1), (xo, y1), (xo, tip_y)], closed=True, fc=JAW, ec="k", lw=0.6,
                         zorder=7))


def setup(ax, xlim, ylim):
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)


def caption(ax, text):
    ax.text(0.5, 0.0, text, transform=ax.transAxes, ha="center", va="top", fontsize=10, color=GRAY)


def lines(ax, items, y=0.98, width=44, dy=0.072):
    """Stack text lines in axes fraction: items are (text, dict of text kwargs), each wrapped at `width`."""
    for text, kw in items:
        if text == "":
            y -= dy * 0.45
            continue
        style = dict(fontsize=11.5, color=INK, ha="left", va="top")
        style.update(kw)
        indent = style.pop("indent", 0.0)
        w = style.pop("width", width)
        wrapped = textwrap.wrap(text, w)
        ax.text(0.02 + indent, y, "\n".join(wrapped), transform=ax.transAxes, linespacing=1.25, **style)
        y -= dy * len(wrapped)


# ------------------------------------------------------------------------------------------- the parts
def blank_face(ax):
    setup(ax, (-50, 50), (-46, 46))
    ax.add_patch(Circle((0, 0), R_FL, fc=STEEL, ec="k", lw=1.0, zorder=2))
    ax.add_patch(Circle((0, 0), K.recess_d / 2, fc="none", ec=STEEL_DK, lw=0.9, ls="--", zorder=3))
    ax.text(0, 0, "solid disc", ha="center", va="center", fontsize=10, color="#444", zorder=4)
    ax.text(0, -R_FL - 3, "the rim", ha="center", va="top", fontsize=9.5, color="#444")
    caption(ax, "what it looks like (face)")


def blank_measure(ax):
    """Edge-on, the sealing face up: the outside jaws close on the rim."""
    setup(ax, (-58, 58), (-30, 34))
    prof = [(-R_FL, 0), (R_FL, 0), (R_FL, -T_RIM), (R_HUB, -T_HUB), (-R_HUB, -T_HUB), (-R_FL, -T_RIM)]
    ax.add_patch(Polygon(prof, closed=True, fc=STEEL, ec="k", lw=1.0, zorder=3))
    for s in (-1, 1):
        blade(ax, s * R_FL, -14, 22, s)
    ax.add_patch(Rectangle((-R_FL - 9, 22), 2 * R_FL + 26, 6, fc=JAW, ec="k", lw=0.6, zorder=7))
    arrow(ax, (-R_FL, 12), (R_FL, 12))
    ax.text(0, 14, "flange OD", ha="center", va="bottom", fontsize=12, color=RED, fontweight="bold", zorder=10)
    ax.text(0, -T_HUB - 2.5, "about 5 thick", ha="center", va="top", fontsize=9.5, color="#444")
    ax.text(-R_FL - 7, -20, "outside jaws", ha="left", va="top", fontsize=9.5, color=JAW)
    caption(ax, "measure it edge-on, jaws on the rim")


def ring_face(ax):
    setup(ax, (-50, 50), (-46, 46))
    ax.add_patch(Wedge((0, 0), ORING_OD / 2, 0, 360, width=CS, fc=ORING, ec="k", lw=0.8, zorder=2))
    ax.add_patch(Wedge((0, 0), R_RIB, 0, 360, width=R_RIB - R_BORE, fc=STEEL_DK, ec="k", lw=0.8, zorder=3))
    ax.text(0, 0, "hole\n(the bore)", ha="center", va="center", fontsize=9.5, color="#444")
    ax.annotate("O-ring", (ORING_OD / 2 * 0.70, -ORING_OD / 2 * 0.72), (22, -42), fontsize=9.5, color="#444",
                arrowprops=dict(arrowstyle="-", lw=0.6, color="#444"), ha="left", va="center")
    ax.annotate("metal ring", (-R_RIB * 0.72, R_RIB * 0.70), (-48, 40), fontsize=9.5, color="#444",
                arrowprops=dict(arrowstyle="-", lw=0.6, color="#444"), ha="left", va="center")
    caption(ax, "what it looks like (face)")


def ring_measure(ax):
    """Cut through the middle: the inside jaws spread in the bore; the outside jaws close on the O-ring."""
    setup(ax, (-58, 58), (-34, 34))
    h = RING_H
    for s in (-1, 1):
        body = [(s * R_BORE, -h / 2), (s * R_BODY, -h / 2), (s * R_BODY, -1.0), (s * R_RIB, -0.6),
                (s * R_RIB, 0.6), (s * R_BODY, 1.0), (s * R_BODY, h / 2), (s * R_BORE, h / 2)]
        ax.add_patch(Polygon(body, closed=True, fc=STEEL_DK, ec="k", lw=0.8, zorder=3))
        ax.add_patch(Circle((s * (R_RIB + CS / 2), 0), CS / 2, fc=ORING, ec="k", lw=0.8, zorder=3))
        blade(ax, s * R_BORE, -2.0, 24, -s, w=3.0, tip=2.0)          # inside jaws, from above
        blade(ax, s * ORING_OD / 2, 3.0, -24, s, w=4.0, tip=3.0)      # outside jaws, from below
    arrow(ax, (-R_BORE, 12), (R_BORE, 12))
    ax.text(0, 14, "bore", ha="center", va="bottom", fontsize=12, color=RED, fontweight="bold", zorder=10)
    ax.text(0, 27, "inside jaws (small top pair)", ha="center", va="bottom", fontsize=9.5, color=JAW)
    arrow(ax, (-ORING_OD / 2, -14), (ORING_OD / 2, -14), color=BLUE)
    ax.text(0, -16, "across the O-ring", ha="center", va="top", fontsize=11, color=BLUE, fontweight="bold",
            zorder=10)
    ax.text(0, -27, "outside jaws", ha="center", va="top", fontsize=9.5, color=JAW)
    caption(ax, "cut through the middle")


def clamp_face(ax):
    setup(ax, (-78, 62), (-66, 58))
    ax.add_patch(Circle((0, 0), R_FL, fc="none", ec=GRAY, lw=1.0, ls="--", zorder=2))
    ax.text(0, 0, "a 75 mm\nKF-50 rim\nfits inside", ha="center", va="center", fontsize=9, color=GRAY)
    # two hinged halves: the hinge at the top, the bolt and wing nut at the bottom
    for a0, a1 in ((97, 263), (-83, 83)):
        ax.add_patch(Wedge((0, 0), R_CLAMP, a0, a1, width=R_CLAMP - R_FL - 2.0, fc=STEEL, ec="k", lw=0.9,
                           zorder=3))
    ax.add_patch(Rectangle((-7, R_CLAMP - 4), 14, 10, fc=STEEL_DK, ec="k", lw=0.8, zorder=4))
    ax.add_patch(Circle((0, R_CLAMP + 1), 2.2, fc="k", zorder=5))
    ax.text(0, R_CLAMP + 8, "hinge", ha="center", va="bottom", fontsize=9.5, color="#444")
    ax.add_patch(Rectangle((-8, -R_CLAMP - 5), 5, 10, fc=STEEL_DK, ec="k", lw=0.8, zorder=4))
    ax.add_patch(Rectangle((3, -R_CLAMP - 5), 5, 10, fc=STEEL_DK, ec="k", lw=0.8, zorder=4))
    ax.add_patch(Rectangle((-1.5, -R_CLAMP - 13), 3, 16, fc="0.35", ec="k", lw=0.6, zorder=5))
    ax.add_patch(Polygon([(-11, -R_CLAMP - 13), (11, -R_CLAMP - 13), (5, -R_CLAMP - 8), (-5, -R_CLAMP - 8)],
                         closed=True, fc="0.45", ec="k", lw=0.6, zorder=6))
    ax.text(14, -R_CLAMP - 10, "wing nut", ha="left", va="center", fontsize=9.5, color="#444")
    ax.annotate("stamp:\non the\nband", (-42.5, -12.0), (-77, -40), fontsize=10, color=RED, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", lw=1.0, color=RED), ha="left", va="center")
    caption(ax, "what it looks like (face)")


def clamp_measure(ax):
    """Seen from the side: the band's width at the hinge (optional)."""
    setup(ax, (-58, 58), (-66, 76))
    ax.add_patch(Rectangle((-W_CLAMP / 2, -R_CLAMP), W_CLAMP, 2 * R_CLAMP, fc=STEEL, ec="k", lw=0.9, zorder=3))
    ax.add_patch(Rectangle((-W_CLAMP / 2 - 1, R_CLAMP - 4), W_CLAMP + 2, 10, fc=STEEL_DK, ec="k", lw=0.8, zorder=4))
    ax.add_patch(Rectangle((-W_CLAMP / 2 - 1, -R_CLAMP - 5), W_CLAMP + 2, 10, fc=STEEL_DK, ec="k", lw=0.8,
                           zorder=4))
    ax.add_patch(Polygon([(-11, -R_CLAMP - 13), (11, -R_CLAMP - 13), (5, -R_CLAMP - 8), (-5, -R_CLAMP - 8)],
                         closed=True, fc="0.45", ec="k", lw=0.6, zorder=6))
    for s in (-1, 1):
        blade(ax, s * (W_CLAMP / 2 + 1), R_CLAMP - 8, R_CLAMP + 24, s)
    ax.add_patch(Rectangle((-W_CLAMP / 2 - 6, R_CLAMP + 24), W_CLAMP + 40, 5, fc=JAW, ec="k", lw=0.6, zorder=7))
    arrow(ax, (-W_CLAMP / 2 - 1, R_CLAMP + 14), (W_CLAMP / 2 + 1, R_CLAMP + 14), color=BLUE)
    ax.text(W_CLAMP / 2 + 9, R_CLAMP + 12, "width at\nthe hinge", ha="left", va="center", fontsize=11,
            color=BLUE, fontweight="bold")
    caption(ax, "seen from the side (optional)")


# ----------------------------------------------------------------------------------------- the calipers
def calipers(ax):
    """Which jaws are which, on a plain dial or digital caliper (closed, the jaws' faces meet at x = 9)."""
    setup(ax, (-6, 182), (-46, 36))
    ax.add_patch(Rectangle((0, 0), 170, 9, fc="#e9ecef", ec="k", lw=0.8, zorder=2))
    for x in range(14, 168, 5):
        ax.plot([x, x], [9, 9 - (3 if x % 10 else 5)], color="k", lw=0.5, zorder=3)
    ax.add_patch(Rectangle((44, -6), 40, 21, fc=JAW, ec="k", lw=0.8, zorder=4))
    ax.add_patch(Rectangle((50, -1), 28, 11, fc="#b8c6a8", ec="k", lw=0.5, zorder=5))
    # outside jaws, below: faces at x = 9 (fixed) and 44 (sliding)
    ax.add_patch(Polygon([(0, 0), (9, 0), (9, -38), (4, -33), (0, -24)], closed=True, fc=JAW, ec="k", lw=0.6))
    ax.add_patch(Polygon([(44, -6), (44, -38), (51, -30), (51, -6)], closed=True, fc=JAW, ec="k", lw=0.6))
    # inside jaws, on top: their outer edges measure, in line with the outside jaws' faces
    ax.add_patch(Polygon([(9, 9), (9, 28), (11, 28), (14, 9)], closed=True, fc=JAW, ec="k", lw=0.6))
    ax.add_patch(Polygon([(44, 15), (44, 28), (42, 28), (39, 15)], closed=True, fc=JAW, ec="k", lw=0.6))
    arrow(ax, (9, 31), (44, 31), lw=1.2)
    arrow(ax, (9, -41), (44, -41), lw=1.2)
    ax.text(96, 26, "inside jaws (small, on top):\nthe ring's bore", ha="left", va="center", fontsize=10.5,
            color=INK)
    ax.plot([46, 94], [31, 27], color=INK, lw=0.6)
    ax.text(96, -28, "outside jaws (big, below):\nflange OD, across the O-ring", ha="left", va="center",
            fontsize=10.5, color=INK)
    ax.plot([53, 94], [-30, -29], color=INK, lw=0.6)


# ------------------------------------------------------------------------------------------------ text
TEXT = {
    "blank": [
        ("1. Blank (blank-off, end plate)", dict(fontsize=13.5, fontweight="bold")),
        ("A solid disc with a KF rim. Calipers' outside jaws across the rim: the flange OD.", {}),
        ("", {}),
        ("75 (74.9 to 75.9): KF-50, the one we need", dict(color=RED, fontweight="bold")),
        ("55, 40 or 30: a smaller size (KF-40, KF-25, KF-16)", dict(color="#444")),
        ("", {}),
        ("Stamp, on the rim or the back: KF50, NW50, QF50 and DN50 are all the same size.", dict(color="#444")),
        ("The level check on the cone's face needs one, clamped on.", dict(color="#444")),
    ],
    "ring": [
        ("2. Centering ring (seal ring)", dict(fontsize=13.5, fontweight="bold")),
        ("A metal ring inside an O-ring. Two readings:", {}),
        ("", {}),
        (f"Across the O-ring (outside jaws): about {ORING_OD:.0f} is KF-50. Under 55 is a smaller size.",
         dict(color=BLUE, fontweight="bold")),
        ("Bore (inside jaws): 49.4 to 50.0 is the standard bore, and it replaces the cup's BOM line K8.",
         dict(color=RED, fontweight="bold")),
        (f"Under {CONE_BORE:.1f}: a reduced bore. Keep it, but not for the cup: it leaves a ledge under the "
         f"cone's {CONE_BORE:.2f} bore.", dict(color="#444")),
        ("A second metal ring round the O-ring is an over-pressure ring (BOM line K7): note it too.",
         dict(color="#444")),
    ],
    "clamp": [
        ("3. Clamp", dict(fontsize=13.5, fontweight="bold")),
        ("A hinged ring with a wing nut.", {}),
        ("", {}),
        ("Read the stamp: 50 is KF-50. 40, 25 or 16 (or a pair like 32/40) is smaller.",
         dict(color=RED, fontweight="bold")),
        ("No stamp? Close it round a KF-50 blank's rim. A KF-50 clamp closes round it; a smaller one can't.",
         dict(color="#444")),
        ("If you can, its width at the hinge. A spare for the machine should be no wider than the clamp on the "
         "cone (kf_clamp_guide.png), so it fits under the side port.", dict(color=BLUE)),
    ],
}


def main():
    fig = plt.figure(figsize=(12.5, 13.6), dpi=120)
    gs = fig.add_gridspec(6, 3, height_ratios=[0.13, 0.5, 1, 1, 1, 0.12], width_ratios=[0.95, 1.12, 1.55],
                          hspace=0.16, wspace=0.04, left=0.02, right=0.99, top=0.99, bottom=0.01)
    title = fig.add_subplot(gs[0, :])
    title.axis("off")
    title.text(0.0, 0.5, "Spare KF parts: item 5 on the current sheet, item 18 on the Dec 24 one", fontsize=20,
               fontweight="bold", va="center")
    head = fig.add_subplot(gs[1, :2])
    head.axis("off")
    head.text(0.0, 0.92, "Are the spare blanks, centering rings and clamps in the cabinet KF-50? For each\n"
                         "part, write what it is, how many, the stamp, and the reading below, for example\n"
                         "\u201cring \u00d72, no stamp: O-ring 64, bore 49.6\u201d. Photograph each reading "
                         "with the calipers\nin the picture. Sizes in mm; KF-50 parts drawn to scale.",
              fontsize=11.5, va="top", linespacing=1.4)
    head.text(0.0, 0.04, "red: what the sheet asks for.    blue: a cross-check, if you can.", fontsize=11.5,
              va="bottom", color="#444")
    calipers(fig.add_subplot(gs[1, 2]))
    rows = (("blank", blank_face, blank_measure), ("ring", ring_face, ring_measure),
            ("clamp", clamp_face, clamp_measure))
    for i, (key, face, meas) in enumerate(rows, start=2):
        face(fig.add_subplot(gs[i, 0]))
        meas(fig.add_subplot(gs[i, 1]))
        tx = fig.add_subplot(gs[i, 2])
        tx.axis("off")
        lines(tx, TEXT[key])
        y = tx.get_position().y1 + 0.006
        fig.add_artist(plt.Line2D([0.02, 0.99], [y, y], color="#bbbbbb", lw=0.8))
    foot = fig.add_subplot(gs[5, :])
    foot.axis("off")
    foot.text(0.0, 0.5, "Drawn by atomizer-collection-cup/robot/kf_spares_guide.py from params.py's KF50 (Lesker, "
                        "McMaster and A&N drawings); other sizes' flange ODs per ISO 2861.\nWhy it matters: "
                        "robot/catalog/BOM.md, \u201cWhat the lab may already have\u201d. The clamp on the cone: "
                        "robot/out/img/kf_clamp_guide.png.", fontsize=9.5,
              color=GRAY, va="center")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=120, facecolor="white")
    print(OUT.relative_to(HERE.parent.parent))


if __name__ == "__main__":
    main()
