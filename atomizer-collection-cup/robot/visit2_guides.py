"""Picture guides for the measuring-sheet items that were unclear on the first visit (Audrey, Dec 29; readings.md).

    xvfb-run -a python robot/visit2_guides.py [centering_ring tower port ground latch]   # PNGs in robot/out/img/

  centering_ring_guide.png    item 4 now (Dec 24: 7): the centering ring inside the KF joint
  ultrasonic_tower_guide.png  item 14 now (Dec 24: 13): the ultrasonic tower on the side door, and its cable
  chamber_port_guide.png      item 15: a spare port on the chamber for a pressure switch (robot only)
  ground_guide.png            item F6: a ground point, and ohms from it to the atomizer's frame
  latch_guide.png             item F7: which latch (the furnace lid's), and the door's knobs

The KF parts are to scale (params.py's KF50 and the cone measured on 2026-12-04). The machine is schematic: its
measured edges come from readings.py (Dec 29), the rest from the training-video model in params_r.ROOM (byu-vcl PR
318's refined model and DAL PR 189's), whose heights above the cone run about 60 mm high against the measured lid
knob. The other unclear items already have guides: the KF clamp (kf_clamp_guide.png) and the spare KF parts
(kf_spares_guide.png). Dec 24 items 16 and 17 were the twist collar's only and are gone from the current sheet.
"""

import math
import sys
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Arc, Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import params as P  # noqa: E402
import scene3d as S  # noqa: E402
import readings as RD  # noqa: E402

OUT = HERE / "out" / "img"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12})
RED, BLUE, GRAY, INK, GREEN = "#c0392b", "#1f5fa8", "#777777", "#111111", "#1e8449"
STEEL, STEEL_DK, JAW, ORING, BRASS = "#d5d9de", "#aab1b9", "#4a4f55", "#6b4226", "#a86a1c"
PURPLE = "#6c3483"
M = RD.M

# ----------------------------------------------------------------------------------------------- helpers


def arrow(ax, p0, p1, color=RED, lw=1.8, both=True, ms=13):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="<|-|>" if both else "-|>", mutation_scale=ms, lw=lw,
                                 color=color, shrinkA=0, shrinkB=0, zorder=12))


def tag(ax, xy, text, color=RED, fs=13, **kw):
    kw.setdefault("ha", "center")
    kw.setdefault("va", "center")
    ax.text(*xy, text, color="white", fontsize=fs, fontweight="bold", zorder=14,
            bbox=dict(boxstyle="round,pad=0.25", fc=color, ec="none"), **kw)


def setup(ax, xlim, ylim):
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)


def text_block(ax, items, y=0.98, width=46, dy=0.052, x=0.02):
    """Wrapped lines in axes fraction: items are (text, style dict). An empty text adds a small gap."""
    ax.axis("off")
    for text, kw in items:
        if text == "":
            y -= dy * 0.5
            continue
        style = dict(fontsize=12, color=INK, ha="left", va="top")
        style.update(kw)
        w = style.pop("width", width)
        ind = style.pop("indent", 0.0)
        wrapped = textwrap.wrap(text, w)
        ax.text(x + ind, y, "\n".join(wrapped), transform=ax.transAxes, linespacing=1.3, **style)
        y -= dy * len(wrapped) * style.get("fontsize", 12) / 12
    return y


def header(fig, title, sub, width=150):
    fig.text(0.02, 0.975, title, fontsize=21, fontweight="bold", va="top")
    fig.text(0.02, 0.928, "\n".join(textwrap.wrap(sub, width)), fontsize=12.5, va="top", color="#333",
             linespacing=1.35)


def footer(fig, text):
    fig.text(0.02, 0.012, text, fontsize=9.5, color=GRAY, va="bottom")


def box(ax, xy, w, h, fc="#faf6ee", ec="#c9b98f"):
    ax.add_patch(FancyBboxPatch(xy, w, h, boxstyle="round,pad=0.01,rounding_size=0.02", transform=ax.transAxes,
                                fc=fc, ec=ec, lw=1.0, zorder=0))


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / name
    fig.savefig(p, dpi=110, facecolor="white")
    plt.close(fig)
    print(p.relative_to(HERE.parent.parent))


# ------------------------------------------------------------------------------- the machine, schematic
# Heights above the floor; x from the cone's axis (right +), y back into the machine (+). Measured (readings.py):
# the KF face, the chamber's underside and front, the handles, the knob, the rails, the door's swing. Estimated
# (params_r.ROOM, about 60 mm taken off its heights above the cone): the chamber's top and sides, the furnace, the
# lid, the latch, the door's place and knobs, the tower.
FACE = M["face_to_floor"]                               # 246
UNDER = FACE + M["chamber_bot_above_face"]              # 425: the chamber's underside
CH = dict(x0=-403.0, x1=182.0, top=1070.0)              # the chamber (front view), D-shaped: round right end
FUR = dict(x0=-423.0, x1=-153.0, top=1290.0)            # the furnace housing on the chamber
LID_TOP = 1440.0
KNOB = (M["knob"]["x"], FACE + M["chamber_bot_above_face"] + M["knob"]["above_underside"])   # (-180, 1405)
LATCH = dict(x=-146.0, foot=1105.0, top=1255.0, keeper=1312.0)    # the draw latch on the furnace's right flat
DOOR = dict(x=-403.0, z0=715.0, z1=1055.0, knobs=(975.0, 780.0))  # the side door (left face) and its two knobs
TOWER_C, TOWER_L, TOWER_W, TOWER_ANG = (-535.0, 680.0), 330.0, 90.0, 45.0   # the model's box; rises to the door


def rot_rect(c, L, W, ang_deg):
    a = math.radians(ang_deg)
    u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    pts = []
    for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        pts.append((c[0] + s * L / 2 * u[0] + t * W / 2 * v[0], c[1] + s * L / 2 * u[1] + t * W / 2 * v[1]))
    return pts


def tower_end():
    """The tower's outer end, away from the door (its axis rises toward the door at TOWER_ANG)."""
    a = math.radians(TOWER_ANG)
    return (TOWER_C[0] - TOWER_L / 2 * math.cos(a), TOWER_C[1] - TOWER_L / 2 * math.sin(a))


