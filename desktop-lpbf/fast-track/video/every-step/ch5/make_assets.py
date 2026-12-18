"""Chapter 5's own stills (1300 x 880 px, dark theme), drawn from the repo's numbers.

    /tmp/venv/bin/python make_assets.py

Plans and sections of the bench come from cad/vendor/enclosure-frame/ef_fixture.py (the bench, the B7 clips, the wall
position), analysis/out/fea/stability.json (each item's center of mass and mass, the B9 plates and bolts),
cad/ft_model.py (where the laser stands), cad/vendor/laser-optics/lo_parts.py (the laser's chassis) and
cad/ft_cooling.py (the skid's tray). The loop schematics follow cooling/README.md section 2 and cooling/parts-loop.csv;
the trip string follows cooling/README.md section 2.5. Writes assets/*.png.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Polygon, Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
FT = HERE.parents[2]
OUT = HERE / "assets"
sys.path.insert(0, str(FT / "cad" / "vendor" / "enclosure-frame"))
sys.path.insert(0, str(HERE.parent))

import ef_fixture as EF  # noqa: E402

BG, PANEL, FG, DIM, ACC = "#0d1117", "#161b22", "#e6edf3", "#8b949e", "#338ced"
EST, GAP, SRC = "#d29922", "#f85149", "#3fb950"
WOOD, WOOD_E, STEEL, ALU = "#3a2c1c", "#b08a57", "#6e7781", "#9fb3c8"
BLD, LOOP = "#79c0ff", "#d2a8ff"
FS = 20                       # 20 pt at 100 dpi is 28 px: the smallest label
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": FS, "text.color": FG})

IN = 25.4
STAB = json.loads((FT / "analysis/out/fea/stability.json").read_text())["extra"]
LEGS = EF.bench_legs_xy()
B = EF.BENCH
X0, Y0 = B["x0"], B["y0"]
X1, Y1 = X0 + B["L"], Y0 + B["D"]
WALL = EF.WALL_Y
_m = re.search(r"laser_at=\(([-\d.]+), ([-\d.]+)\)", (FT / "cad/ft_model.py").read_text())
LX, LY = float(_m.group(1)), float(_m.group(2))
_y = (FT / "cad/vendor/laser-optics/lo_parts.py").read_text()
YLR = {k: float(re.search(rf"\b{k}=([\d.]+)", _y).group(1)) for k in ("body_w", "depth", "block_d", "block_w",
                                                                      "panel_w", "panel_t")}
_c = (FT / "cad/ft_cooling.py").read_text()
SKID = tuple(float(v) for v in re.search(r"skid=\(([-\d.]+), ([-\d.]+)\)", _c).groups())
TRAY = tuple(float(v) for v in re.search(r"TRAY = \(([\d.]+), ([\d.]+), ([\d.]+), ([\d.]+)\)", _c).groups())
ITEMS = {k.split(" (")[0].split(":")[0]: v for k, v in STAB["items"].items()}


def canvas():
    fig = plt.figure(figsize=(13.0, 8.8), dpi=100, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(BG)
    ax.axis("off")
    return fig, ax


def save(fig, name):
    p = OUT / name
    fig.savefig(p, dpi=100, facecolor=BG)
    plt.close(fig)
    print(p.relative_to(HERE))


def rect(ax, x0, x1, y0, y1, fc, ec, lw=2.0, ls="-", z=2, alpha=1.0):
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor=fc, edgecolor=ec, lw=lw, ls=ls, zorder=z,
                           alpha=alpha))


def note(ax, xy, txt, at, color=FG, size=FS, ha="left", va="center", lw=1.5):
    """A label at `at` with a leader to `xy` (data coordinates)."""
    ax.annotate(txt, xy=xy, xytext=at, color=color, fontsize=size, ha=ha, va=va, zorder=10,
                arrowprops=dict(arrowstyle="-", color=color, lw=lw, shrinkA=4, shrinkB=2))


# ============================================================================================ plans of the bench
def laser_outline(ax, fc="#1d3b5c", ec=ACC, lw=2.5):
    bw, dp, bd, bk = YLR["body_w"], YLR["depth"], YLR["block_d"], YLR["block_w"]
    xl = LX - bw / 2
    rect(ax, LX - YLR["panel_w"] / 2, LX + YLR["panel_w"] / 2, LY, LY + YLR["panel_t"], fc, ec, lw)
    rect(ax, xl, xl + bw, LY + YLR["panel_t"], LY + dp, fc, ec, lw)
    rect(ax, xl, xl + bk, LY + dp, LY + dp + bd, fc, ec, lw)


def chocks():
    """The six B4 chocks in plan, as ef_fixture.laser_chocks places them: (x0, x1, y0, y1, small)."""
    c = EF.CHOCK
    bw, dp, bd = YLR["body_w"], YLR["depth"], YLR["block_d"]
    xl, xr = LX - bw / 2, LX + bw / 2
    yb, yr = LY + YLR["panel_t"], LY + dp
    out = []
    for face, sg, cc, axis, sm in ((xl, -1, yb + 90.0, "x", True), (xr, 1, yb + 90.0, "x", False),
                                   (xl, -1, yr + bd - 60.0, "x", True), (xr, 1, yr - 70.0, "x", False),
                                   (LY, -1, LX - 60.0, "y", False), (yr + bd, 1, xl + 45.0, "y", False)):
        a = c["small"][0] if sm else c["a"]
        n = sorted((face + sg * c["gap"], face + sg * (c["gap"] + a)))
        if axis == "x":
            out.append((n[0], n[1], cc - c["L"] / 2, cc + c["L"] / 2, sm))
        else:
            out.append((cc - c["L"] / 2, cc + c["L"] / 2, n[0], n[1], sm))
    return out


def bench_plan(ax, legs=True):
    rect(ax, X0, X1, Y0, Y1, WOOD, WOOD_E, 2.5, z=1)
    if legs:
        s = B["leg"][0]
        for (x, y) in LEGS:
            rect(ax, x - s / 2, x + s / 2, y - s / 2, y + s / 2, STEEL, FG, 1.5, z=3)


def wall(ax, x0, x1):
    ax.plot([x0, x1], [WALL, WALL], color=EST, lw=5, zorder=4)
    ax.fill_between([x0, x1], WALL, WALL + 40, color=EST, alpha=0.18, lw=0, zorder=1)


def plan_overview():
    fig, ax = canvas()
    ax.set_xlim(-1060, 1140)
    ax.set_ylim(-640, 850)
    ax.set_aspect("equal")
    wall(ax, -1000, 1100)
    ax.text(1090, WALL + 70, "wall (assumed)", color=EST, ha="right", va="bottom")
    bench_plan(ax)
    tx, ty = SKID
    rect(ax, tx, tx + TRAY[0], ty, ty + TRAY[1], "none", SRC, 2.5, ls="--", z=5)
    laser_outline(ax)
    for (x0, x1, y0, y1) in STAB["stand"]["plates"]:
        rect(ax, x0, x1, y0, y1, "#30363d", ALU, 2.0, z=4)
    marks = [("machine", (-28.0, 45.0)), ("control cabinet", (514.8, 105.5)), ("gas panel", (-570.0, -272.0)),
             ("O2 analyzer", (-60.0, 311.0)), ("fiber mast", (-342.9, 394.2))]
    for k, (x, y) in marks:
        ax.plot(x, y, "o", ms=13, color=FG, mec=BG, mew=2, zorder=8)
    kg = {k: v["kg"] for k, v in ITEMS.items()}
    ax.text(LX, LY + YLR["depth"] / 2, f"laser\n{kg['IPG laser, 6U chassis']:.0f} kg", ha="center", va="center",
            zorder=9)
    note(ax, (-342.9, 394.2), "fiber mast", (-300, 627))
    note(ax, (-28.0, 45.0), f"machine, {kg['machine']:.0f} kg", (70, 45))
    note(ax, (-60.0, 311.0), "O₂ analyzer", (60, 627))
    note(ax, (514.8, 105.5), f"cabinet on B9 plates, {kg['control cabinet on its stand and table']:.0f} kg",
         (380, -470))
    note(ax, (-570.0, -272.0), "gas panel", (-1040, -440))
    note(ax, (-300.0, ty), "cooling skid's tray, on the floor", (-1040, -580), color=SRC)
    ax.annotate("", xy=(780, WALL), xytext=(780, Y1), arrowprops=dict(arrowstyle="<->", color=EST, lw=2.5))
    ax.text(810, (WALL + Y1) / 2, f"{WALL - Y1:.0f} mm", color=EST, va="center")
    ax.text(-1040, 820, "Plan from above. Dots: centers of mass", color=DIM, va="top")
    save(fig, "plan-overview.png")


def plan_b9():
    fig, ax = canvas()
    ax.set_xlim(-100, 1380)
    ax.set_ylim(-480, 525)
    ax.set_aspect("equal")
    bench_plan(ax)
    st = STAB["stand"]
    hull = st["hull"]
    ax.add_patch(Polygon(hull, closed=True, fill=False, ec=SRC, lw=2.5, ls="--", zorder=5))
    for (x0, x1, y0, y1) in st["plates"]:
        rect(ax, x0, x1, y0, y1, "#30363d", ALU, 2.5, z=6)
    for (x, y) in st["bolts"]:
        ax.plot(x, y, "o", ms=9, color=FG, mec=BG, mew=1.5, zorder=7)
    ax.plot(514.8, 105.5, "o", ms=16, color=ACC, mec=FG, mew=2, zorder=8)
    note(ax, (514.8, 105.5), "cabinet's center\nof mass", (-80, 150))
    note(ax, (721.5, 415.0), "B9: 1/2 in.\nplate (4)", (1000, 380))
    note(ax, (659.5, -243.0), "M8 × 80 through the top (12)", (-80, -430))
    note(ax, (721.5, 150.0), "support\noutline", (1000, 120), color=SRC)
    note(ax, (LEGS[1][0] + 25, LEGS[1][1]), "bench leg", (1000, -250))
    ax.text(-80, 505, "Plan of the bench's right end, from above", color=DIM, va="top")
    save(fig, "plan-b9.png")


def plan_laser():
    fig, ax = canvas()
    ax.set_xlim(-1250, 50)
    ax.set_ylim(-410, 800)
    ax.set_aspect("equal")
    wall(ax, -1250, 50)
    bench_plan(ax, legs=False)
    laser_outline(ax)
    for (x0, x1, y0, y1, sm) in chocks():
        rect(ax, x0, x1, y0, y1, ALU, FG, 1.5, z=7)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        for d in (-20.0, 20.0):                       # two screws a chock, L/4 off its middle, into B8's inserts
            px, py = (cx, cy + d) if (x1 - x0) < (y1 - y0) else (cx + d, cy)
            ax.plot(px, py, "o", ms=5, color=BG, zorder=8)
    bw, dp, bd = YLR["body_w"], YLR["depth"], YLR["block_d"]
    ax.text(LX, LY + dp / 2, "laser\n6U chassis\n50 kg", ha="center", va="center", color=FG, zorder=9)
    note(ax, (LX + bw / 2 + 30, LY + 60), "B4: 2 × 2 in. chock (4)", (-300, 60))
    note(ax, (LX - bw / 2 - 15, LY + 40), "1 × 1 in. (2)", (-1235, -260))
    note(ax, (LX - 60, LY - 25), "2 mm off the chassis", (-560, -340))
    note(ax, (LX - bw / 2 + YLR["block_w"] / 2, LY + dp + bd), "water, fiber, power\nand signals leave the back",
         (-300, 600))
    ax.text(-1235, 780, "Plan of the bench's left end, from above", color=DIM, va="top")
    ax.text(40, WALL + 50, "wall (assumed)", color=EST, ha="right", va="bottom")
    save(fig, "plan-laser.png")


# ============================================================================================ elevations
def bench_b1():
    fig, ax = canvas()
    ax.set_xlim(-1100, 1420)
    ax.set_ylim(-200, 1430)
    ax.set_aspect("equal")
    H, tt = B["height"], B["top_t"]
    s = B["leg"][0]
    th, pad, lev = B["leveler"]
    fs_, ft_ = B["foot"]
    rh = B["rail"][0]
    lh = B["low"][0]
    ax.plot([-1100, 1420], [0, 0], color=DIM, lw=3)
    xs = sorted({round(p[0], 1) for p in LEGS})
    for x in xs:
        rect(ax, x - pad / 2, x + pad / 2, 0, 8, "#222", FG, 1.5)                    # the glide's pad
        rect(ax, x - th / 2, x + th / 2, 8, lev + 8, STEEL, FG, 1.0)                 # its stud
        rect(ax, x - fs_ / 2, x + fs_ / 2, lev, lev + ft_, STEEL, FG, 1.5)          # the foot plate
        rect(ax, x - s / 2, x + s / 2, lev + ft_, H - tt, STEEL, FG, 1.5)          # the leg
    rect(ax, xs[0] + s / 2, xs[1] - s / 2, H - tt - rh, H - tt, STEEL, FG, 1.5)     # the top rail
    zl = B["low_z"]
    rect(ax, xs[0] + s / 2, xs[1] - s / 2, zl - lh / 2, zl + lh / 2, STEEL, FG, 1.5)  # the lower rail
    rect(ax, X0, X1, H - tt, H, WOOD, WOOD_E, 2.5)
    ax.annotate("", xy=(X0, H + 120), xytext=(X1, H + 120), arrowprops=dict(arrowstyle="<->", color=FG, lw=2.5))
    ax.text(-300, H + 150, "72 in. (1829 mm)", ha="center", va="bottom")
    ax.annotate("", xy=(X1 + 110, 0), xytext=(X1 + 110, H), arrowprops=dict(arrowstyle="<->", color=FG, lw=2.5))
    ax.text(X1 + 140, H / 2, "36 in.\nto the top", va="center")
    note(ax, (700, H - tt / 2), "1-3/4 in. maple top", (560, 1250))
    note(ax, (300, H - tt - rh / 2), "top rail", (450, 700))
    note(ax, (300, zl), "lower rail, 6 in. up", (380, 360))
    note(ax, (xs[0], 4), "leveling glide, 1/2-13", (-700, -140))
    note(ax, (xs[0] + s / 2, 560), "2 in. square leg", (-650, 520))
    ax.text(-1090, 1420, "B1, from the front: Global Industrial 606987BL", color=DIM, va="top")
    save(fig, "bench-b1.png")


def clip_b7():
    fig, ax = canvas()
    ax.set_xlim(-210, 395)
    ax.set_ylim(-150, 260)
    ax.set_aspect("equal")
    c = EF.CLIP
    s, wt = B["leg"]
    th, pad, lev = B["leveler"]
    fs_, ft_ = B["foot"]
    a, t = c["a"], c["t"]
    ax.add_patch(Rectangle((-210, -150), 605, 150, facecolor="#2d333b", edgecolor="none", zorder=1))
    ax.add_patch(Rectangle((-210, -150), 605, 150, facecolor="none", edgecolor=DIM, hatch="//", lw=0, zorder=1))
    ax.plot([-210, 395], [0, 0], color=FG, lw=2.5, zorder=2)
    rect(ax, -pad / 2, pad / 2, 0, 8, "#222", FG, 1.5)
    rect(ax, -th / 2, th / 2, 8, lev + 8, STEEL, FG, 1.0)
    rect(ax, -fs_ / 2, fs_ / 2, lev, lev + ft_, STEEL, FG, 1.5)
    z0 = lev + ft_
    rect(ax, -s / 2, s / 2, z0, 260, "none", FG, 2.0)                       # the leg's walls, cut in section
    rect(ax, -s / 2, -s / 2 + wt, z0, 260, STEEL, FG, 1.0)
    rect(ax, s / 2 - wt, s / 2, z0, 260, STEEL, FG, 1.0)
    f = s / 2 + c["gap"]                                                     # the clip's face, toward the bench's middle
    ax.add_patch(Polygon([(f, 0), (f + a, 0), (f + a, t), (f + t, t), (f + t, a), (f, a)], closed=True,
                         facecolor=ACC, edgecolor=FG, lw=2, zorder=5))
    zb = c["bolt_z"]
    rect(ax, f - 1, f + t + 1, zb - 12.7, zb + 12.7, BG, FG, 1.0, z=6)    # the slot, 1 in. tall
    yi = -s / 2
    rect(ax, yi - 9.5, f + t + 6.0, zb - 4.76, zb + 4.76, "#c9d1d9", FG, 1.0, z=7)     # the bolt
    rect(ax, f + t, f + t + 6.0, zb - 9.5, zb + 9.5, "#c9d1d9", FG, 1.0, z=8)          # its head
    rect(ax, yi - 9.5, yi, zb - 8, zb + 8, "#c9d1d9", FG, 1.0, z=8)                    # the nut
    ay = f + c["anchor"]
    rect(ax, ay - 4.76, ay + 4.76, -2.5 * IN, t, "#c9d1d9", FG, 1.0, z=7)              # the anchor, 2-1/2 in. in
    rect(ax, ay - 9.5, ay + 9.5, t, t + 7.0, "#c9d1d9", FG, 1.0, z=8)
    note(ax, (0, 200), "leg, 2 in. square", (-200, 235))
    note(ax, (f + t / 2, a - 5), "B7 clip: 3 × 3 × 3/8 in.\nangle, 2-1/2 in. wide", (150, 205))
    note(ax, (f + t + 6, zb), "3/8-16 bolt through\nthe leg, in a slot", (150, 120))
    note(ax, (ay + 4.76, -40), "Titen HD 3/8 × 3 in.,\n2-1/2 in. into the slab", (150, -60))
    note(ax, (-pad / 2, 4), "leveling glide", (-200, 60))
    ax.text(-200, -140, "slab: thickness and strength not known", color=GAP, va="bottom")
    ax.text(-200, 255, "", color=DIM)
    save(fig, "clip-b7.png")


# ============================================================================================ the loop
# nodes: (x0, y0, x1, y1, label), px with y down
NODES = {
    "tie": (20, 40, 250, 130, "Tie-in tee\n(Facilities)"),
    "bv1": (330, 40, 480, 130, "Ball\nvalve"),
    "strn": (510, 40, 660, 130, "Strainer"),
    "sol": (690, 40, 840, 130, "Solenoid\n(NC)"),
    "glb": (870, 40, 1030, 130, "Globe\nvalve"),
    "cv": (1060, 40, 1280, 130, "Control\nvalve"),
    "hx": (1080, 200, 1280, 500, "Plate\nheat\nexchanger"),
    "rot": (860, 220, 1050, 310, "Rotameter"),
    "chk": (680, 220, 830, 310, "Check\nvalve"),
    "bv2": (510, 220, 660, 310, "Ball\nvalve"),
    "tank": (20, 380, 230, 520, "Tank\n+ level\nswitch"),
    "pump": (270, 390, 450, 510, "Pump\n+ motor"),
    "filt": (500, 390, 660, 510, "Filter\n5 µm"),
    "byp": (270, 570, 450, 670, "Bypass\n+ relief"),
    "sens": (1080, 570, 1280, 670, "Pt100 →\ncontroller"),
    "man": (860, 570, 1040, 670, "Manifold"),
    "lbr": (500, 730, 740, 860, "Laser\nflow switch\nrotameter"),
    "hbr": (770, 730, 1010, 860, "Head\nflow switch\nrotameter"),
    "dbr": (1040, 730, 1280, 860, "Beam dump\nneedle valve"),
}


def mid(n, side):
    x0, y0, x1, y1, _ = NODES[n]
    return {"l": (x0, (y0 + y1) / 2), "r": (x1, (y0 + y1) / 2), "t": ((x0 + x1) / 2, y0),
            "b": ((x0 + x1) / 2, y1)}[side]


def line(ax, pts, color, arrow=True, lw=4):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=color, lw=lw, solid_capstyle="round", zorder=1)
    if arrow:
        (xa, ya), (xb, yb) = pts[-2], pts[-1]
        ax.add_patch(FancyArrowPatch((xa, ya), (xb, yb), arrowstyle="-|>", mutation_scale=28, color=color, lw=0,
                                     zorder=2, shrinkA=0, shrinkB=0))


def loop(name, hi, caption=""):
    fig, ax = canvas()
    ax.set_xlim(0, 1300)
    ax.set_ylim(880, 0)
    every = hi == "all"
    # building water
    line(ax, [mid("tie", "r"), mid("bv1", "l")], BLD)
    for a_, b_ in (("bv1", "strn"), ("strn", "sol"), ("sol", "glb"), ("glb", "cv")):
        line(ax, [mid(a_, "r"), mid(b_, "l")], BLD)
    line(ax, [mid("cv", "b"), (1170, 200)], BLD)
    line(ax, [(1080, 265), mid("rot", "r")], BLD)
    for a_, b_ in (("rot", "chk"), ("chk", "bv2")):
        line(ax, [mid(a_, "l"), mid(b_, "r")], BLD)
    line(ax, [mid("bv2", "l"), (135, 265), mid("tie", "b")], BLD)
    ax.text(290, 30, "≈ 9 m", color=BLD, ha="center", va="bottom", fontsize=FS)
    ax.text(290, 280, "≈ 9 m", color=BLD, ha="center", va="top", fontsize=FS)
    # the loop
    line(ax, [mid("tank", "r"), mid("pump", "l")], LOOP)
    line(ax, [mid("pump", "r"), mid("filt", "l")], LOOP)
    line(ax, [mid("filt", "r"), (1080, 450)], LOOP)
    line(ax, [mid("pump", "b"), mid("byp", "t")], LOOP)
    line(ax, [mid("byp", "l"), (170, 620), (170, 520)], LOOP)
    line(ax, [mid("hx", "b"), mid("sens", "t")], LOOP)
    line(ax, [mid("sens", "l"), mid("man", "r")], LOOP)
    line(ax, [mid("man", "b"), (950, 700)], LOOP, arrow=False)
    line(ax, [(620, 700), (1160, 700)], LOOP, arrow=False)
    for n in ("lbr", "hbr", "dbr"):
        x = (NODES[n][0] + NODES[n][2]) / 2
        line(ax, [(x, 700), (x, 730)], LOOP)
        line(ax, [(x, 860), (x, 872)], LOOP, arrow=False)
    line(ax, [(1160, 872), (70, 872), (70, 520)], LOOP)
    ax.plot([1080, 1280], [350, 350], color=DIM, lw=1.5, ls="--", zorder=3)
    for n, (x0, y0, x1, y1, lab) in NODES.items():
        on = every or n in hi
        fc = "#1f3a5f" if on and not every else PANEL
        ec = ACC if on and not every else (FG if on else "#30363d")
        tc = FG if on else "#6e7681"
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor=fc, edgecolor=ec, lw=3 if on else 1.5,
                               zorder=4))
        ax.text((x0 + x1) / 2, (y0 + y1) / 2, lab, ha="center", va="center", color=tc, fontsize=FS, zorder=5,
                linespacing=1.15)
    ax.text(300, 560, "", color=DIM)
    lx = 270
    ax.plot([lx, lx + 40], [705, 705], color=BLD, lw=4)
    ax.text(lx + 50, 705, "building water", color=BLD, va="center", fontsize=FS)
    ax.plot([lx, lx + 40], [760, 760], color=LOOP, lw=4)
    ax.text(lx + 50, 760, "loop", color=LOOP, va="center", fontsize=FS)
    if caption:
        ax.text(20, 330, caption, color=FG, va="top", fontsize=FS)
    save(fig, name)


def trip():
    fig, ax = canvas()
    ax.set_xlim(0, 1300)
    ax.set_ylim(880, 0)
    y = 150
    ax.plot([40, 40], [80, 260], color=FG, lw=4)
    ax.text(40, 70, "24 V", ha="center", va="bottom")
    contacts = ["Flow\nlaser", "Flow\nhead", "Tank\nlevel", "Low\n20.5 °C", "High\n25.5 °C", "Leak\nprobe"]
    xs = [130 + i * 165 for i in range(len(contacts))]
    ax.plot([40, 1150], [y, y], color=FG, lw=3, zorder=1)
    for x, lab in zip(xs, contacts):
        ax.add_patch(Rectangle((x - 2, y - 32), 64, 64, facecolor=BG, edgecolor="none", zorder=2))
        ax.plot([x, x], [y - 32, y + 32], color=ACC, lw=5, zorder=3)
        ax.plot([x + 60, x + 60], [y - 32, y + 32], color=ACC, lw=5, zorder=3)
        ax.text(x + 30, y + 50, lab, ha="center", va="top", color=FG, linespacing=1.15)
    ax.add_patch(plt.Circle((1150, y), 46, facecolor=PANEL, edgecolor=ACC, lw=4, zorder=4))
    ax.text(1150, y, "K5", ha="center", va="center", fontweight="bold", zorder=5)
    ax.plot([1196, 1260], [y, y], color=FG, lw=3)
    ax.plot([1260, 1260], [80, 260], color=FG, lw=4)
    ax.text(1260, 70, "0 V", ha="center", va="bottom")
    ax.text(40, 300, "All six closed holds K5. Any one opening drops it.", color=DIM, va="top")
    rows = [("K5's two NO contacts", "the G9SE's two channels", "both laser loops open"),
            ("K5's NC contact", "the Pi's WATER_OK input", "COOLING_FAULT in ftctl"),
            ("Leak probe's 2nd contact", "building solenoid + pump", "both drop: no water lost")]
    for i, r in enumerate(rows):
        yy = 420 + i * 150
        xb = [30, 460, 890]
        for j, (x0, txt) in enumerate(zip(xb, r)):
            ax.add_patch(Rectangle((x0, yy - 50), 380, 100, facecolor="#1f3a5f" if j == 0 else PANEL,
                                   edgecolor=ACC if j == 0 else "#30363d", lw=3 if j == 0 else 1.5, zorder=3))
            ax.text(x0 + 190, yy, txt, ha="center", va="center", fontsize=FS - 1 if len(txt) > 24 else FS,
                    zorder=4)
            if j < 2:
                ax.add_patch(FancyArrowPatch((x0 + 380, yy), (xb[j + 1], yy), arrowstyle="-|>", mutation_scale=26,
                                             color=FG, lw=2.5, zorder=2))
    save(fig, "loop-trip.png")


# ================================================================================================ v2 (2026-12-18)
# v2's charts and drawings. Every number is read from its file: the base's (FT/...) or an open PR's at the head pinned
# in es.OPEN_PRS (es.pr_file). The figures copied from open PRs (PR 562's CAD stills, PR 500's one-line) are copied
# into assets/ by copies().
import csv  # noqa: E402

import numpy as np  # noqa: E402

import es  # noqa: E402

B562 = "desktop-lpbf/fast-track/build-modules/"
I500 = "desktop-lpbf/fast-track/install/"


def prf(pr, rel):
    return es.pr_file(pr, rel)


def rx(text, pat, grp=1):
    m = re.search(pat, text, re.S)
    assert m, f"not found: {pat}"
    return m.group(grp)


def num(text, pat, grp=1):
    return float(rx(text, pat, grp).replace(",", ""))


FIT = json.loads(prf(562, B562 + "cad/out/fit.json").read_text())
MOD = json.loads(prf(562, B562 + "out/modules.json").read_text())
R562 = prf(562, B562 + "README.md").read_text()
CHJ = json.loads(prf(500, I500 + "out/chiller.json").read_text())
PJ = json.loads(prf(500, I500 + "out/power.json").read_text())
LIFT = prf(500, I500 + "laser-lift.md").read_text()
BASM = prf(500, I500 + "bench-assembly.md").read_text()
MAST5 = json.loads(prf(500, "desktop-lpbf/fast-track/analysis/out/fea/struct-mast.json").read_text())
PB5 = {r["circuit"].split(":")[0]: r for r in csv.DictReader(open(prf(500, "desktop-lpbf/fast-track/control/power-budget.csv")))
       if r["circuit"].endswith("TOTAL")}
SIZE = json.loads((FT / "cooling/out/sizing.json").read_text())
COOL = (FT / "cooling/README.md").read_text()
AUD = {r["id"]: r for r in csv.DictReader(open(prf(561, "desktop-lpbf/fast-track/assumptions-audit/assumptions.csv")))}
GAS506 = prf(506, "desktop-lpbf/fast-track/wiring/GAS.md").read_text()
GRID = "#30363d"
C4 = [GAP, EST, ACC, SRC]


def cfig(title, sub=""):
    fig = plt.figure(figsize=(13.0, 8.8), dpi=100, facecolor=BG)
    fig.text(0.015, 0.975, title, color=FG, fontsize=26, fontweight="bold", va="top")
    if sub:
        fig.text(0.015, 0.918, sub, color=DIM, fontsize=FS, va="top")
    return fig


def cax(fig, r=(0.1, 0.13, 0.85, 0.7)):
    ax = fig.add_axes(r)
    ax.set_facecolor(BG)
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    for s_ in ("left", "bottom"):
        ax.spines[s_].set_color(DIM)
    ax.tick_params(colors=FG, labelsize=FS)
    ax.grid(color=GRID, lw=1)
    ax.set_axisbelow(True)
    return ax


def foot(fig, text, color=DIM, y=0.015):
    fig.text(0.015, y, text, color=color, fontsize=FS, va="bottom")


# ---------------------------------------------------------------------------------------------- the room and bench
def plan_v2():
    """The v1 plan, as the design now has it: the drive's opening under the bed (PR 562's CAD, about the well's axis,
    which is the model's origin), the chiller on the floor in place of the loop's skid, its place not set."""
    fig, ax = canvas()
    ax.set_xlim(-1060, 1140)
    ax.set_ylim(-640, 850)
    ax.set_aspect("equal")
    wall(ax, -1000, 1100)
    ax.text(1090, WALL + 70, "wall (assumed)", color=EST, ha="right", va="bottom")
    bench_plan(ax)
    laser_outline(ax)
    for (x0, x1, y0, y1) in STAB["stand"]["plates"]:
        rect(ax, x0, x1, y0, y1, "#30363d", ALU, 2.0, z=4)
    (ox0, ox1), (oy0, oy1) = FIT["bench"]["fitted_opening"]["x"], FIT["bench"]["fitted_opening"]["y"]
    rect(ax, ox0, ox1, oy0, oy1, BG, GAP, 3.0, z=6)
    w_, d_ = FIT["bench"]["fitted_opening"]["size_mm"]
    note(ax, (ox1, oy0), f"the drive's opening, {w_:.0f} × {d_:.0f} mm", (-260, -575), color=GAP)
    marks = [("machine", (-28.0, 45.0)), ("control cabinet", (514.8, 105.5)), ("gas panel", (-570.0, -272.0)),
             ("O2 analyzer", (-60.0, 311.0)), ("fiber mast", (-342.9, 394.2))]
    for k, (x, y) in marks:
        ax.plot(x, y, "o", ms=13, color=FG, mec=BG, mew=2, zorder=8)
    kg = {k: v["kg"] for k, v in ITEMS.items()}
    ax.text(LX, LY + YLR["depth"] / 2, f"laser\n{kg['IPG laser, 6U chassis']:.0f} kg", ha="center", va="center",
            zorder=9)
    note(ax, (-342.9, 394.2), "fiber mast", (-300, 627))
    note(ax, (-28.0, 45.0), f"machine, {kg['machine']:.0f} kg", (70, 120))
    note(ax, (-60.0, 311.0), "O₂ analyzer", (60, 627))
    note(ax, (514.8, 105.5), f"cabinet on B9 plates, {kg['control cabinet on its stand and table']:.0f} kg",
         (380, -470))
    note(ax, (-570.0, -272.0), "gas panel", (-1040, -440))
    rect(ax, -1040, -760, -640, -480, "none", ACC, 2.5, ls="--", z=5)
    ax.text(-900, -560, "chiller,\nfloor", color=ACC, ha="center", va="center", fontsize=FS)
    ax.text(-740, -600, "its place: not set", color=GAP, va="center")
    ax.annotate("", xy=(780, WALL), xytext=(780, Y1), arrowprops=dict(arrowstyle="<->", color=EST, lw=2.5))
    ax.text(810, (WALL + Y1) / 2, f"{WALL - Y1:.0f} mm", color=EST, va="center")
    ax.text(-1040, 820, "Plan from above. Dots: centers of mass", color=DIM, va="top")
    save(fig, "plan-v2.png")


def floor_chart():
    rows = MOD["bench"]
    fig = cfig("The floor sets what the frame needs",
               "Spot motion (3σ) against the floor's vibration at the mode · PR 562, modules.py (model)")
    ax = cax(fig, (0.1, 0.13, 0.56, 0.72))
    v = np.linspace(0, 200, 60)
    for r, c in zip(rows, C4):
        ax.plot(v, r["floor_band_3sigma_um"] * v / 100.0, color=c, lw=3.5)
        ax.plot(r["floor_max_um_s"], 8, "o", color=c, ms=14, zorder=5)
    lim = rx(R562, r"In the plane:\*\* 10 % of the 80-110 µm spot, ([\d-]+) µm")
    ax.axhline(8, color=FG, ls="--", lw=2)
    ax.text(3, 8.4, f"8 µm: 10 % of the spot ({lim} µm)", color=FG, fontsize=FS)
    vca = num(R562, r"VC-A, for optical benches and microscopes, is (\d+) µm/s")
    ax.axvline(vca, color=DIM, lw=2, ls=":")
    ax.text(vca + 3, 27, "VC-A\n(optics)", color=DIM, fontsize=FS)
    ax.set_xlim(0, 200)
    ax.set_ylim(0, 30)
    ax.set_xlabel("floor, 1/3-octave rms velocity at the mode (µm/s)", fontsize=FS)
    ax.set_ylabel("head-to-bed motion, 3σ (µm)", fontsize=FS)
    y = 0.80
    fig.text(0.69, y + 0.04, "first mode: floor up to", color=FG, fontsize=FS)
    for r, c in zip(rows, C4):
        y -= 0.085
        fig.text(0.69, y, f"{r['f_n']:g} Hz: {r['floor_max_um_s']} µm/s", color=c, fontsize=FS)
    drawn = num(R562, r"on the anchored bench, ([\d.]+) Hz")
    fig.text(0.69, y - 0.12, f"the drawn frame on\nthe bench: {drawn:g} Hz", color=DIM, fontsize=FS)
    save(fig, "floor.png")


def frame_modes():
    tab = R562.split("| frame | on a rigid base | on the anchored bench |", 1)[1].split("\n\n", 1)[0]
    rows = []
    for ln in tab.strip().splitlines()[1:]:
        c = [x.strip() for x in ln.strip("|").split("|")]
        g = [float(m.group(1)) if (m := re.search(r"([\d.]+) Hz", x)) else None for x in c[1:3]]
        rows.append((c[0], g[0], g[1]))
    fig = cfig("The frame and the bench matter about equally",
               "First head-to-bed mode: issue 409's FE, as PR 562 §D reads it (model)")
    ax = cax(fig, (0.08, 0.14, 0.6, 0.66))
    names = ["T-slot as drawn", "joints doubled", "+ one plate in the top", "welded steel"]
    x = np.arange(len(rows))
    for i, (nm, rig, ben) in enumerate(rows):
        if rig:
            ax.bar(i - 0.2, rig, 0.38, color=ACC)
            ax.text(i - 0.2, rig + 1, f"{rig:g}", ha="center", color=FG, fontsize=FS)
        if ben:
            ax.bar(i + 0.2, ben, 0.38, color=WOOD_E)
            ax.text(i + 0.2, ben + 1, f"{ben:g}", ha="center", color=FG, fontsize=FS)
    ax.set_xticks(x)
    two = {"T-slot as drawn": "T-slot\nas drawn", "joints doubled": "joints\ndoubled",
           "+ one plate in the top": "+ one plate\nin the top", "welded steel": "welded\nsteel"}
    ax.set_xticklabels([two.get(n, n) for n in names[:len(rows)]], fontsize=FS - 2)
    ax.set_xlim(-0.6, len(rows) - 0.4)
    req = re.search(r"at least (\d+) Hz on a floor under (\d+) µm/s, (\d+) Hz under (\d+) µm/s, (\d+) Hz under "
                    r"(\d+) µm/s", R562).groups()
    for (f_, fl), c in zip(zip(req[::2], req[1::2]), (GAP, EST, SRC)):
        ax.axhline(float(f_), color=c, ls="--", lw=2)
        ax.text(len(rows) - 0.4, float(f_), f"{f_} Hz: floor < {fl} µm/s", color=c, fontsize=FS, va="center",
                clip_on=False)
    ax.set_ylabel("Hz", fontsize=FS)
    ax.set_ylim(0, 80)
    fig.text(0.70, 0.76, "■ on a rigid base", color=ACC, fontsize=FS)
    fig.text(0.70, 0.71, "■ on the anchored bench", color=WOOD_E, fontsize=FS)
    save(fig, "frame-modes.png")


def drive_depth():
    seen, rows = set(), []
    for r in FIT["bench"]["below_bench_top"]:
        if r["end"] == "top" and r["part"] not in seen:
            seen.add(r["part"])
            rows.append((r["part"].split(" (")[0].split(",")[0], r["depth_below_bench_top"]))
    rows.sort(key=lambda t: t[1])
    fig = cfig("How far the drive hangs under the bench top",
               "Each drive part's lowest point below the top (PR 562, fit.json; model)")
    ax = cax(fig, (0.36, 0.12, 0.6, 0.7))
    top_mm = 1.75 * IN
    ax.axvspan(0, top_mm, color=WOOD, zorder=0)
    ax.text(2, len(rows) - 0.1, "the top, 1-3/4 in.", ha="left", va="center", color=WOOD_E, fontsize=FS)
    for i, (nm, d) in enumerate(rows):
        ax.barh(i, d, color=ACC if d > top_mm else DIM, height=0.6)
        ax.text(d + 3, i, f"{d:.0f} mm", va="center", color=FG, fontsize=FS)
    clear = num(R562, r"with about (\d+) mm clear below")
    ax.axvline(clear, color=GAP, ls="--", lw=2.5)
    ax.text(clear - 3, -0.9, f"keep {clear:.0f} mm\nclear below", color=GAP, ha="right", fontsize=FS)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows], fontsize=FS)
    ax.set_xlim(0, 200)
    ax.set_ylim(-1.3, len(rows) + 0.3)
    ax.set_xlabel("mm below the bench top", fontsize=FS)
    save(fig, "drive-depth.png")


def level_checks():
    lvl = rx(BASM, r"level within ([\d.]+) mm/m along and across")
    twist = rx(BASM, r"corners in one plane within ([\d.]+) mm")
    flat = rx(BASM, r"flat within ([\d.]+) mm under the machine")
    fp = rx(BASM, r"the ([\d]+ × [\d]+) mm footprint")
    fw, fd = (float(v) for v in fp.split(" × "))
    fig, ax = canvas()
    ax.set_xlim(-1150, 1150)
    ax.set_ylim(-760, 720)
    ax.set_aspect("equal")
    L_, D_ = 72 * IN, 36 * IN
    rect(ax, -L_ / 2, L_ / 2, -D_ / 2, D_ / 2, WOOD, WOOD_E, 3, z=1)
    rect(ax, -60 - fw / 2, -60 + fw / 2, -fd / 2, fd / 2, "none", SRC, 3, ls="--", z=3)
    ax.text(-60, 0, f"under the machine\n({fw:.0f} × {fd:.0f} mm):\nflat within {flat} mm", ha="center", va="center",
            color=SRC)
    ax.plot([-L_ / 2, L_ / 2], [-D_ / 2, D_ / 2], color=EST, lw=2, ls=":")
    ax.plot([-L_ / 2, L_ / 2], [D_ / 2, -D_ / 2], color=EST, lw=2, ls=":")
    ax.text(L_ / 2 - 20, D_ / 2 + 40, f"strings corner to corner: the four corners\nin one plane within {twist} mm",
            color=EST, ha="right", va="bottom")
    ax.annotate("", xy=(L_ / 2, -D_ / 2 - 90), xytext=(-L_ / 2, -D_ / 2 - 90),
                arrowprops=dict(arrowstyle="<->", color=ACC, lw=3))
    ax.text(0, -D_ / 2 - 130, f"level along (72 in.) and across (36 in.): within {lvl} mm/m", color=ACC, ha="center",
            va="top")
    ax.text(-1130, -700, "Read the level at the middle and both ends, turned end for end; a machinist's level if the "
            "lab has one", color=DIM, fontsize=FS - 2, va="bottom")
    ax.text(-1130, 690, "The top's three checks (PR 500, bench-assembly.md §4; estimate)", color=DIM, va="top")
    save(fig, "level.png")


# ---------------------------------------------------------------------------------------------- the lift
def niosh():
    mult = {"H, reach 30 cm": num(LIFT, r"HM = 25/H = ([\d.]+)"), "V, start 25 cm": num(LIFT, r"VM = [^\n]*?= ([\d.]+) \|"),
            "D, travel 68 cm": num(LIFT, r"DM = [^\n]*?= ([\d.]+) \|"), "coupling, fair": num(LIFT, r"CM = ([\d.]+)")}
    rwl = num(LIFT, r"Recommended weight limit per person\*\* \| \| \*\*([\d.]+) kg")
    li = num(LIFT, r"\*\*Lifting index\*\*, 25 kg each \| \| \*\*([\d.]+)\*\*")
    li1 = num(LIFT, r"Lifting index, one person \(50 kg\) \| \| ([\d.]+)")
    lc = num(LIFT, r"Load constant \| (\d+) kg")
    fig = cfig("Why not a two-person carry", "The revised NIOSH equation per person, crate to bench (PR 500, "
               "laser-lift.md §2; calc)")
    ax = cax(fig, (0.25, 0.14, 0.3, 0.66))
    ks = list(mult)
    ax.barh(range(len(ks)), [mult[k] for k in ks], color=ACC, height=0.6)
    for i, k in enumerate(ks):
        ax.text(mult[k] - 0.02, i, f"{mult[k]:.2f}", ha="right", va="center", color=BG, fontsize=FS, fontweight="bold")
    ax.set_yticks(range(len(ks)))
    ax.set_yticklabels(ks, fontsize=FS)
    ax.set_xlim(0, 1)
    ax.set_title("the multipliers", color=FG, fontsize=FS, loc="left")
    ax2 = cax(fig, (0.64, 0.17, 0.33, 0.63))
    each = num(LIFT, r"\*\*Lifting index\*\*, (\d+) kg each")
    vals = [("load\nconstant", lc, DIM), ("limit,\neach", rwl, SRC), ("each\ncarries", each, GAP)]
    ax2.bar(range(3), [v[1] for v in vals], color=[v[2] for v in vals], width=0.6)
    for i, (k, v, c) in enumerate(vals):
        ax2.text(i, v + 0.6, f"{v:g} kg", ha="center", color=FG, fontsize=FS)
    ax2.set_xticks(range(3))
    ax2.set_xticklabels([v[0] for v in vals], fontsize=FS - 2)
    ax2.set_ylim(0, 30)
    ax2.set_title(f"lifting index {li:g}", color=GAP, fontsize=FS, loc="left")
    foot(fig, f"An index over 1 is raised risk. One person alone: {li1:g}.")
    save(fig, "niosh.png")


def lift_plan():
    top = 36 * IN
    v = num(LIFT, r"Start height V \| (\d+) cm") * 10
    push = num(LIFT, r"That takes about (\d+) N")
    lo, hi = (float(x) for x in rx(LIFT, r"Raise the table to ([\d–-]+) mm above the bench top").replace("–", "-").split("-"))
    h = YLR["panel_t"] + 266.0 - YLR["panel_t"]
    fig, ax = canvas()
    ax.set_xlim(-420, 3300)
    ax.set_ylim(-260, 2120)
    ax.set_aspect("equal")
    ax.plot([-200, 3300], [0, 0], color=FG, lw=3)
    # the crate on its pallet, the laser inside at V
    rect(ax, 0, 760, 0, 140, "#30363d", DIM, 2)
    rect(ax, 20, 740, 140, 140 + 16 * IN, "none", WOOD_E, 2, ls="--")
    rect(ax, 120, 120 + 497, v, v + h, "#1d3b5c", ACC, 2.5, z=4)
    ax.text(370, v + h / 2, "laser", ha="center", va="center")
    ax.text(380, 140 + 16 * IN + 40, "crate on a pallet", ha="center", va="bottom", color=WOOD_E)
    ax.annotate("", xy=(-60, v), xytext=(-60, 0), arrowprops=dict(arrowstyle="<->", color=EST, lw=2))
    ax.text(-80, v / 2, f"{v / 10:.0f} cm", color=EST, ha="right", va="center")
    # the cart, raised, at the bench's front edge
    cx0, cx1 = 1150, 1950
    ty = top + (lo + hi) / 2
    rect(ax, cx0, cx1, ty - 40, ty, "#30363d", FG, 2, z=3)
    ax.plot([cx0 + 60, cx1 - 60], [80, ty - 40], color=DIM, lw=3)
    ax.plot([cx0 + 60, cx1 - 60], [ty - 40, 80], color=DIM, lw=3)
    for x in (cx0 + 60, cx1 - 60):
        ax.add_patch(plt.Circle((x, 40), 40, color=DIM))
    rect(ax, cx0 + 150, cx0 + 150 + 497, ty, ty + h, "#1d3b5c", ACC, 2.5, ls="--", z=4)
    ax.text(cx0 - 30, ty + 20, f"cart table\n{lo:g}-{hi:g} mm above\nthe bench top", ha="right", va="bottom",
            color=FG)
    # the bench
    bx0, bx1 = cx1 + 10, cx1 + 10 + 914
    rect(ax, bx0, bx1, top - 44.5, top, WOOD, WOOD_E, 2.5, z=3)
    for x in (bx0 + 30, bx1 - 80):
        rect(ax, x, x + 50, 0, top - 44.5, STEEL, FG, 1.5, z=2)
    rect(ax, bx0 + 120, bx0 + 120 + 497, top, top + h, "#1d3b5c", ACC, 2.5, z=4)
    ax.text(bx0 + 370, top + h / 2, "its place", ha="center", va="center")
    ax.annotate("", xy=(bx0 + 150, top + h + 60), xytext=(cx0 + 450, top + h + 60),
                arrowprops=dict(arrowstyle="-|>", color=SRC, lw=4, mutation_scale=30))
    ax.text((bx0 + cx0) / 2 + 400, top + h + 110, f"slide it back: about {push:.0f} N, two people", color=SRC,
            ha="center", va="bottom")
    ax.annotate("", xy=(bx1 + 80, top), xytext=(bx1 + 80, 0), arrowprops=dict(arrowstyle="<->", color=EST, lw=2))
    ax.text(bx1 + 100, top / 2, f"{top:.0f} mm\n(36 in.)", color=EST, va="center")
    ax.annotate("", xy=(cx0 + 60, v + h / 2), xytext=(760, v + h / 2),
                arrowprops=dict(arrowstyle="-|>", color=FG, lw=2.5, mutation_scale=24))
    ax.text(950, v + h / 2 + 50, "slide out\n(or a short lift)", ha="center", va="bottom", color=FG)
    ax.text(-400, 2090, "The lift plan in elevation (PR 500, laser-lift.md): three people, one minding the fiber",
            color=DIM, va="top")
    ax.text(-400, -230, "Fiber coiled at 400 mm across or more, strapped on foam to the chassis top", color=DIM,
            va="bottom")
    save(fig, "lift.png")


def mast_modes():
    cases = [("as first drawn", "drawn_h8_6"), ("on B5's plate", "plate_h8_6"), ("plate + wall tie", "plate_tie_h8_6"),
             ("all four fixes (#409)", "fixed409_h8_6"), ("the same, reel off the mast", "fixed409_noreel_h8_6"),
             ("the reel on the wall", "reel_wall_h8_6")]
    fig = cfig("The fiber mast's first mode", "PR 500's runs of ft_mast.py (struct-mast.json; model)")
    ax = cax(fig, (0.36, 0.13, 0.6, 0.7))
    vals = [MAST5["runs"][k]["freqs_hz"][0] for _, k in cases]
    lo_, hi_ = (float(x) for x in rx(prf(500, I500 + "bench-stiffness.md").read_text(),
                                     r"the fans' and pump's (\d+–\d+) Hz band").split("–"))
    ax.axvspan(lo_, hi_, color=EST, alpha=0.18, zorder=0)
    ax.text((lo_ * hi_) ** 0.5, -0.85, f"fans, pump:\n{lo_:g}–{hi_:g} Hz", color=EST, ha="center", fontsize=FS - 2)
    ax.barh(range(len(cases)), vals, color=[ACC if v > hi_ else (EST if v > lo_ else GAP) for v in vals], height=0.6)
    for i, v_ in enumerate(vals):
        ax.text(v_ * 1.08, i, f"{v_:.1f} Hz", va="center", color=FG, fontsize=FS)
    ax.set_xscale("log")
    ax.set_xlim(1, 1000)
    ax.set_ylim(-1.3, len(cases) - 0.4)
    ax.set_yticks(range(len(cases)))
    ax.set_yticklabels([c[0] for c in cases], fontsize=FS)
    ax.set_xlabel("first mode (Hz, log scale)", fontsize=FS)
    save(fig, "mast.png")


# ---------------------------------------------------------------------------------------------- power
def circuits():
    ca = PJ["circuit_a"]["current_a"]
    mains = PJ["mains"]
    chil_lo = num(COOL, r"\| 7\.5–17\.4 A, 110 V") if False else float(rx(COOL, r"([\d.]+)–[\d.]+ A, 110 V: a dedicated 20 A"))
    chil_hi = float(PB5["C"]["max_A_at_supply"])
    rows = [("A: the laser, 208 V", ca["typical"], ca["max_estimate"], 20.0),
            ("B: FT-1, 20 A circuit", mains["held"], mains["peak"], 20.0),
            ("B: the cabinet's plug", mains["q1_held"], mains["q1_peak"], 15.0),
            ("C: the chiller, 120 V", chil_lo, chil_hi, 20.0)]
    fig = cfig("Each circuit's draw against its limit", "bar: typical (or held) to most · red: 80 % continuous · "
               "white: the rating")
    ax = cax(fig, (0.3, 0.13, 0.66, 0.7))
    for i, (nm, lo, hi, rating) in enumerate(rows):
        y = len(rows) - 1 - i
        over = hi > 0.8 * rating
        ax.barh(y, hi - lo, left=lo, height=0.5, color=GAP if over else ACC)
        ax.text(lo - 0.3, y, f"{lo:g}", ha="right", va="center", color=FG, fontsize=FS)
        ax.text(hi + 0.3, y, f"{hi:g}", ha="left", va="center", color=FG, fontsize=FS, fontweight="bold")
        ax.plot([0.8 * rating] * 2, [y - 0.4, y + 0.4], color=GAP, lw=3)
        ax.plot([rating] * 2, [y - 0.4, y + 0.4], color=FG, lw=3)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=FS)
    ax.set_xlim(0, 22)
    ax.set_xlabel("amps", fontsize=FS)
    foot(fig, f"PR 500, power.json (model, source). C: {chil_hi:g} A; its nameplate decides.")
    save(fig, "circuits.png")


def circuit_b():
    rows = [r for r in csv.DictReader(open(prf(500, "desktop-lpbf/fast-track/control/power-budget.csv")))
            if r["circuit"].startswith("B: 120 V, 20 A") and "not fitted" not in r["circuit"]]
    names = (("PC", "PC + monitor"), ("Scan head", "scan head, ±15 V"), ("Heaters", "bed heaters (24 V)"),
             ("24 V CTRL", "24 V controls"), ("Zaber", "Zaber stages"), ("Raspberry", "Pi 5 + camera"),
             ("Photodiode", "photodiode, AE, scope"))
    short = (lambda ld: next((v for k, v in names if ld.startswith(k)), ld[:22]))
    tot = PB5["B"]
    mains = PJ["mains"]
    data = [(short(r["load"]), float(r["typical_W"]) / float(r["V"]), float(r["max_A_at_supply"]), ACC) for r in rows]
    data += [("sum of the rows", float(tot["typical_W"]) / float(tot["V"]), float(tot["max_A_at_supply"]), EST),
             ("FT-1, ft_electrical.py", mains["held"], mains["peak"], GAP)]
    fig = cfig("Circuit B: what plugs into it", "bar: typical to most · PR 500, power-budget.csv (estimate), "
               "power.json (model)")
    ax = cax(fig, (0.31, 0.12, 0.62, 0.71))
    for i, (nm, lo, hi, c) in enumerate(data):
        y = len(data) - 1 - i
        ax.barh(y, max(hi - lo, 0.08), left=lo, height=0.55, color=c)
        ax.text(hi + 0.2, y, f"{hi:g} A", va="center", color=FG, fontsize=FS - 2)
    for a_, c, t, ha, dx in ((12.0, GAP, "15 A receptacle: 12 A", "right", -0.15),
                             (16.0, FG, "20 A circuit: 16 A", "left", -3.6)):
        ax.axvline(a_, color=c, ls="--", lw=2.5)
        ax.text(a_ + dx, len(data) + 0.05, t, color=c, ha=ha, va="bottom", fontsize=FS - 2, clip_on=False)
    ax.set_yticks(range(len(data)))
    ax.set_yticklabels([d[0] for d in data][::-1], fontsize=FS - 2)
    ax.set_xlim(0, 17.5)
    ax.set_ylim(-0.6, len(data) - 0.1)
    ax.set_xlabel("amps", fontsize=FS)
    save(fig, "circuit-b.png")


def volts():
    v = PJ["circuit_a"]["voltage"]
    lo = PJ["circuit_a"]["laser"]["label_v"][0]
    fig = cfig(f"{v['nominal']:.0f} V leaves the laser {(v['nominal'] - lo) / lo * 100:.0f} % over its minimum",
               "Volts at the laser against branch length (PR 500, power_calc.py; model)")
    ax = cax(fig)
    for awg, ls in ((12, "-"), (10, "--")):
        d = [r for r in v["drops"] if r["branch_awg"] == awg]
        x = [r["branch_ft"] for r in d]
        ax.plot(x, [r["at_laser_nominal_v"] for r in d], ls, color=ACC, lw=3, marker="o", ms=9)
        ax.plot(x, [r["at_laser_low_service_v"] for r in d], ls, color=GAP, lw=3, marker="o", ms=9)
    ax.axhline(lo, color=EST, lw=3)
    ax.text(100, lo + 0.5, f"the label's minimum: {lo:.0f} V", color=EST, ha="right", fontsize=FS)
    ax.text(25, 207.6, f"service at {v['nominal']:.0f} V", color=ACC, fontsize=FS)
    ax.text(25, 197.4, f"service at {v['service_band'][0]} V, the band's bottom (estimate)", color=GAP, fontsize=FS)
    ax.text(100, 191, "solid: 12 AWG branch · dashed: 10 AWG", color=DIM, ha="right", fontsize=FS)
    ax.set_xlabel("branch length, one way (ft)", fontsize=FS)
    ax.set_ylabel("volts at the laser", fontsize=FS)
    ax.set_ylim(190, 210)
    save(fig, "volts.png")


def cord():
    fig, ax = canvas()
    ax.set_xlim(0, 1300)
    ax.set_ylim(0, 880)
    cells = [("Panel 1PA, 208Y/120 V", "two legs: 208 V; each 120 V to ground", FG),
             ("20 A two-pole breaker", "IPG asks 20 A or less; 125 % of 10 A is 12.5 A", FG),
             ("Lockable two-pole disconnect, near the machine", "the laser's lockout point: S26 padlock and hasp", SRC),
             ("Receptacle: Facilities picks (L6-20R suggested)", "not an L6-15R on a 20 A circuit", EST),
             ("12/3 SJOOW cord, about 3 m, with an L6-20P", "25 A cord: the 20 A breaker protects it", FG),
             ("The laser's terminals: L, N, PE", "on 208 V, L and N are both live", GAP)]
    y = 790
    for i, (a, b, c) in enumerate(cells):
        ax.add_patch(Rectangle((60, y - 95), 1180, 100, facecolor=PANEL, edgecolor=c, lw=2.5))
        ax.text(90, y - 25, a, color=c, fontsize=FS + 2, va="center", fontweight="bold")
        ax.text(90, y - 70, b, color=DIM, fontsize=FS, va="center")
        if i < len(cells) - 1:
            ax.annotate("", xy=(650, y - 120), xytext=(650, y - 95), arrowprops=dict(arrowstyle="-|>", color=FG, lw=2))
        y -= 125
    ax.text(60, 25, "Off at the disconnect, never at the laser's own switch alone (PR 500)",
            color=GAP, fontsize=FS, va="bottom")
    save(fig, "cord.png")


# ---------------------------------------------------------------------------------------------- the chiller
def capacity():
    typ, high, peak = (num(COOL, r"water-cooled \| ([\d,]+) / ([\d,]+) \| ([\d,]+) \|", g) for g in (1, 2, 3))
    ht, hh = (num(COOL, r"hurrySCAN 25 \(L3\)[^|]*\| (\d+) typical, (\d+) upper bound", g) for g in (1, 2))
    cap = num(COOL, r"TEYU CW-6000DN\]\([^)]*\) \| ([\d.]+) kW") * 1000
    room = rx(COOL, r"\*\*([\d.–]+) kW\*\*, [\d.–]+ kW at peak")
    fig = cfig("The TEYU CW-6000DN against FT-1's heat", "Heat into the water (cooling/README.md §1) against TEYU's "
               "rated cooling")
    ax = cax(fig, (0.24, 0.14, 0.72, 0.66))
    cases = [("typical build", typ, ht, 0.0), ("high build", high, hh, 0.0),
             ("power check\n+ beam dump", high, hh, peak - high - hh)]
    for i, (nm, la, he, du) in enumerate(cases):
        y = len(cases) - 1 - i
        ax.barh(y, la, color=ACC, height=0.55)
        ax.barh(y, he, left=la, color=SRC, height=0.55)
        if du:
            ax.barh(y, du, left=la + he, color=EST, height=0.55)
        ax.text(la + he + du + 40, y, f"{(la + he + du) / 1000:.2f} kW", va="center", color=FG, fontsize=FS)
    ax.axvline(cap, color=GAP, lw=3)
    ax.text(cap - 30, -0.62, f"CW-6000DN: {cap / 1000:.2f} kW", color=GAP, ha="right", va="center", fontsize=FS)
    ax.set_ylim(-0.85, 2.5)
    ax.set_yticks(range(len(cases)))
    ax.set_yticklabels([c[0] for c in cases][::-1], fontsize=FS)
    ax.set_xlim(0, 3500)
    ax.set_xlabel("W", fontsize=FS)
    fig.text(0.24, 0.835, "■ laser", color=ACC, fontsize=FS)
    fig.text(0.36, 0.835, "■ scan head", color=SRC, fontsize=FS)
    fig.text(0.52, 0.835, "■ beam dump (power checks only)", color=EST, fontsize=FS)
    foot(fig, f"It puts {room} kW into the room, where the building loop (later) would put 0.3 kW.")
    save(fig, "capacity.png")


def hookup():
    br = CHJ["inputs"]["branches_lpm"]
    g = CHJ["inputs"]["gauge_set_bar"]
    fig, ax = canvas()
    ax.set_xlim(0, 1300)
    ax.set_ylim(0, 880)
    ax.add_patch(Rectangle((40, 300), 230, 360, facecolor=PANEL, edgecolor=ACC, lw=3))
    ax.text(155, 560, "TEYU\nCW-6000DN", ha="center", va="center", fontsize=FS + 2, fontweight="bold")
    ax.text(155, 410, f"{CHJ['timed_fill']['tank_liters']} L tank\nfront-panel\ngauge", ha="center", va="center",
            color=DIM)
    pipe = dict(color=LOOP, lw=5, solid_capstyle="round")
    yo, yi = 610, 350
    ax.plot([270, 920], [yo, yo], **pipe)
    ax.plot([270, 920], [yi, yi], **pipe)
    ax.text(285, yo + 20, "OUT", color=DIM, fontsize=FS - 2)
    ax.text(285, yi + 20, "IN", color=DIM, fontsize=FS - 2)
    for y in (yo, yi):
        ax.add_patch(Rectangle((330, y - 18), 60, 36, facecolor=BG, edgecolor=FG, lw=2, zorder=5))
    ax.text(360, yi - 60, "BSPP-to-NPT\nadapters", ha="center", va="top", color=FG, fontsize=FS - 2)
    ax.plot([450, 450], [yi, yo], **pipe)
    ax.add_patch(Polygon([[430, 500], [470, 500], [450, 470]], color=EST, zorder=6))
    ax.add_patch(Polygon([[430, 440], [470, 440], [450, 470]], color=EST, zorder=6))
    ax.text(490, 470, f"bypass ball valve:\nset for {g:g} bar\non the gauge", color=EST, va="center", fontsize=FS)
    ax.text(660, yo + 25, "3/8 in. Push-Lok,\n2 m each way", color=FG, ha="center", va="bottom", fontsize=FS)
    ys = [780, 610, 440]
    labels = [f"laser: {br['laser']:g} L/min\nno valve; FS-150 later", f"scan head: {br['head']:g} L/min\n6 mm tube, 2 m at most",
              f"beam dump: {br['dump']:g} L/min\npower checks only"]
    for y, t in zip(ys, labels):
        ax.plot([920, 920], [yi, ys[0]], **pipe)
        ax.plot([920, 945], [y, y], **pipe)
        ax.add_patch(Rectangle((945, y - 65), 340, 130, facecolor=PANEL, edgecolor=ACC, lw=2.5, zorder=5))
        ax.text(1115, y, t, ha="center", va="center", fontsize=FS - 2, zorder=6)
    p6k = next(k for k in CHJ["pumps"] if k.startswith("0.6 kW"))
    nb_ = CHJ["pumps"][p6k]["no_bypass_bar_all_branches"]
    ax.text(40, 200, f"Without the bypass the pump runs near shutoff: about {nb_:.1f} bar at the laser,\nover IPG's "
            f"{CHJ['inputs']['ipg_bar'][1]:g} bar (model, if the DN has the {p6k.split(',')[0]} pump)", color=GAP,
            fontsize=FS, va="top")
    ax.text(40, 60, "PR 500, chilled-water.md §0.1. Booked now: the fittings and the first fill.", color=DIM,
            fontsize=FS, va="bottom")
    save(fig, "hookup.png")


def bypass():
    fig = cfig("Why the chiller needs its bypass", "PR 500, chiller_calc.py (model): TEYU doesn't say which pump "
               "the DN has")
    ax = cax(fig)
    q = np.linspace(0, 75, 100)
    for (k, p), c in zip(CHJ["inputs"]["pumps"].items(), (GAP, ACC)):
        ax.plot(q, p["shutoff_bar"] * (1 - (q / p["max_lpm"]) ** 2), color=c, lw=3.5, label=f"pump {k.split(',')[0]}")
    lo, hi = CHJ["inputs"]["ipg_bar"]
    ax.axhspan(lo, hi, color=SRC, alpha=0.12)
    ax.axhline(hi, color=SRC, lw=2.5)
    ax.text(74, hi + 0.08, f"IPG's {hi:g} bar", color=SRC, ha="right", fontsize=FS)
    p6 = CHJ["pumps"]["0.6 kW, 4 bar, 75 L/min"]
    nb = sum(CHJ["inputs"]["branches_lpm"].values())
    ax.plot(nb, p6["no_bypass_bar_all_branches"], "o", color=GAP, ms=15)
    ax.annotate(f"branches alone, {nb:g} L/min:\n{p6['no_bypass_bar_all_branches']} bar", (nb, p6["no_bypass_bar_all_branches"]),
                (16, 4.45), color=GAP, fontsize=FS, arrowprops=dict(arrowstyle="-", color=GAP))
    g = CHJ["inputs"]["gauge_set_bar"]
    ax.plot(p6["pump_lpm_at_gauge_set"], g, "o", color=SRC, ms=15)
    ax.annotate(f"bypass open: {p6['pump_lpm_at_gauge_set']:.0f} L/min at {g:g} bar", (p6["pump_lpm_at_gauge_set"], g),
                (24, 0.35), color=SRC, fontsize=FS, arrowprops=dict(arrowstyle="-", color=SRC))
    ax.set_xlim(0, 76)
    ax.set_ylim(0, 4.8)
    ax.set_xlabel("flow through the pump (L/min)", fontsize=FS)
    ax.set_ylabel("pressure (bar)", fontsize=FS)
    ax.legend(loc="lower left", fontsize=FS, facecolor=PANEL, edgecolor=GRID, labelcolor=FG)
    save(fig, "bypass.png")


def headtube():
    d = CHJ["head_lpm_at_2.3_bar"]
    xs = [float(re.match(r"([\d.]+) m", k).group(1)) for k in d]
    ys = list(d.values())
    fig = cfig("Keep the scan head's 6 mm tube short", "Head flow against 6 mm tube length, in and out (PR 500, "
               "chiller_calc.py; model)")
    ax = cax(fig)
    ax.plot(xs, ys, "o-", color=ACC, lw=3.5, ms=14)
    for x, y in zip(xs, ys):
        ax.text(x + 0.08, y + 0.15, f"{y:g} L/min", color=FG, fontsize=FS)
    typ_head = CHJ["inputs"]["branches_lpm"]["head"]
    ax.axhline(typ_head, color=SRC, ls="--", lw=2.5)
    ax.text(4.0, typ_head + 0.1, f"SCANLAB's typical {typ_head:g} L/min", color=SRC, ha="right", fontsize=FS)
    ax.axvline(2.0, color=EST, lw=2.5)
    ax.text(2.05, 1.0, "the plan: 2 m at most,\n3/8 in. hose to within 1 m", color=EST, fontsize=FS)
    ax.set_xlim(0.5, 4.3)
    ax.set_ylim(0, 7.5)
    ax.set_xlabel("6 mm tube, meters", fontsize=FS)
    ax.set_ylabel("L/min at the head", fontsize=FS)
    save(fig, "headtube.png")


def bucket():
    tf = CHJ["timed_fill"]
    s = tf["seconds"]
    fig = cfig("Measuring the laser's flow with a bucket", f"The laser's return hose into a bucket for {s} s "
               f"(PR 500, chilled-water.md §0.3)")
    ax = cax(fig)
    q = np.linspace(0, 7, 50)
    ax.plot(q, q * s / 60, color=ACC, lw=3.5)
    ipg_min = num(prf(500, I500 + "chilled-water.md").read_text(),
                  r"IPG's minimum flow for its water-cooled YLR lasers is ([\d.]+) L/min")
    for qq, c, t in ((ipg_min, GAP, "IPG's minimum"), (CHJ["inputs"]["branches_lpm"]["laser"], SRC, "pass")):
        ax.plot(qq, qq * s / 60, "o", color=c, ms=15)
        ax.text(qq + 0.12, qq * s / 60 - 0.25, f"{t}: {qq:g} L/min = {qq * s / 60:.2f} L", color=c, fontsize=FS)
    ax.set_xlabel("flow (L/min)", fontsize=FS)
    ax.set_ylabel(f"liters in {s} s", fontsize=FS)
    ax.set_xlim(0, 7)
    ax.set_ylim(0, 3.6)
    foot(fig, "Log the flow and the gauge; measure again after any hose or bypass change.")
    save(fig, "bucket.png")


def string():
    fig, ax = canvas()
    ax.set_xlim(0, 1300)
    ax.set_ylim(0, 880)
    items = [("H-03", "the head's flow switch,\nclosed at flow", ACC, "-"), ("chiller alarm", "the contact that is\n"
             "closed with no alarm", ACC, "-"), ("FS-150 (later)", "the laser branch's\nflow switch", DIM, "--")]
    x = 90
    ax.plot([40, 1260], [560, 560], color=FG, lw=3)
    for nm, sub, c, ls in items:
        ax.add_patch(Rectangle((x, 500), 300, 120, facecolor=PANEL, edgecolor=c, lw=3, ls=ls, zorder=4))
        ax.text(x + 150, 575, nm, ha="center", va="center", fontsize=FS + 2, fontweight="bold", color=c, zorder=5)
        ax.text(x + 150, 440, sub, ha="center", va="top", fontsize=FS - 1, color=DIM)
        x += 380
    ax.text(40, 640, "24 V", color=FG, fontsize=FS)
    ax.text(1260, 640, "Pi WATER_OK (GPIO 2,\nthrough the opto board)", color=FG, fontsize=FS, ha="right")
    ax.text(40, 250, "Any open contact: COOLING_FAULT. No new input and no new ftctl code.", color=FG, fontsize=FS)
    ax.text(40, 190, "Until the FS-150: the bucket check and the laser's own LASER_FAULT.", color=EST, fontsize=FS)
    ax.text(40, 130, "Check: stop the chiller, or unplug the alarm lead: WATER_OK drops.", color=SRC, fontsize=FS)
    ax.text(40, 830, "The cooling string, in series (PR 500, chilled-water.md §0.2)", color=DIM, fontsize=FS, va="top")
    save(fig, "string.png")


def dew():
    t = SIZE["dew_point"]["table"]
    tw = num(prf(500, I500 + "chilled-water.md").read_text(), r"constant-temperature mode at (\d+) °C")
    fig = cfig(f"{tw:g} °C water stays above the room's dew point", f"Dew point against the room (cooling.py, Magnus; "
               f"model); water at {tw:g} °C (PR 500)")
    ax = cax(fig)
    x = [r["t_room"] for r in t]
    for k, c in (("rh50", SRC), ("rh60", EST), ("rh70", GAP)):
        ax.plot(x, [r[k] for r in t], "o-", color=c, lw=3, ms=9)
        ax.text(x[-1] + 0.1, t[-1][k], f"{k[2:]} % RH", color=c, va="center", fontsize=FS)
    ax.axhline(tw, color=ACC, lw=3)
    ax.text(20.05, tw + 0.2, f"the water: {tw:g} °C", color=ACC, fontsize=FS)
    ax.axhspan(tw - 2, tw, color=GAP, alpha=0.12)
    ax.text(20.05, 20.7, "under 2 K of margin", color=GAP, fontsize=FS)
    ax.set_xlim(20, 27.3)
    ax.set_ylim(8, 24)
    ax.set_xlabel("room temperature (°C)", fontsize=FS)
    ax.set_ylabel("dew point (°C)", fontsize=FS)
    foot(fig, "No humidity sensor in the now set (PR 561): read a hygrometer first.")
    save(fig, "dew.png")


# ---------------------------------------------------------------------------------------------- argon
def argon():
    names = {("d40", 1): "shallow Ø40, coupons", ("v40", 3): "tall Ø40, 3 vertical bars", ("t3", 1): "T3, 1 flat bar",
             ("t3", 3): "T3, 3 flat bars"}
    rows = []
    for b in MOD["builds"]:
        k = (b["module"], b["bars"])
        if k in names and b["stage"] == "A" and names[k] not in [r[0] for r in rows]:
            rows.append((names[k], b["cylinders_full"], b["cylinders_low"]))
    fig = cfig("Argon a build, against one cylinder", "PR 562, modules.py (model). Full flow is ftctl's default "
               "for now")
    ax = cax(fig, (0.3, 0.13, 0.66, 0.7))
    for i, (nm, full, low) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.barh(y + 0.18, full[1], height=0.34, color=EST)
        ax.barh(y - 0.18, low[1], height=0.34, color=ACC)
        rng = (lambda v: f"{v[0]:g}" if v[0] == v[1] else f"{v[0]:g}–{v[1]:g}")
        ax.text(full[1] + 0.04, y + 0.18, f"{rng(full)} full flow", va="center", fontsize=FS - 2, color=FG)
        ax.text(low[1] + 0.04, y - 0.18, f"{rng(low)} low flow", va="center", fontsize=FS - 2, color=ACC)
    ax.axvline(1.0, color=GAP, lw=3)
    ax.text(1.02, len(rows) - 0.45, "one cylinder", color=GAP, fontsize=FS)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=FS)
    ax.set_xlim(0, 3.2)
    ax.set_xlabel("size-300 cylinders a build", fontsize=FS)
    save(fig, "argon.png")


def cylinder():
    reg = rx(GAS506, r"Set to (\d+ psig) and \*\*locked\*\*")
    rel = rx(GAS506, r"A \*\*(\d+ psig) line relief\*\*")
    fig, ax = canvas()
    ax.set_xlim(0, 1300)
    ax.set_ylim(0, 880)
    ax.add_patch(Rectangle((40, 60), 40, 780, facecolor=WOOD, edgecolor=EST, lw=2))
    ax.text(60, 850, "wall", color=EST, ha="center", va="top", fontsize=FS - 2)
    cx, w, h0, h1 = 200, 140, 60, 700
    ax.add_patch(Rectangle((cx - w / 2, h0), w, h1 - h0, facecolor="#57606a", edgecolor=FG, lw=2))
    ax.add_patch(Polygon([[cx - w / 2, h1], [cx + w / 2, h1], [cx + 25, h1 + 60], [cx - 25, h1 + 60]],
                         facecolor="#57606a", edgecolor=FG, lw=2))
    for frac in (1 / 3, 2 / 3):
        y = h0 + frac * (h1 - h0)
        ax.plot([80, cx + w / 2 + 10], [y, y], color=SRC, lw=6)
        ax.text(cx + w / 2 + 25, y, f"strap at {'1/3' if frac < 0.5 else '2/3'} height (S22)", color=SRC, va="center")
    ax.add_patch(Rectangle((cx - 30, h1 + 60), 60, 50, facecolor=EST, edgecolor=FG, lw=2))
    ax.text(cx + 45, h1 + 95, f"regulator: {reg}, locked", color=EST, va="center")
    ax.plot([cx, cx, 640], [h1 + 110, 810, 810], color=FG, lw=3)
    ax.text(470, 822, f"{rel} line relief", color=GAP, va="bottom", ha="center")
    ax.plot([640, 760, 760], [810, 810, 640], color=LOOP, lw=4)
    ax.text(780, 760, "hose to the gas panel\n(on two wall rails, A05)", color=LOOP, va="center")
    ax.add_patch(Rectangle((700, 360), 420, 280, facecolor=PANEL, edgecolor=ACC, lw=2.5))
    ax.text(910, 540, "gas panel", ha="center", va="center", fontsize=FS + 2, fontweight="bold")
    ax.text(910, 450, "No. 81 orifice: the flow cap\nG-01, the meter, G-03", ha="center", va="center", color=DIM)
    ax.text(330, 300, "one size-300 cylinder:\nthe booth's third spot\n(the atomizer has two)", color=FG)
    ax.text(330, 130, "cap on whenever the regulator is off;\nmoved only on a cylinder cart", color=DIM)
    save(fig, "cylinder.png")


def o2dump():
    v = AUD["EHS-23"]["value"]
    booth1, booth2, room = (float(x) for x in re.findall(r"([\d.]+) \(", v)[:3])
    t = AUD["GAS-32"]["value"]
    fig = cfig("If FT-1's cylinder empties into the booth", "O₂ after a full size-300 dump, perfectly mixed "
               "(PR 561's audit, EHS-23; model)")
    ax = cax(fig, (0.1, 0.14, 0.58, 0.68))
    vol = rx(v, r"room ~(\d+) m3")
    psig = rx(AUD["GAS-32"]["conditions"], r"at ([\d,]+) psig")
    rows = [(f"the room\n(~{vol} m³)", room, SRC), ("the booth,\none cylinder", booth1, EST), ("the booth,\ntwo", booth2, GAP)]
    ax.bar(range(3), [r[1] for r in rows], color=[r[2] for r in rows], width=0.6)
    for i, r in enumerate(rows):
        ax.text(i, r[1] + 0.2, f"{r[1]:g} %", ha="center", color=FG, fontsize=FS)
    ax.axhline(19.5, color=FG, ls="--", lw=2)
    ax.text(2.45, 19.7, "19.5 %: the alarm", color=FG, ha="right", fontsize=FS)
    ax.set_xticks(range(3))
    ax.set_xticklabels([r[0] for r in rows], fontsize=FS)
    ax.set_ylim(10, 22)
    ax.set_ylabel("% O₂", fontsize=FS)
    fig.text(0.72, 0.75, f"A broken 1/4 in. line\nat {psig} psig takes\nthe booth under 19.5 %\nin {t.split(' ')[0]} s "
             f"(model)", color=FG, fontsize=FS, va="top")
    n23 = next(r for r in csv.DictReader(open(FT / "parts.csv")) if r["id"] == "S23")["notes"]
    up, arg = rx(n23, r"mounts it about (\d+ ft) up"), rx(n23, r"argon sensors at ([\d-]+ in\.)")
    fig.text(0.72, 0.42, f"The sensor's height:\n{up} (the manual) or\n{arg} for argon?\nEHS decides", color=EST,
             fontsize=FS, va="top")
    save(fig, "o2dump.png")


def copies():
    """Figures from open PRs, copied into assets/ (committed)."""
    from PIL import Image
    src = Image.open(prf(562, B562 + "cad/out/section-y0.png")).convert("RGB")
    src.crop((90, 640, 840, 1560)).save(OUT / "pr562-section-drive.png")
    Image.open(prf(562, B562 + "cad/out/iso-below.png")).convert("RGB").save(OUT / "pr562-iso-below.png")
    Image.open(prf(500, "desktop-lpbf/fast-track/control/diagrams/power-single-line.png")).convert("RGB").save(
        OUT / "pr500-one-line.png")


V2 = [plan_v2, floor_chart, frame_modes, drive_depth, level_checks, niosh, lift_plan, mast_modes, circuits, circuit_b,
      volts, cord,
      capacity, hookup, bypass, headtube, bucket, string, dew, argon, cylinder, o2dump, copies]


def main():
    OUT.mkdir(exist_ok=True)
    only = set(sys.argv[1:])
    if "--v1" in only:                 # v1's stills that v2 still shows (committed; redraw only if their sources change)
        bench_b1()
        plan_b9()
        plan_laser()
        clip_b7()
        return                         # v1's loop drawings (loop, trip, plan_overview) are no longer shown or committed
    for f in V2:
        if not only or f.__name__ in only:
            f()


if __name__ == "__main__":
    main()
