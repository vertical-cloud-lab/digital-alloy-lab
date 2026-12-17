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
sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/desktop-lpbf/fast-track/video/every-step")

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


def main():
    from es import heavy_slot
    OUT.mkdir(exist_ok=True)
    with heavy_slot("ch5 assets"):
        plan_overview()
        plan_b9()
        plan_laser()
        bench_b1()
        clip_b7()
        loop("loop-overview.png", "all")
        loop("loop-tie.png", {"tie"})
        loop("loop-b1.png", {"bv1", "strn", "sol"})
        loop("loop-b2.png", {"glb", "cv"})
        loop("loop-b3.png", {"hx", "rot", "chk", "bv2"})
        loop("loop-l1.png", {"tank", "pump"})
        loop("loop-l2.png", {"byp"})
        loop("loop-l3.png", {"filt", "sens"})
        loop("loop-fill.png", {"tank", "filt", "byp", "lbr", "hbr"})
        trip()


if __name__ == "__main__":
    main()