def machine_front(ax, fade=(), hl=()):
    """The atomizer from the front, schematic. fade: parts drawn pale; hl: parts outlined in red."""
    def alpha(k):
        return 0.35 if k in fade else 1.0

    def ec(k):
        return RED if k in hl else "k"

    def lw(k):
        return 2.6 if k in hl else 0.9

    ax.add_patch(Rectangle((-1500, -40), 2200, 40, fc="#d9d4c7", ec="none", zorder=0))
    ax.plot([-1500, 700], [0, 0], color="k", lw=1.0, zorder=1)
    # the blue cabinet behind, the chamber, the furnace and its lid
    ax.add_patch(Rectangle((-403, M["cabinet_bot"]), 745, 1460, fc="#dbe8f7", ec="#7a8ea8", lw=0.6, zorder=1,
                           alpha=0.8))
    ax.text(262, 1500, "blue cabinet\n(behind)", ha="center", fontsize=9.5, color="#4a6283", zorder=2)
    ax.add_patch(Rectangle((CH["x0"], UNDER), CH["x1"] - CH["x0"], CH["top"] - UNDER, fc="#e9ecef", ec=ec("chamber"),
                           lw=lw("chamber"), zorder=3, alpha=alpha("chamber")))
    ax.text(-110, 880, "atomization chamber", ha="center", fontsize=11, color="#333", zorder=4)
    ax.add_patch(Rectangle((FUR["x0"], CH["top"]), FUR["x1"] - FUR["x0"], FUR["top"] - CH["top"], fc="#cfd3d8",
                           ec="k", lw=0.9, zorder=3, alpha=alpha("furnace")))
    ax.text((FUR["x0"] + FUR["x1"]) / 2, 1180, "furnace", ha="center", fontsize=10.5, zorder=4)
    lid = [(FUR["x0"] - 6, FUR["top"]), (FUR["x1"] + 6, FUR["top"]), (FUR["x1"] - 30, LID_TOP),
           (FUR["x0"] + 30, LID_TOP)]
    ax.add_patch(Polygon(lid, closed=True, fc="#bfc4ca", ec="k", lw=0.9, zorder=3, alpha=alpha("furnace")))
    ax.text((FUR["x0"] + FUR["x1"]) / 2, 1360, "lid", ha="center", fontsize=10.5, zorder=4)
    # the knob: a black ball on a stalk
    ax.plot([KNOB[0], KNOB[0]], [KNOB[1] - 45, KNOB[1]], color="k", lw=2.0, zorder=5, alpha=alpha("knob"))
    ax.add_patch(Circle(KNOB, 14, fc="k", ec="k", zorder=6, alpha=alpha("knob")))
    # the draw latch on the furnace's right side: foot, lever, loop up to the keeper on the lid
    lx = LATCH["x"]
    ax.add_patch(Rectangle((lx - 6, LATCH["foot"] - 18), 18, 22, fc="0.45", ec="k", lw=0.6, zorder=6,
                           alpha=alpha("latch")))
    ax.add_patch(Rectangle((lx, LATCH["foot"]), 10, LATCH["top"] - LATCH["foot"], fc="#9aa3ad", ec=ec("latch"),
                           lw=lw("latch"), zorder=7, alpha=alpha("latch")))
    ax.plot([lx + 5, lx - 2, lx - 2], [LATCH["top"] - 20, LATCH["keeper"], LATCH["keeper"] + 6], color="k", lw=1.2,
            zorder=7, alpha=alpha("latch"))
    ax.add_patch(Rectangle((lx - 14, LATCH["keeper"]), 14, 18, fc="0.6", ec="k", lw=0.6, zorder=6,
                           alpha=alpha("latch")))
    # the side door on the left face (seen edge-on), its two black T knobs on the front edge
    ax.add_patch(Rectangle((DOOR["x"] - 22, DOOR["z0"]), 22, DOOR["z1"] - DOOR["z0"], fc="#d7bde2", ec=ec("door"),
                           lw=lw("door"), zorder=5, alpha=alpha("door")))
    for z in DOOR["knobs"]:
        ax.plot([DOOR["x"] - 22, DOOR["x"] - 58], [z, z], color="k", lw=2.0, zorder=8, alpha=alpha("door"))
        ax.plot([DOOR["x"] - 58, DOOR["x"] - 58], [z - 16, z + 16], color="k", lw=4.0, zorder=8,
                alpha=alpha("door"))
    # the ultrasonic tower on the door, and its cable down to a low loop and away to the generator
    ax.add_patch(Polygon(rot_rect(TOWER_C, TOWER_L, TOWER_W, TOWER_ANG), closed=True, fc="#c9b3d6",
                         ec=ec("tower"), lw=lw("tower"), zorder=6, alpha=alpha("tower")))
    te = tower_end()
    low = M["tower_cable_low"]                     # the cable leaves the outer end's top, sags to 620, goes away
    cab = [(te[0] - 12, te[1] + 30), (te[0] - 60, te[1] + 95), (te[0] - 140, low + 25), (te[0] - 230, low),
           (te[0] - 330, low + 20), (te[0] - 450, low + 80), (te[0] - 600, low + 150)]
    xs, ys = zip(*cab)
    ax.plot(xs, ys, color="#333" if "cable" not in hl else RED, lw=3.0 if "cable" in hl else 2.2, zorder=6,
            alpha=alpha("tower"), solid_capstyle="round")
    # the cone, its handles under the chamber, the cup and its clamp
    cone = [(-37.5, FACE), (37.5, FACE), (37.5, FACE + 10), (27.6, FACE + 12), (27.6, FACE + 52), (105, UNDER),
            (-105, UNDER), (-27.6, FACE + 52), (-27.6, FACE + 12), (-37.5, FACE + 10)]
    ax.add_patch(Polygon(cone, closed=True, fc="#c8ccd2", ec=ec("cone"), lw=lw("cone"), zorder=4,
                         alpha=alpha("cone")))
    hx = M["underside_w"] / 2
    for s in (-1, 1):
        ax.add_patch(Rectangle((s * hx - 9, UNDER - M["handles_drop"]), 18, M["handles_drop"], fc="0.35",
                               ec=ec("handles"), lw=lw("handles"), zorder=5, alpha=alpha("handles")))
    ax.add_patch(Rectangle((-38, 23), 76, FACE - 23 - 12, fc="#e4e7ea", ec="k", lw=0.7, zorder=4, alpha=alpha("cup")))
    ax.add_patch(Rectangle((-46, FACE - 14), 92, 14, fc="#ecd9b0", ec=BRASS, lw=0.8, zorder=5, alpha=alpha("cup")))
    # the base rails and Mark A
    for xr in (M["rail_left_x"], M["rail_right_x"]):
        ax.add_patch(Rectangle((xr - 20, M["rail_bot"]), 40, M["rail_top"] - M["rail_bot"], fc="0.55", ec="k", lw=0.5,
                               zorder=4, alpha=0.8))
    ax.plot([0, 0], [0, 1500], color=GRAY, lw=0.7, ls=(0, (8, 4, 2, 4)), zorder=2)
    ax.plot([0], [0], marker="^", color=RED, ms=11, zorder=13)
    ax.text(18, -28, "Mark A", color=RED, fontsize=11, fontweight="bold", va="top", zorder=13)


# --------------------------------------------------------------------------------- 1. the centering ring
def _ring_meshes(kf, z_mid, cut=None, free=False):
    """The centering ring and its O-ring in the CAD frame (z up), as pyvista meshes. cut: "quarter" (x > 0, y < 0
    away, as the joint's section), "half" (y < 0 away) or None. free: the O-ring round (5.33), as off the joint."""
    import cadquery as cq
    import parts as PT
    import pyvista as pv
    tag_ = f"{kf.ring_id:.1f}_{z_mid:.1f}_{cut}"
    cutter = {"quarter": cq.Workplane("XY").box(400, 400, 400).val().translate((200, -200, 0)),
              "half": cq.Workplane("XY").box(400, 400, 400).val().translate((0, -200, 0))}.get(cut)

    def build(i):
        s = PT.kf_centring_ring(kf, z_mid)[i]
        return s.cut(cutter) if cutter is not None else s
    ring = S.cached(f"guide_ring_{tag_}", lambda: build(0))
    if not free:
        return ring, S.cached(f"guide_oring_{tag_}", lambda: build(1))
    a = kf.oring_cs / 2
    oring = pv.ParametricTorus(ringradius=kf.ring_od / 2 + a, crosssectionradius=a, u_res=120, v_res=40)
    oring = oring.translate((0, 0, z_mid)).triangulate()
    if cut == "half":
        oring = oring.clip(normal=(0, -1, 0), origin=(0, 0.0, 0), invert=True)
    return ring, oring


def centering_ring_guide():
    import dataclasses
    import numpy as np
    kf = S.P.JOINT
    ZM = S.DZ
    R_, K_, O_, G_ = S.RED_H, S.INK, S.ORANGE_H, S.GREEN_H
    parts = S.machine(cup=True)
    for p in parts:
        if p.key == "ring":
            p.meta = dict(p.meta, hi_color=S.HI)
    hide = ("walls", "wall_base", "walkway", "walkway_line", "tape670", "markA_line")
    # 1. where it is: the whole machine, the ring solid inside the see-through joint
    v1 = S.render(parts, ((-520, -1750, 1300), (-90, 40, 560), (0, 0, 1)), highlight=("ring",),
                  solid=("floor", "mat", "markA", "rails", "feet"), hide=hide,
                  ghost=dict(stock_cup=0.20, stock_flange=0.18, cone=0.3, cone_flange=0.2, side_port=0.4,
                             couplings=0.35, hoses=0.35, kf_clamp=0.15, oring=0.3, cabinet=0.12, chamber=0.16),
                  size=(900, 1340), view_angle=44)

    # 2 and 3. the joint cut open: the cone's flange, the ring and O-ring, the cup's flange and the clamp
    def joint(ring_kf, name):
        ring, oring = _ring_meshes(ring_kf, 0.0, cut="quarter")
        clamp = [m for n, m, c in S.joint_parts(section=True) if n == "KF clamp"][0]
        cup = S.stock_parts(section=True)[0][1]
        return [S.Part("cone_flange", "cone's flange", S.cone_flange_section(), S.STEEL),
                S.Part("stock_flange", "cup's flange", cup, S.STEEL),
                S.Part("kf_clamp", "KF clamp", clamp, S.STEEL_DK),
                S.Part("ring", name, S.up(ring), S.HI),
                S.Part("oring", "O-ring", S.up(oring), S.FKM)]
    std = joint(kf, "centering ring")
    red = joint(dataclasses.replace(kf, ring_id=44.0), "reduced-bore ring")
    cam_j = ((240.0, -262.0, ZM + 118.0), (6.0, -6.0, ZM + 13.0), (0, 0, 1))
    jkw = dict(highlight=("ring",), solid=("cone_flange", "stock_flange", "oring"), ghost=dict(kf_clamp=0.32),
               size=(1000, 760), view_angle=17)
    v2 = S.render(std, cam_j, **jkw)
    v3 = S.render(red, cam_j, **jkw)

    # 4. the bore: the ring alone on a bench, cut in half, the small top jaws spread inside it
    zr = kf.ring_thk / 2 + kf.recess_depth                     # the ring's mid-height when it lies flat
    bench = S.box(-75, 75, -55, 60, -5, 0)
    ring_h, oring_h = _ring_meshes(kf, zr, cut="half", free=True)
    rb = kf.ring_id / 2
    cal_b = S.calipers((-rb, 0.0, zr), (rb, 0.0, zr), side=(0, -1, 0), up_=(0, 0, -1), outside=False, scale=0.55)
    dim_b, mid_b = S.dim((-rb, -0.5, zr - 2.6), (rb, -0.5, zr - 2.6), (0, 0, 0), r=0.32)
    rp = [S.Part("bench", "bench", bench, (0.86, 0.85, 0.82), meta=dict(flat=True)),
          S.Part("ring", "centering ring", ring_h, S.HI), S.Part("oring", "O-ring", oring_h, S.FKM)]
    cam_b = ((20.0, -215.0, 52.0), (8.0, 4.0, 9.0), (0, 0, 1))
    v4 = S.render(rp, cam_b, highlight=("ring",), solid=("bench", "oring"),
                  extras=S.cal_extras(cal_b) + [(dim_b, S.DIM_RED, 1.0)], size=(1000, 760), view_angle=24)

    # 5. across the O-ring: the whole ring, the big jaws closed on the O-ring at its widest; and its thickness
    ring_w, oring_w = _ring_meshes(kf, zr, cut=None, free=True)
    ro = kf.ring_od / 2 + kf.oring_cs
    cal_o = S.calipers((-ro, 0.0, zr), (ro, 0.0, zr), side=(0, 0, 1), up_=(0, -1, 0), scale=0.55,
                       jaw=0.55 * 40.0 + 14.0)
    dim_o, mid_o = S.dim((-ro, 0.0, zr), (ro, 0.0, zr), (0, 0, 9.0), r=0.35)
    rt0, rt1 = kf.ring_od / 2, ro
    dim_t, mid_t = S.dim(S.polar(rt0, -42, zr + kf.oring_cs / 2 + 0.3),
                         S.polar(rt1, -42, zr + kf.oring_cs / 2 + 0.3), (0, 0, 5.0), r=0.35)
    rw = [S.Part("bench", "bench", bench, (0.86, 0.85, 0.82), meta=dict(flat=True)),
          S.Part("ring", "centering ring", ring_w, S.STEEL_DK), S.Part("oring", "O-ring", oring_w, S.HI)]
    cam_o = ((40.0, -225.0, 185.0), (14.0, -12.0, 4.0), (0, 0, 1))
    v5 = S.render(rw, cam_o, highlight=("oring",), solid=("bench", "ring"),
                  extras=S.cal_extras(cal_o) + [(dim_o, S.DIM_RED, 1.0), (dim_t, S.DIM_RED, 1.0)],
                  size=(1000, 760), view_angle=24)

    fig = S.guide_figure("The centering ring: item 4 (item 7 on the Dec 24 sheet)",
                         "The metal ring, with an O-ring around it, between the cone's flange and the cup's flange, "
                         "inside the KF clamp. It seals the cup to the cone, and shows only when the cup is off: "
                         "measure it the next time Gage takes the cup off (about 6 kg, hanging on the clamp). Don't "
                         "take the cup off just for this.")
    r1 = [0.012, 0.045, 0.255, 0.80]
    r2, r3 = [0.278, 0.475, 0.245, 0.37], [0.532, 0.475, 0.245, 0.37]
    r4, r5 = [0.278, 0.045, 0.245, 0.37], [0.532, 0.045, 0.245, 0.37]
    S.panel_title(fig, r1, "1", "Where it is")
    S.panel_title(fig, r2, "2", "Inside the joint, cut open")
    S.panel_title(fig, r3, "3", "A reduced bore, if under 48.9")
    S.panel_title(fig, r4, "4", "Bore (cup off, ring out)")
    S.panel_title(fig, r5, "5", "Across the O-ring")
    axs = [fig.add_axes(r) for r in (r1, r2, r3, r4, r5)]
    S.show(axs[0], v1, crop=(120, 60, 900, 1340))
    for ax, v in zip(axs[1:], (v2, v3, v4, v5)):
        S.show(ax, v)
    a1, a2, a3, a4, a5 = axs
    S.ring_mark(a1, v1, (0, 0, ZM), r_px=34)
    S.callout(a1, v1, S.polar(40, -40, ZM), "the centering ring:\ninside the KF joint", (10, 1175), color=O_,
              fs=12.5, weight="bold")
    S.callout(a1, v1, (0, -60, ZM + 110), "the cone", (10, 600), color=K_, fs=11)
    S.callout(a1, v1, S.polar(60, -30, ZM - 150), "the cup", (600, 1090), color=K_, fs=11)
    S.callout(a1, v1, (0, 0, 2), "Mark A", (560, 1240), color=R_, fs=11)
    # 2
    S.callout(a2, v2, (25.4, 0.0, ZM + 1.0), "centering ring\n(the metal ring)", (20, 360), color=O_, fs=12,
              weight="bold")
    S.callout(a2, v2, (kf.ring_od / 2 + 3.0, 0.0, ZM), "O-ring", (760, 400), color=K_, fs=11.5)
    S.callout(a2, v2, (34.0, 0.0, ZM + 8.0), "cone's flange", (700, 120), color=K_, fs=11)
    S.callout(a2, v2, (34.0, 0.0, ZM - 8.0), "cup's flange", (720, 640), color=K_, fs=11)
    S.callout(a2, v2, S.polar(44.0, -90, ZM), "KF clamp (cut)", (60, 660), color=K_, fs=11)
    S.callout(a2, v2, (-10.0, 10.0, ZM + 30.0), "the bore: powder\nfalls through here", (40, 90), color=K_, fs=11)
    # 3
    S.callout(a3, v3, (22.0, 0.0, ZM + 4.0), "a ledge: the ring sticks\ninto the bore, and\nshot sits on it",
              (20, 110), color=R_, fs=11.5, weight="bold")
    S.callout(a3, v3, (25.4, 0.0, ZM - 1.0), "reduced-bore ring", (20, 560), color=O_, fs=11.5)
    # 4
    S.callout(a4, v4, mid_b, "bore: the small top jaws\nspread across the hole", (20, 80), color=R_, fs=11.5,
              weight="bold")
    S.callout(a4, v4, (-rb, 0.0, zr + 2.0), "jaw on the bore's wall", (20, 650), color=K_, fs=11)
    S.callout(a4, v4, (rb, 0.0, zr + 2.0), "and on the far wall", (985, 690), color=K_, fs=11, ha="right")
    S.callout(a4, v4, (kf.ring_od / 2 + 2.6, 0.0, zr + 1.0), "ring cut in half\nto show the jaws", (720, 470),
              color=K_, fs=10.5, tcolor=S.MUTED)
    # 5
    S.callout(a5, v5, mid_o, "across the O-ring:\nthe big jaws, at its widest", (20, 80), color=R_, fs=11.5,
              weight="bold")
    S.callout(a5, v5, mid_t, "O-ring thickness", (700, 150), color=R_, fs=11)
    S.callout(a5, v5, S.polar(kf.ring_od / 2 - 1.0, 240, zr + 3.5), "the metal ring", (20, 680), color=K_, fs=11)
    S.write_box(fig, [0.785, 0.045, 0.203, 0.80], [
        ("Calipers, to 0.1 mm.", {}),
        ("", {}),
        ("4a  Bore  ________ mm", dict(bold=True, size=12.5, color=R_)),
        ("Small top jaws across the hole. Rock them a little and keep the largest reading.", {}),
        ("4b  O-ring across  ______ mm", dict(bold=True, size=12.5, color=R_)),
        ("Big jaws, at its widest (KF-50: about 64).", {}),
        ("4c  O-ring thick  ______ mm", dict(bold=True, size=12.5, color=R_)),
        ("Without squeezing it (about 5.3).", {}),
        ("4d  Stamp  ________", dict(bold=True, size=12.5, color=R_)),
        ("On the metal ring, or \"none\". A second metal ring outside the O-ring? yes / no", {}),
        ("", {}),
        ("49.4 to 50.0: a standard ring.", dict(color=G_, bold=True)),
        ("Under 48.9: a reduced bore (panel 3). The parts list then buys a standard ring (catalog BOM line K8, "
         "$19). A photo suggested about 44.", dict(color=R_)),
        ("", {}),
        ("The ring stays on a flange or drops out when the cup comes off: catch it, and put it back the same way "
         "up. Film each reading with the calipers on it.", dict(color=S.MUTED, size=10.8)),
    ])
    S.footer(fig, "robot/visit2_guides.py with robot/scene3d.py. KF-50 sizes: params.py (Lesker, McMaster, A&N "
                  "drawings); the cone's flange and bore (48.88) by calipers, 2026-12-04 (cad/parts.py). The reduced "
                  "bore (44) is the photo's estimate, drawn only to show the ledge. The rest of the machine: "
                  "see-through, mostly estimated. Why it matters: robot/catalog/README.md, the step at the KF joint.")
    for v in (v1, v2, v3, v4, v5):
        S.close(v)
    S.save_guide(fig, "centering_ring_guide.png")


# ------------------------------------------------------------------------------- 2. the ultrasonic tower
def tower_plan(ax):
    """From above: the chamber, the side door and its swing, the tower, the cable; the readings from Mark A."""
    setup(ax, (-1450, 420), (-560, 560))
    wy = M["walkway_y"]
    ax.add_patch(Rectangle((-1450, -560), 1870, wy + 560, fc="#fdf2f0", ec="#eab3ab", lw=0, hatch="//", zorder=0))
    ax.plot([-1450, 420], [wy, wy], color=RED, lw=1.4, zorder=2)
    ax.text(-1430, wy - 20, "walkway (400 mm in front of A)", color=RED, fontsize=10, va="top")
    # chamber: flat front at y -120, round right end
    ch = [(-403, -120), (62, -120)] + [(62 + 120 * math.sin(math.radians(a)), -120 * math.cos(math.radians(a)))
                                       for a in range(0, 181, 15)] + [(-403, 120)]
    ax.add_patch(Polygon(ch, closed=True, fc="#e9ecef", ec="k", lw=0.9, zorder=2))
    ax.text(-120, 30, "chamber\n(from above)", ha="center", fontsize=10.5, zorder=3)
    # the side door: hinged at its back edge, swings ~300 (measured)
    hinge = (-403.0, 128.0)
    ax.plot([-403, -403], [-172, 128], color=PURPLE, lw=4.0, zorder=4)
    ax.add_patch(Arc(hinge, 600, 600, theta1=180, theta2=270, color=PURPLE, lw=1.2, ls="--", zorder=4))
    ax.text(-560, -250, "the door swings\nopen ~300 mm\n(measured)", color=PURPLE, fontsize=10, ha="center")
    ax.plot([hinge[0]], [hinge[1]], marker="o", color=PURPLE, ms=6, zorder=5)
    ax.text(hinge[0] + 14, hinge[1] + 14, "hinge (back edge)", color=PURPLE, fontsize=9.5, zorder=5)
    # the tower on the door, and the cable
    ax.add_patch(Rectangle((-666, -60), 263, 120, fc="#c9b3d6", ec=RED, lw=2.4, zorder=6))
    ax.text(-534, 0, "ultrasonic\ntower", ha="center", va="center", fontsize=10.5, zorder=7)
    ax.plot([-666, -760, -880, -1000, -1180, -1380], [0, -30, -20, 60, 180, 260], color="#333", lw=2.4, zorder=5)
    ax.text(-1380, 300, "cable and air hose:\nto the generator (where?)", fontsize=10, ha="left", zorder=6)
    # the readings
    ax.plot([0], [0], marker="^", color=RED, ms=11, zorder=12)
    ax.text(16, -30, "A", color=RED, fontsize=12, fontweight="bold", va="top", zorder=12)
    arrow(ax, (0, -330), (-666, -330))
    tag(ax, (-333, -330), "1  left of A")
    ax.plot([-666, -666], [-330, -60], color=RED, lw=0.8, ls=":", zorder=11)
    ax.plot([0, 0], [-330, 0], color=RED, lw=0.8, ls=":", zorder=11)
    arrow(ax, (-700, 0), (-700, -60), color=BLUE, lw=1.4, ms=10)
    ax.plot([-700, 0], [0, 0], color=BLUE, lw=0.8, ls=":", zorder=11)
    tag(ax, (-930, -60), "1  forward or back", color=BLUE, fs=11)
    ax.text(0.5, -0.02, "from above (the operator at the bottom): the tower's place is estimated",
            transform=ax.transAxes, ha="center", va="top", fontsize=10.5, color=GRAY)


def tower_front(ax):
    setup(ax, (-1300, 420), (-80, 1560))
    machine_front(ax, fade=("furnace", "knob", "latch", "handles"), hl=("tower", "cable"))
    te = tower_end()
    lowest = min(p[1] for p in rot_rect(TOWER_C, TOWER_L, TOWER_W, TOWER_ANG))
    arrow(ax, (-1000, 0), (-1000, M["tower_cable_low"]), color=GREEN)
    tag(ax, (-1000, 300), "3  620 (done)", color=GREEN, fs=11)
    ax.plot([-1000, te[0] - 230], [M["tower_cable_low"]] * 2, color=GREEN, lw=0.8, ls=":", zorder=11)
    xl = min(p[0] for p in rot_rect(TOWER_C, TOWER_L, TOWER_W, TOWER_ANG))
    arrow(ax, (-720, 0), (-720, lowest))
    ax.plot([-720, xl + 30], [lowest] * 2, color=RED, lw=0.8, ls=":", zorder=11)
    tag(ax, (-720, 200), "2  lowest point", fs=11)
    ax.text(te[0] + 20, te[1] + 330, "ultrasonic tower,\non the side door", ha="right", fontsize=11,
            color=PURPLE, fontweight="bold", zorder=13)
    ax.text(te[0] - 600, M["tower_cable_low"] + 190, "its cable", fontsize=10.5, color=RED, zorder=13)
    ax.text(0.5, -0.02, "from the front: shapes and angles schematic", transform=ax.transAxes, ha="center",
            va="top", fontsize=10.5, color=GRAY)


def tower_guide():
    fig = plt.figure(figsize=(16, 10.6))
    header(fig, "The ultrasonic tower and its cable: item 14 on the current sheet, item 13 on the Dec 24 one",
           "The ultrasonic tower is the unit that shakes the atomizing plate. It's a metal housing with the "
           "transducer, booster and sonotrode inside, mounted on the chamber's side door (the door on the left, "
           "hinged at the back). A thick cable, and an air hose, run from it to the ultrasonic generator. The shapes "
           "below are schematic, drawn from the training videos.")
    a1 = fig.add_axes([0.0, 0.08, 0.36, 0.78])
    tower_front(a1)
    a2 = fig.add_axes([0.355, 0.40, 0.38, 0.46])
    tower_plan(a2)
    tx = fig.add_axes([0.745, 0.08, 0.245, 0.78])
    box(tx, (0, 0), 1, 1)
    text_block(tx, [
        ("Write down (tape, mm)", dict(fontsize=14.5, fontweight="bold")),
        ("", {}),
        ("1. The tower's outer end (the part farthest from the door): how far left of Mark A, how far in front of "
         "it (-) or behind it (+), and how high.", dict(width=34, color=RED)),
        ("", {}),
        ("2. The tower's lowest point above the floor.", dict(width=34, color=RED)),
        ("", {}),
        ("3. The cable's lowest point: 620 (you have it). Also how far left of Mark A it hangs there, and where the "
         "cable and the air hose go: to which box, on which side.", dict(width=34, color=GREEN)),
        ("", {}),
        ("4. Photos from the front and from the left, with the tape in view.", dict(width=34)),
        ("", {}),
        ("Why now", dict(fontsize=13, fontweight="bold")),
        ("The walkway rules out the front, so the arm will probably stand on the atomizer's left, by the door, "
         "the tower and its cable. These say how much room they take.", dict(width=34, color="#333")),
        ("", {}),
        ("Don't touch the tower or pull on the cable. The transducer is very expensive: one slip costs $5-10k. Hold "
         "the tape clear of it.", dict(width=34, color=RED)),
    ], dy=0.034)
    ex = fig.add_axes([0.37, 0.08, 0.36, 0.28])
    text_block(ex, [
        ("What isn't the tower", dict(fontsize=13, fontweight="bold")),
        ("The furnace on top, the door's two black knobs, the cone's handles under the chamber and the control "
         "panel aren't. If you can't find it, photograph the chamber's left side and post that.", dict(width=58,
                                                                                                        color="#333")),
    ], dy=0.11)
    footer(fig, "robot/visit2_guides.py. Measured Dec 29: the KF face, the chamber's underside, the rails, the "
                "door's swing, the cable's low point. Estimated: the chamber's sides, the door's place, the tower.")
    save(fig, "ultrasonic_tower_guide.png")


# --------------------------------------------------------------------------------- 3. a spare chamber port
def port_plug(ax):
    setup(ax, (-60, 60), (-55, 50))
    ax.add_patch(Rectangle((-58, -50), 116, 30, fc="#e9ecef", ec="k", lw=0.8, zorder=1))
    ax.text(0, -44, "chamber wall or a fitting", ha="center", fontsize=9.5, color="#555")
    ax.add_patch(Rectangle((-22, -20), 44, 12, fc=STEEL, ec="k", lw=0.8, zorder=2))
    hexa = [(-18, -8), (18, -8), (18, 14), (-18, 14)]
    ax.add_patch(Polygon(hexa, closed=True, fc=STEEL_DK, ec="k", lw=0.9, zorder=3))
    for x in (-6, 6):
        ax.plot([x, x], [-8, 14], color="k", lw=0.6, zorder=4)
    arrow(ax, (-18, 24), (18, 24))
    ax.text(0, 28, "hex across the flats", ha="center", va="bottom", fontsize=11, color=RED, fontweight="bold")
    ax.set_title("a pipe plug (hex head)", fontsize=12.5)


def port_kf(ax):
    setup(ax, (-60, 60), (-55, 50))
    ax.add_patch(Rectangle((-58, -50), 116, 22, fc="#e9ecef", ec="k", lw=0.8, zorder=1))
    ax.add_patch(Rectangle((-9, -28), 18, 18, fc=STEEL, ec="k", lw=0.8, zorder=2))
    ax.add_patch(Polygon([(-20, -10), (20, -10), (20, -6), (-20, -6)], closed=True, fc=STEEL, ec="k", lw=0.8,
                         zorder=3))
    ax.add_patch(Polygon([(-20, -4), (20, -4), (20, 2), (-20, 2)], closed=True, fc=STEEL_DK, ec="k", lw=0.8,
                         zorder=3))
    ax.add_patch(Polygon([(-24, -12), (-20, -12), (-20, 4), (-24, 4)], closed=True, fc="#e6c98f", ec=BRASS, lw=0.8,
                         zorder=4))
    ax.add_patch(Polygon([(24, -12), (20, -12), (20, 4), (24, 4)], closed=True, fc="#e6c98f", ec=BRASS, lw=0.8,
                         zorder=4))
    ax.plot([24, 34], [-4, -4], color="k", lw=2.0, zorder=4)
    arrow(ax, (-20, 14), (20, 14))
    ax.text(0, 18, "flange OD", ha="center", va="bottom", fontsize=11, color=RED, fontweight="bold")
    ax.text(0, -40, "flange OD 30: KF-16, 40: KF-25, 55: KF-40", ha="center", fontsize=9.5, color="#333")
    ax.set_title("a small KF port with a blank and clamp", fontsize=12.5)


def port_tee(ax):
    setup(ax, (-60, 60), (-55, 50))
    ax.add_patch(Rectangle((-58, -16), 116, 14, fc=STEEL, ec="k", lw=0.8, zorder=2))
    ax.add_patch(Rectangle((-7, -2), 14, 22, fc=STEEL, ec="k", lw=0.8, zorder=2))
    ax.add_patch(Rectangle((-11, 18), 22, 12, fc=STEEL_DK, ec="k", lw=0.8, zorder=3))
    ax.text(0, -30, "tube (vent line or gas line)", ha="center", fontsize=9.5, color="#555")
    arrow(ax, (-7, 38), (7, 38), color=RED)
    ax.text(0, 42, "the branch's OD", ha="center", va="bottom", fontsize=11, color=RED, fontweight="bold")
    ax.set_title("a capped branch on a line", fontsize=12.5)


def port_guide():
    fig = plt.figure(figsize=(16, 9.6))
    header(fig, "A free chamber port for a pressure switch: item 15 (for the robot only)",
           "Before the robot opens the cup, it has to know the chamber is vented, at room pressure. A small pressure "
           "switch on the chamber would tell it, and the switch needs a spare port: an opening into the chamber, or "
           "into its vent line, that is closed off and not used for anything. These are the usual kinds. Look only.")
    for i, fn in enumerate((port_plug, port_kf, port_tee)):
        fn(fig.add_axes([0.02 + i * 0.25, 0.40, 0.23, 0.42]))
    tx = fig.add_axes([0.77, 0.08, 0.22, 0.76])
    box(tx, (0, 0), 1, 1)
    text_block(tx, [
        ("Write down", dict(fontsize=14.5, fontweight="bold")),
        ("", {}),
        ("For each one you find:", dict(width=30)),
        ("1. where it is (a photo with the tape in it),", dict(width=30, color=RED)),
        ("2. which kind it is (one of the three),", dict(width=30, color=RED)),
        ("3. its size: the hex across the flats, the flange's OD, or the branch's OD, with calipers.",
         dict(width=30, color=RED)),
        ("", {}),
        ("I'll work out the thread or flange from those.", dict(width=30, color="#333")),
        ("", {}),
        ("If you find none, write \"none\": the switch can go on a tee in the vent line instead.",
         dict(width=30, color="#333")),
    ], dy=0.036)
    lw_ = fig.add_axes([0.02, 0.06, 0.73, 0.30])
    text_block(lw_, [
        ("Where to look", dict(fontsize=13.5, fontweight="bold")),
        ("The chamber's sides, back and top. Where the argon, vacuum and vent lines join the chamber. Along the vent "
         "line, from the chamber's vent valve outward. A gauge's tee that has a spare, capped branch.",
         dict(width=110)),
        ("", {}),
        ("Not a spare port", dict(fontsize=13.5, fontweight="bold")),
        ("Anything with a pipe, wire, gauge or valve already on it. The viewports, the door's seal, the lid's seal.",
         dict(width=110)),
        ("", {}),
        ("Don't loosen, open or take off anything, and only look while the atomizer is idle.",
         dict(width=110, color=RED)),
    ], dy=0.105)
    footer(fig, "robot/visit2_guides.py. Why: the vented-chamber interlock, catalog BOM line KR1 (robot only; by hand "
                "the cup doesn't need it). Hex sizes vary by maker, so send the reading rather than look it up.")
    save(fig, "chamber_port_guide.png")


# --------------------------------------------------------------------------------------------- 4. ground
def ground_symbol(ax, x, y, s=1.0, color="k"):
    ax.plot([x, x], [y, y - 10 * s], color=color, lw=1.6, zorder=6)
    for i, w in enumerate((10, 6.5, 3)):
        ax.plot([x - w * s, x + w * s], [y - (10 + 3.5 * i) * s] * 2, color=color, lw=1.6, zorder=6)


def gy_wire(ax, pts, lw=4.0):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color="#2e7d32", lw=lw, solid_capstyle="round", zorder=4)
    ax.plot(xs, ys, color="#f4d03f", lw=lw, ls=(0, (2, 2)), zorder=5)


def ground_kinds(ax):
    setup(ax, (0, 300), (0, 110))
    # 1: the atomizer's bonding point: a stud on the frame with a green-and-yellow wire and the ground symbol
    ax.add_patch(Rectangle((10, 20), 80, 70, fc="#c8ccd2", ec="k", lw=0.8, zorder=1))
    ax.text(50, 84, "the atomizer's frame", ha="center", fontsize=9.5, color="#444", va="top")
    ax.add_patch(Circle((50, 50), 6, fc="#b7950b", ec="k", lw=0.8, zorder=6))
    gy_wire(ax, [(50, 50), (62, 40), (75, 22), (80, 5)])
    ground_symbol(ax, 30, 62, 0.8)
    ax.text(50, 12, "1. a stud with a green-and-\nyellow wire, often with this\nsymbol beside it", ha="center",
            fontsize=10, va="top")
    # 2: a copper ground bar
    ax.add_patch(Rectangle((112, 52), 76, 12, fc="#d68910", ec="k", lw=0.8, zorder=2))
    for i, x in enumerate(range(120, 186, 12)):
        ax.add_patch(Circle((x, 58), 2.6, fc="#7b7d7d", ec="k", lw=0.5, zorder=3))
        if i % 2 == 0:
            gy_wire(ax, [(x, 58), (x, 40), (x + 4, 26)], lw=3.0)
    ax.text(150, 12, "2. a copper ground bar with\nseveral green wires (on a wall;\ndon't open panels)",
            ha="center", fontsize=10, va="top")
    # 3: a clamp on a metal pipe or conduit
    ax.add_patch(Rectangle((236, 18), 18, 80, fc="#b2babb", ec="k", lw=0.8, zorder=2))
    ax.add_patch(Rectangle((230, 54), 30, 10, fc="#b7950b", ec="k", lw=0.8, zorder=3))
    gy_wire(ax, [(260, 59), (276, 50), (284, 30)])
    ax.text(252, 12, "3. a ground clamp on a\nmetal pipe or conduit", ha="center", fontsize=10, va="top")


def ground_meter(ax):
    setup(ax, (0, 300), (0, 130))
    ax.add_patch(Rectangle((10, 10), 110, 90, fc="#c8ccd2", ec="k", lw=0.8, zorder=1))
    ax.text(65, 92, "the atomizer's frame", ha="center", fontsize=9.5, color="#444", va="top")
    ax.add_patch(Circle((80, 40), 7, fc="#7b7d7d", ec="k", lw=0.8, zorder=3))
    ax.text(80, 26, "a bare bolt head", ha="center", fontsize=9.5, va="top")
    ax.add_patch(Rectangle((205, 20), 70, 14, fc="#d68910", ec="k", lw=0.8, zorder=2))
    ax.text(240, 16, "the ground point", ha="center", fontsize=9.5, va="top")
    # the meter
    ax.add_patch(FancyBboxPatch((130, 64), 56, 56, boxstyle="round,pad=0,rounding_size=6", fc="#f1c40f", ec="k",
                                lw=0.9, zorder=4))
    ax.add_patch(Rectangle((138, 96), 40, 16, fc="#d5f5e3", ec="k", lw=0.6, zorder=5))
    ax.text(158, 104, "0.4 Ω", ha="center", va="center", fontsize=11, fontweight="bold", zorder=6)
    ax.text(158, 80, "Ω", ha="center", va="center", fontsize=14, zorder=6)
    ax.plot([150, 120, 86], [66, 55, 44], color="k", lw=1.6, zorder=6)
    ax.plot([166, 205, 230], [66, 50, 31], color=RED, lw=1.6, zorder=6)
    ax.add_patch(Polygon([(84, 42), (90, 46), (87, 49)], closed=True, fc="k", zorder=7))
    ax.add_patch(Polygon([(228, 29), (234, 33), (231, 36)], closed=True, fc=RED, zorder=7))


def ground_guide():
    fig = plt.figure(figsize=(16, 9.8))
    header(fig, "Ground: item F6",
           "With metal powder around, nothing metal should hold a static charge. The arm's pedestal, its pot stand "
           "and the support under the cup will each get a wire to ground. So we need to know where the nearest ground "
           "point is, and that the atomizer's frame is already connected to it.")
    a = fig.add_axes([0.01, 0.43, 0.60, 0.40])
    ground_kinds(a)
    a.set_title("What a ground point looks like", fontsize=14, fontweight="bold", loc="left")
    b = fig.add_axes([0.01, 0.06, 0.40, 0.33])
    ground_meter(b)
    st = fig.add_axes([0.41, 0.06, 0.22, 0.33])
    text_block(st, [
        ("Measuring it", dict(fontsize=13.5, fontweight="bold")),
        ("1. Atomizer off.", dict(width=34)),
        ("2. Meter on ohms (Ω), the lowest range.", dict(width=34)),
        ("3. Touch the probes together and write the reading (the leads, about 0.1-0.5).", dict(width=34)),
        ("4. One probe on the ground point's bare metal, the other on a bare, unpainted bolt of the frame. Write "
         "the reading.", dict(width=34)),
    ], dy=0.085)
    tx = fig.add_axes([0.65, 0.06, 0.34, 0.78])
    box(tx, (0, 0), 1, 1)
    text_block(tx, [
        ("Write down", dict(fontsize=14.5, fontweight="bold")),
        ("", {}),
        ("1. Where the nearest ground point is, and which kind (photo, with the tape showing its distance from "
         "Mark A).", dict(width=46, color=RED)),
        ("2. The probes touching: ___ Ω.", dict(width=46, color=RED)),
        ("3. Ground point to the frame: ___ Ω.", dict(width=46, color=RED)),
        ("", {}),
        ("Under 1 Ω means the frame is grounded. OL, or a big number, means it isn't connected, which is worth "
         "knowing too.", dict(width=46, color="#333")),
        ("", {}),
        ("If the atomizer has a stud like kind 1, that's its bonding point: note where it is, even if there's "
         "nothing else nearby.", dict(width=46, color="#333")),
        ("", {}),
        ("Probes only on bare metal you can see. Never into an outlet, and never inside an electrical panel.",
         dict(width=46, color=RED)),
    ], dy=0.042)
    footer(fig, "robot/visit2_guides.py. Why: robot/README.md, \"Grounding\" (static near reactive powder); the "
                "catalog cup's robot parts bond to the atomizer. Schematic drawings.")
    save(fig, "ground_guide.png")


# ---------------------------------------------------------------------------------------------- 5. latch
def latch_detail(ax):
    """The draw latch, side on, closed and open: a foot low on the housing, the lever on a pin through it, a wire
    loop from the lever's upper pivot over a keeper plate on the lid."""
    setup(ax, (-30, 150), (-20, 170))
    ax.add_patch(Rectangle((-30, -20), 40, 140, fc="#cfd3d8", ec="k", lw=0.8, zorder=1))
    ax.text(-10, 40, "furnace\nhousing", ha="center", fontsize=9.5, rotation=90, va="center")
    ax.add_patch(Polygon([(-30, 120), (10, 120), (2, 168), (-30, 168)], closed=True, fc="#bfc4ca", ec="k", lw=0.8,
                         zorder=1))
    ax.text(-12, 146, "lid", ha="center", fontsize=9.5)
    ax.add_patch(Rectangle((10, 124), 8, 12, fc="0.55", ec="k", lw=0.6, zorder=3))
    ax.text(22, 138, "keeper plate\non the lid", fontsize=9, va="bottom")
    ax.add_patch(Rectangle((10, 4), 12, 16, fc="0.45", ec="k", lw=0.6, zorder=3))
    ax.text(26, 6, "foot", fontsize=9)
    ax.add_patch(Rectangle((14, 12), 7, 100, fc="#9aa3ad", ec=RED, lw=2.4, zorder=4))
    ax.plot([17, 14, 13], [104, 126, 132], color="k", lw=1.4, zorder=5)
    ax.text(26, 70, "lever: closed,\nflat to the housing", fontsize=10, color=RED, fontweight="bold")
    # open
    a = math.radians(40)
    x1, y1 = 18 + 100 * math.sin(a), 12 + 100 * math.cos(a)
    ax.plot([18, x1], [12, y1], color="#9aa3ad", lw=6, alpha=0.6, zorder=2)
    ax.text(x1 + 4, y1 - 6, "open: it\nswings out", fontsize=9.5, color="#555")
    tag(ax, (17, 116), "grip: the top", fs=9.5)


def latch_guide():
    fig = plt.figure(figsize=(16, 10.6))
    header(fig, "Which latch: item F7",
           "F7's \"latch\" is the furnace lid's latch: the tall steel lever on the furnace's right side (the side "
           "toward the blue cabinet). It pulls the lid down and holds it shut, with a wire loop over a plate on the "
           "lid. It isn't the door's black knobs or the cone's handles. Schematic, drawn from the training videos.")
    ax = fig.add_axes([0.0, 0.06, 0.52, 0.81])
    setup(ax, (-900, 760), (-80, 1560))
    machine_front(ax, hl=("latch",))
    ax.annotate("THIS ONE: the lid's latch,\non the furnace's right side", (LATCH["x"] + 10, LATCH["top"] - 40),
                (60, 1290), fontsize=12, color=RED, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.4), va="center")
    ax.annotate("lid knob: done\n(1.4 m up)", KNOB, (-880, 1450), fontsize=10.5, color=GREEN,
                arrowprops=dict(arrowstyle="-", color=GREEN, lw=0.9), va="center")
    ax.annotate("not this: the side door's\ntwo black knobs (but please\nnote their heights too)",
                (DOOR["x"] - 58, DOOR["knobs"][0]), (-890, 1150), fontsize=10.5, color="#555",
                arrowprops=dict(arrowstyle="-", color="#555", lw=0.9), va="center")
    ax.annotate("not this: the cone's handles\n(item 11, done)", (M["underside_w"] / 2, UNDER - 50), (150, 300),
                fontsize=10.5, color="#555", arrowprops=dict(arrowstyle="-", color="#555", lw=0.9), va="center")
    ax.text(0.5, -0.01, "the atomizer from the front, schematic", transform=ax.transAxes, ha="center", va="top",
            fontsize=10.5, color=GRAY)
    d = fig.add_axes([0.515, 0.30, 0.18, 0.50])
    latch_detail(d)
    d.set_title("the latch, from the side", fontsize=12.5)
    tx = fig.add_axes([0.70, 0.06, 0.29, 0.80])
    box(tx, (0, 0), 1, 1)
    text_block(tx, [
        ("Write down (tape, mm)", dict(fontsize=14.5, fontweight="bold")),
        ("", {}),
        ("1. The latch lever's top, with the lid shut: how high above the floor, how far left (-) or right (+) of "
         "Mark A, and how far in front (-) or behind (+).", dict(width=38, color=RED)),
        ("2. Which way it swings open (to the front, the back or out to the side), and roughly how far.",
         dict(width=38, color=RED)),
        ("3. The side door's two black knobs: the height of each, and how far left of and in front of Mark A.",
         dict(width=38)),
        ("4. A photo of the latch from the front and one from the right.", dict(width=38)),
        ("", {}),
        ("Look, don't open it: the lid stays shut, as the sheet's first box says.", dict(width=38, color=RED)),
        ("", {}),
        ("Why", dict(fontsize=13, fontweight="bold")),
        ("The arm should later work the lid's knob, this latch and the door, as well as the cup. Their real places "
         "decide where its base can go, and the base now has to stay within 400 mm of Mark A.",
         dict(width=38, color="#333")),
    ], dy=0.040)
    footer(fig, "robot/visit2_guides.py. Measured Dec 29: the knob, the door's hinge and swing, the handles. The "
                "latch, door knobs and furnace: the training-video model (params_r.ROOM).")
    save(fig, "latch_guide.png")


GUIDES = dict(centering_ring=lambda: centering_ring_guide(), tower=lambda: tower_guide(),
              port=lambda: port_guide(), ground=lambda: ground_guide(), latch=lambda: latch_guide())


def main(names=None):
    for n in names or GUIDES:
        GUIDES[n]()


if __name__ == "__main__":
    main(sys.argv[1:])
