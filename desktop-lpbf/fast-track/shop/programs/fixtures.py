#!/usr/bin/env python3
"""The shop fixtures FX-1 and FX-2 (issue 486): models, drawings, the programs that make FX-1, and the ten-disc
program that uses it, each checked on a voxel model (mill4.py).

FX-1, the ten-pocket fixture plate (every-step video beat 2.0097). fab/gcode/MK-05_A drills and countersinks one
substrate disc's 3 x M2; the fab plan does them "ten at a time in a fixture plate with ten 39.85 pockets". FX-1 is a
1/2 in. 6061 plate, 260 x 120, with ten Ø39.85 +0.02/0 pockets 5.0 deep at a 50 mm pitch (5 x 2). The 6.0 mm discs
stand 1.0 proud. Under each disc's three holes is a Ø4.2 relief hole through the plate (the Ø2.4 drill exits 1.2
below the disc; a Ø6.4 relief would cut 0.38 into the pocket's wall), and in each pocket's center a Ø6.6 hole to push
the disc out from below. An M4 nylon-tip set screw from the plate's nearer long edge, 2.5 below the top, holds each
disc against the far side of its pocket, so the drill and the countersink can't turn it. Three programs make FX-1 on
the VF-4 or DM-1 (O41001 top, O41002 and O41003 the two edges), and O10506 runs MK-05_A ten times in it.

FX-2, the beam tube's slitting fixture (beat 2.0055), for rotary.py's O31011 and O31021. A 1 in. 6061 mandrel, 300
long, held 40 deep in the rotary's 3-jaw chuck with its tail on the tailstock's live center, with a 3 mm deep flat
along it. Two flanges per tube: the fixed flange at the chuck end and the clamp flange at the tailstock end. Each
flange has a pilot that fits the tube's bore (MK-10a's lower end: its Ø92 counterbore), a face 1 mm smaller than the
tube's outside, two 3 mm relief slots at the seams down to 4 mm inside the bore, and an M6 set screw onto the flat,
which keeps both flanges' slots in line. The tube is squeezed between them by hand; then a 1 in. two-piece shaft
collar is locked behind the clamp flange. Turn the pilots to the tube's measured bore, 0.05-0.1 under (drawn tube's
bore varies by more than that).

    /tmp/venv/bin/python desktop-lpbf/fast-track/shop/programs/fixtures.py
      -> fixtures/FX-1.step, FX-2.step, FX-1.png, FX-2.png; fixtures/O41001-3, O10506 programs (in haas/ for
         O10506); out/fixtures.json
"""
from __future__ import annotations

import json
import math
import pathlib
import re
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mill4 as M4  # noqa: E402
import haas_post as HP  # noqa: E402
import rotary as R  # noqa: E402

OUTD = HERE / "fixtures"
OUTJ = HERE / "out"
SPEC = R.SPEC
IN = 25.4

FX1 = dict(L=260.0, W=120.0, T=12.7, pocket_d=39.85, depth=5.0, pitch=50.0, x0=30.0, rows=(35.0, 85.0), ncol=5,
           relief_d=4.2, push_d=6.6, side="M4", side_below_top=2.5)
DISC = SPEC["MK-05"]
DISC_PTS = [tuple(p[:2]) for p in DISC["holes"][0]["pts"]]
DISC_R, DISC_T = 39.80 / 2, 6.0


def pockets():
    """pocket centers (plate frame: x along the length from the left end, y from the front edge, z up from the
    bottom face), row by row"""
    return [(FX1["x0"] + FX1["pitch"] * i, y) for y in FX1["rows"] for i in range(FX1["ncol"])]


# ----------------------------------------------------------------------------------------------------------------------
# models (cadquery)
# ----------------------------------------------------------------------------------------------------------------------
def fx1_solid():
    import cadquery as cq
    L, W, Tk = FX1["L"], FX1["W"], FX1["T"]
    s = cq.Workplane("XY").box(L, W, Tk, centered=False)
    for (x, y) in pockets():
        s = s.cut(cq.Workplane("XY").circle(FX1["pocket_d"] / 2).extrude(FX1["depth"] + 1).translate(
            (x, y, Tk - FX1["depth"])))
        s = s.cut(cq.Workplane("XY").circle(FX1["push_d"] / 2).extrude(Tk + 2).translate((x, y, -1)))
        for (dx, dy) in DISC_PTS:
            s = s.cut(cq.Workplane("XY").circle(FX1["relief_d"] / 2).extrude(Tk + 2).translate((x + dx, y + dy, -1)))
        # the M4 set screw's tap drill from the nearer long edge, through into the pocket
        zc = Tk - FX1["side_below_top"]
        if y < W / 2:
            c = cq.Workplane("XZ").circle(3.3 / 2).extrude(-(y - FX1["pocket_d"] / 2 + 1.0)).translate((x, 0, zc))
        else:
            c = cq.Workplane("XZ").circle(3.3 / 2).extrude(W - y - FX1["pocket_d"] / 2 + 1.0).translate((x, W, zc))
        s = s.cut(c)
    return s


def fx2_solids():
    """the mandrel and the four flanges (each flange: its own frame, the tube-side face at z 0, the pilot above it)"""
    import cadquery as cq
    md = R.FX2["mandrel_d"]
    out = {}
    m = cq.Workplane("XY").circle(md / 2).extrude(300.0)
    m = m.cut(cq.Workplane("XY").box(md, md, 220.0, centered=(True, False, False)).translate((0, md / 2 - 3.0, 60.0)))
    out["FX-2a mandrel"] = m
    for pid, tag in (("MK-10a", "b"), ("MK-10b", "d")):
        fd = R.flange_dims(pid)
        t = R.TUBE[pid]
        for kind, pil, letter in (("fixed", fd["pil_top"], tag), ("clamp", fd["pil_bot"], chr(ord(tag) + 1))):
            pl = R.FX2["pilot_l"] if (kind == "fixed" or not t["cb"]) else t["cb"][1] - 0.5
            f = cq.Workplane("XY").circle(fd["od"] / 2).extrude(-R.FX2["flange_t"])
            f = f.union(cq.Workplane("XY").circle(pil / 2).extrude(pl))
            f = f.cut(cq.Workplane("XY").circle(md / 2 + 0.05).extrude(100).translate((0, 0, -50)))
            sw = R.FX2["slot_w"]
            seam_x = abs(t["seam_phi"][0]) == 90.0          # the seams on the piece's y axis
            for sgn in (1, -1):
                rr = fd["od"] / 2 + 1.0
                if seam_x:
                    blk = cq.Workplane("XY").box(sw, rr - fd["slot_r"], 100).translate((0, sgn * (fd["slot_r"] + rr) / 2, 0))
                else:
                    blk = cq.Workplane("XY").box(rr - fd["slot_r"], sw, 100).translate((sgn * (fd["slot_r"] + rr) / 2, 0, 0))
                f = f.cut(blk)
            # the M6 set screw onto the mandrel's flat, at 90 deg from the slots
            ss = cq.Workplane("YZ").circle(2.5).extrude(fd["od"]).translate((0, 0, -R.FX2["flange_t"] / 2))
            ss = ss.rotate((0, 0, 0), (0, 0, 1), 0 if seam_x else 90)
            f = f.cut(ss)
            out["FX-2%s %s flange for %s" % (letter, kind, pid)] = f
    return out


def export(solid, path):
    import cadquery as cq
    cq.exporters.export(solid, str(path))


# ----------------------------------------------------------------------------------------------------------------------
# drawings
# ----------------------------------------------------------------------------------------------------------------------
def draw_fx1(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Rectangle
    L, W, Tk = FX1["L"], FX1["W"], FX1["T"]
    fig, axs = plt.subplots(2, 1, figsize=(12, 8.5), gridspec_kw=dict(height_ratios=[3.2, 1]))
    ax = axs[0]
    ax.add_patch(Rectangle((0, 0), L, W, fc="#e8edf2", ec="k", lw=1.2))
    for k, (x, y) in enumerate(pockets()):
        ax.add_patch(Circle((x, y), FX1["pocket_d"] / 2, fc="white", ec="k", lw=1))
        ax.add_patch(Circle((x, y), FX1["push_d"] / 2, fc="#555", ec="k", lw=0.6))
        for dx, dy in DISC_PTS:
            ax.add_patch(Circle((x + dx, y + dy), FX1["relief_d"] / 2, fc="#999", ec="k", lw=0.6))
        ye = 0 if y < W / 2 else W
        ax.plot([x, x], [ye, y + (-1 if y < W / 2 else 1) * FX1["pocket_d"] / 2], color="#c0392b", lw=2.2)
        ax.text(x, y + 5.0, "P%d" % (k + 1), ha="center", fontsize=8)
    ax.annotate("", (0, -8), (L, -8), arrowprops=dict(arrowstyle="<->"))
    ax.text(L / 2, -12, "%.0f" % L, ha="center", va="top")
    ax.annotate("", (-8, 0), (-8, W), arrowprops=dict(arrowstyle="<->"))
    ax.text(-11, W / 2, "%.0f" % W, rotation=90, ha="right", va="center")
    ax.text(FX1["x0"], W + 4, "pitch %.0f x %.0f; first pocket at x %.0f, rows at y %.0f and %.0f (from the front edge)"
            % (FX1["pitch"], FX1["pitch"], FX1["x0"], FX1["rows"][0], FX1["rows"][1]), fontsize=9)
    ax.set_xlim(-25, L + 10)
    ax.set_ylim(-22, W + 12)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("FX-1, ten-pocket fixture plate for MK-05 (issue 486). 6061-T651 plate 1/2 in. (12.7), 260 x 120.\n"
                 "10 x pocket Ø39.85 +0.02/0 x 5.00 +-0.02 deep (floors flat to each other within 0.02); 30 x Ø%.1f "
                 "through (relief under the discs' M2 holes, on Ø34.2 at 90/210/330 deg);\n10 x Ø6.6 through (push-out); "
                 "10 x M4 from the nearer long edge, 2.5 below the top, into each pocket (red), for an M4 x 16 "
                 "nylon-tip set screw. Break edges 0.3." % FX1["relief_d"], fontsize=9)
    ax = axs[1]
    # section through row 1
    y = FX1["rows"][0]
    ax.add_patch(Rectangle((0, 0), L, Tk, fc="#e8edf2", ec="k"))
    for x, _ in pockets()[:FX1["ncol"]]:
        ax.add_patch(Rectangle((x - FX1["pocket_d"] / 2, Tk - FX1["depth"]), FX1["pocket_d"], FX1["depth"], fc="white",
                               ec="k"))
        ax.add_patch(Rectangle((x - DISC_R, Tk - FX1["depth"]), 2 * DISC_R, DISC_T, fc="#f6d7a7", ec="#a0522d",
                               lw=0.8))
        ax.add_patch(Rectangle((x - FX1["push_d"] / 2, 0), FX1["push_d"], Tk - FX1["depth"], fc="white", ec="k", lw=0.5))
    ax.text(L + 3, Tk / 2, "12.7", va="center", fontsize=8)
    ax.text(FX1["x0"] + DISC_R + 2, Tk + 1.3, "disc MK-05 (6.0) stands 1.0 proud", fontsize=8)
    ax.set_xlim(-25, L + 10)
    ax.set_ylim(-3, Tk + 6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("section through the front row (discs shown in orange)", fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def draw_fx2(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle, Wedge
    fig, axs = plt.subplots(1, 2, figsize=(14, 5.8), gridspec_kw=dict(width_ratios=[2.2, 1]))
    ax = axs[0]
    pid = "MK-10a"
    t = R.TUBE[pid]
    fd = R.flange_dims(pid)
    L = R.tube_len(pid)
    ft = R.FX2["flange_t"]
    md = R.FX2["mandrel_d"]
    # side view, machine X along (tube's lower end at X 0, the chuck to the left)
    xc = -L - ft - R.FX2["chuck_gap"]
    ax.add_patch(Rectangle((xc - 80, -R.FX2["chuck_r"]), 80, 2 * R.FX2["chuck_r"], fc="#bbb", ec="k"))
    ax.text(xc - 40, 0, "rotary's\n3-jaw chuck", ha="center", va="center", fontsize=8)
    ax.add_patch(Rectangle((xc - 40, -md / 2), 300, md, fc="#d9d9d9", ec="k"))
    ax.add_patch(Rectangle((-L - ft, -fd["od"] / 2), ft, fd["od"], fc="#9fb3c8", ec="k"))
    ax.add_patch(Rectangle((0, -fd["od"] / 2), ft, fd["od"], fc="#9fb3c8", ec="k"))
    ax.add_patch(Rectangle((ft, -19), 15, 38, fc="#777", ec="k"))
    ax.text(ft + 7.5, 22, "shaft\ncollar", ha="center", fontsize=7)
    ax.add_patch(Rectangle((-L, -t["ro"]), L, 2 * t["ro"], fc="#f2e3c6", ec="#a0522d", alpha=0.8))
    ax.add_patch(Rectangle((-L, t["ri"]), L, t["ro"] - t["ri"], fc="#e0b878", ec="#a0522d"))
    ax.add_patch(Rectangle((-L, -t["ro"]), L, t["ro"] - t["ri"], fc="#e0b878", ec="#a0522d"))
    xe = xc - 40 + 300
    ax.plot([xe, xe + 20], [0, 0], color="k", lw=2)
    ax.text(xe + 22, 3, "tailstock's\nlive center", fontsize=8)
    v = M4.tool("SAW")
    ax.add_patch(Rectangle((-L - 17, -0.4), L + 20, 0.8, fc="#c0392b", ec="none"))
    ax.text(-L / 2, 52, "saw's path: kerf 0.79 on the axis's height, at the 3 o'clock seam (seen from above:\n"
            "arbor axis at Y %.1f, blade's edge 1.0 inside the bore)" % R.saw_y(pid), ha="center", fontsize=8,
            color="#c0392b")
    ax.set_xlim(xc - 90, xe + 60)
    ax.set_ylim(-95, 95)
    ax.set_aspect("equal")
    ax.set_xlabel("machine X (mm); G54 X0 = the tube's lower end")
    ax.set_title("FX-2 with MK-10a, side view (section through the axis)", fontsize=10)
    ax = axs[1]
    # flange face view, MK-10a's fixed flange
    ax.add_patch(Circle((0, 0), fd["od"] / 2, fc="#9fb3c8", ec="k"))
    ax.add_patch(Circle((0, 0), fd["pil_top"] / 2, fc="none", ec="k", ls="--"))
    ax.add_patch(Circle((0, 0), md / 2 + 0.05, fc="white", ec="k"))
    for sgn in (1, -1):
        ax.add_patch(Rectangle((-R.FX2["slot_w"] / 2, sgn * fd["slot_r"] if sgn > 0 else -fd["od"] / 2),
                               R.FX2["slot_w"], fd["od"] / 2 - fd["slot_r"], fc="white", ec="k"))
    ax.plot([fd["od"] / 2 - 8, fd["od"] / 2], [0, 0], color="#555", lw=4)
    ax.text(0, -fd["od"] / 2 - 9, "Ø%.2f face (tube Ø%.2f), pilot Ø%.2f x 3 (fixed) or\nØ%.2f x %.1f (clamp, in MK-10a's "
            "counterbore); slots 3 wide to r %.2f;\nM6 set screw onto the mandrel's flat at 90 deg" % (
                fd["od"], 2 * t["ro"], fd["pil_top"], fd["pil_bot"], t["cb"][1] - 0.5, fd["slot_r"]),
            ha="center", va="top", fontsize=8)
    ax.set_xlim(-60, 60)
    ax.set_ylim(-80, 60)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("flange face (MK-10a's pair, 15 thick)", fontsize=10)
    fd2 = R.flange_dims("MK-10b")
    fig.suptitle("FX-2, the beam tubes' slitting fixture (issue 486): 1 in. 6061 mandrel x 300 with a 3 mm flat; "
                 "flanges 6061, MK-10a's Ø%.2f, MK-10b's Ø%.2f (pilots Ø%.2f)" % (fd["od"], fd2["od"], fd2["pil_top"]),
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


# ----------------------------------------------------------------------------------------------------------------------
# FX-1's own programs
# ----------------------------------------------------------------------------------------------------------------------
def fx1_top_program():
    """O41001: top up on parallels in the vise (parallels under the long edges, clear of y 15-105)"""
    Tk, dep = FX1["T"], FX1["depth"]
    hdr = ["FIXTURE FX-1 [SHOP/PROGRAMS/FIXTURES.PY], SETUP A, TOP UP: 10 POCKETS D39.85 X 5.0, 30 RELIEF HOLES D4.2 "
           "AND 10 PUSH-OUT HOLES D6.6 THROUGH",
           "HOLD: 1/2 IN. 6061 PLATE 260 X 120 IN THE VISE ACROSS ITS 120, ON PARALLELS UNDER THE LONG EDGES ONLY "
           "[CLEAR OF Y 15-105: THE DRILLS EXIT THE BOTTOM]",
           "G54: X0 Y0 = THE PLATE'S FRONT-LEFT CORNER, Z0 = ITS TOP FACE",
           "POCKETS: HELICAL RAMP 1.0 PER TURN WITH T6 ON R 10.25, THEN A FINISH LAP AT R 10.40 [D39.85]: CHECK THE "
           "FIRST POCKET WITH A BORE GAUGE AND ADJUST D6'S WEAR IF NEEDED. AT DEPTH THE TOOL CROSSES THE CENTER TO CUT "
           "THE HELIX'S D1.5 CORE"]
    p = M4.Prog("O41001", "FX-1_A", "FX-1 TEN-POCKET FIXTURE PLATE, TOP", header=hdr)
    p.writer = "FIXTURES.PY"
    pk = pockets()
    f6 = M4.tool_feed(6)
    rp = FX1["pocket_d"] / 2 - M4.tool(6)["d"] / 2
    p.tool(6, pk[0][0] + rp - 0.15, pk[0][1], 10.0, op="10 pockets D39.85 x 5.0, helical rough then a finish lap")
    for (x, y) in pk:
        r1 = rp - 0.15
        p.g0(x=x + r1, y=y)
        p.g0(z=1.0)
        z = 1.0
        while z > -dep + 1e-9:
            z = max(z - 1.0, -dep)
            p.arc(x + r1, y, -r1, 0.0, cw=False, z=z, f=f6 / 2)
        p.arc(x + r1, y, -r1, 0.0, cw=False, f=f6)
        # the helix leaves a core of radius r1 - 9.525 (0.7) in the middle: cross the center at depth to cut it
        p.g1(x=x, f=f6 / 2)
        p.g1(x=x + rp, f=f6 / 2)
        p.arc(x + rp, y, -rp, 0.0, cw=False, f=f6 / 2)
        p.g1(x=x + rp - 0.5, f=f6)
        p.g0(z=3.0)
    # no spot drill on the pocket floors: the 1/2 in. spot drill's cone would cut the pocket wall 2.8 from a relief
    # hole (the voxel check found it); a jobber drill starts true on the milled floor, and these are clearance holes
    holes6 = [(x + dx, y + dy) for (x, y) in pk for (dx, dy) in DISC_PTS]
    centers = list(pk)
    t64 = M4.T.drill_tool(FX1["relief_d"])
    t66 = M4.T.drill_tool(6.6)
    zb = -Tk - 1.0 - M4.T.TOOLS[t64]["d"] / 2 / math.tan(math.radians(59))
    p.tool(t64, holes6[0][0], holes6[0][1], 10.0, op="30 relief holes D%.1f through [Z%.2f]" % (FX1["relief_d"], zb))
    p.drill(holes6, -dep + 2.0, zb, q=FX1["relief_d"], zi=3.0)
    zb = -Tk - 1.0 - 6.6 / 2 / math.tan(math.radians(59))
    p.tool(t66, centers[0][0], centers[0][1], 10.0, op="10 push-out holes D6.6 through [Z%.2f]" % zb)
    p.drill(centers, -dep + 2.0, zb, q=6.6, zi=3.0)
    return p


def fx1_edge_program(front):
    """O41002 (front edge up) / O41003 (back edge up): 5 x M4 into the near row's pockets"""
    Tk, W = FX1["T"], FX1["W"]
    row = FX1["rows"][0] if front else FX1["rows"][1]
    depth_wall = (row - FX1["pocket_d"] / 2) if front else (W - row - FX1["pocket_d"] / 2)
    yh = (Tk - FX1["side_below_top"]) * (1 if front else -1)
    on, nm = ("O41002", "FX-1_B") if front else ("O41003", "FX-1_C")
    hdr = ["FIXTURE FX-1, SETUP %s: THE %s LONG EDGE UP, 5 X M4 INTO THE %s ROW'S POCKETS FOR THE SET SCREWS" % (
               "B" if front else "C", "FRONT" if front else "BACK", "FRONT" if front else "BACK"),
           "HOLD: THE PLATE ON ITS OTHER LONG EDGE IN THE VISE, CLAMPED ACROSS ITS 12.7, ITS TOP FACE TOWARD %s" % (
               "THE OPERATOR [-Y]" if not front else "THE BACK [+Y]"),
           "G54: X0 = THE PLATE'S LEFT END, Y0 = ITS BOTTOM FACE, Z0 = THE EDGE THAT IS UP. THE HOLES ARE 2.5 BELOW THE "
           "TOP FACE [Y%s], AT THE POCKETS' X" % HP.fnum(yh)]
    p = M4.Prog(on, nm, "FX-1 TEN-POCKET FIXTURE PLATE, %s EDGE" % ("FRONT" if front else "BACK"), header=hdr)
    p.writer = "FIXTURES.PY"
    xs = [FX1["x0"] + FX1["pitch"] * i for i in range(FX1["ncol"])]
    pts = [(x, yh) for x in xs]
    p.tool(7, xs[0], yh, 10.0, op="spot 5 x D4.3 x 90 deg")
    p.drill(pts, 2.0, -2.15)
    zb = -(depth_wall + 1.5) - 3.3 / 2 / math.tan(math.radians(59))
    p.tool(26, xs[0], yh, 10.0, op="drill 5 x D3.3 into the pockets [Z%.2f]" % zb)
    p.drill(pts, 2.0, zb, q=3.3)
    zt = -(depth_wall + 0.5)
    p.tool("TAP-M4", xs[0], yh, 10.0, op="rigid tap 5 x M4 x 0.7 into the pockets [Z%.2f]" % zt)
    p.tap(pts, 3.0, zt)
    return p


def fx1_mount(setup):
    """plate frame -> machine (G54) for setups A, B, C"""
    Tk, W = FX1["T"], FX1["W"]

    def m(P, a):
        if setup == "A":
            return np.stack([P[:, 0], P[:, 1], P[:, 2] - Tk], 1)
        if setup == "B":            # front edge up: Z = -y, Y = z
            return np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1)
        return np.stack([P[:, 0], -P[:, 2], P[:, 1] - W], 1)     # back edge up: Z = y - W, Y = -z
    return m


def fx1_voxels(g, X):
    """the plate before (blank) and after (FX-1) in the plate frame"""
    L, W, Tk = FX1["L"], FX1["W"], FX1["T"]
    blank = (X[0] >= 0) & (X[0] <= L) & (X[1] >= 0) & (X[1] <= W) & (X[2] >= 0) & (X[2] <= Tk)
    tgt = blank.copy()
    for (x, y) in pockets():
        d2 = (X[0] - x) ** 2 + (X[1] - y) ** 2
        tgt &= ~((d2 <= (FX1["pocket_d"] / 2) ** 2) & (X[2] >= Tk - FX1["depth"]))
        tgt &= ~(d2 <= (FX1["push_d"] / 2) ** 2)
        for dx, dy in DISC_PTS:
            tgt &= ~(((X[0] - x - dx) ** 2 + (X[1] - y - dy) ** 2) <= (FX1["relief_d"] / 2) ** 2)
        zc = Tk - FX1["side_below_top"]
        if y < W / 2:
            hole = M4.cyl_mask(g, (x, -0.01, zc), (0, 1, 0), 3.3 / 2, y - FX1["pocket_d"] / 2 + 1.0, X)
            hole |= M4.cone_mask(g, (x, 2.15, zc), (0, 1, 0), 2.16, 90.0, X)
        else:
            hole = M4.cyl_mask(g, (x, W + 0.01, zc), (0, -1, 0), 3.3 / 2, W - y - FX1["pocket_d"] / 2 + 1.0, X)
            hole |= M4.cone_mask(g, (x, W - 2.15, zc), (0, -1, 0), 2.16, 90.0, X)
        tgt &= ~hole
    return blank, tgt


def run_fx1():
    """the three setups in order on one grid (coarse for the whole plate, fine round one pocket)"""
    progs = [fx1_top_program(), fx1_edge_program(True), fx1_edge_program(False)]
    texts = [p.text() for p in progs]
    OUTD.mkdir(exist_ok=True)
    for p, t in zip(progs, texts):
        (OUTD / ("%s_%s.nc" % (p.onum, p.name))).write_text(t)
    boxes = [("whole plate", (-5, -5, -3), (FX1["L"] + 5, FX1["W"] + 5, FX1["T"] + 3), 0.5),
             ("pocket P1 and its edge hole", (FX1["x0"] - 22, -2, -2), (FX1["x0"] + 22, FX1["rows"][0] + 22, FX1["T"] + 2), 0.2),
             ("pocket P10 and its edge hole", (FX1["x0"] + 4 * FX1["pitch"] - 22, FX1["rows"][1] - 22, -2),
              (FX1["x0"] + 4 * FX1["pitch"] + 22, FX1["W"] + 2, FX1["T"] + 2), 0.2)]
    out = []
    for label, lo, hi, h in boxes:
        g = M4.Grid(lo, hi, h)
        X = g.coords()
        blank, tgt = fx1_voxels(g, X)
        del X
        cur = blank
        per = []
        for p, t, su in zip(progs, texts, "ABC"):
            res, final, moves = M4.simulate(t, p.tools_by_h(), g, cur, tgt, fx1_mount(su))
            per.append(dict(res, setup=su, onum=p.onum))
            cur = final
        last = per[-1]
        to_rm = blank & ~tgt
        rem_all = round(100.0 * float((to_rm & ~cur).sum()) / max(int(to_rm.sum()), 1), 1)
        out.append(dict(check=label, res_mm=h, removed_pct=rem_all, gouge_deep_cm3=sum(r["gouge_deep_cm3"] for r in per),
                        gouge_max_mm=max(r["gouge_max_mm"] for r in per), left_cm3=last["left_cm3"],
                        left_thick_cm3=last["left_thick_cm3"], left_max_mm=last["left_max_mm"],
                        rapid_hits=sum((r["rapid_hits"] for r in per), []),
                        holder_hits=sum((r["holder_hits"] for r in per), []), setups=per))
        if label == "whole plate":
            M4.backplot(OUTJ / "fixtures-backplot" / "O41001_FX-1.png", "O41001-O41003 FX-1: the three setups",
                        M4.interp(texts[0]), g, cur, tgt, fx1_mount("A"), gouge=blank & ~cur & tgt)
    return progs, out


# ----------------------------------------------------------------------------------------------------------------------
# O10506: MK-05_A ten times in FX-1
# ----------------------------------------------------------------------------------------------------------------------
def ten_discs():
    """the posted one-disc program (haas/O10501) with its moves repeated at the ten pockets, tool by tool. G54 is
    pocket P1's center on its floor (the disc's underside), as O10501's G54 is the disc's center and underside."""
    src = (HERE / "haas" / "O10501_MK-05_A.nc").read_text().splitlines()
    pk = pockets()
    offs = [(x - pk[0][0], y - pk[0][1]) for (x, y) in pk]
    out, i = [], 0
    while not src[i].startswith("G00 G17"):
        ln = src[i]
        if re.match(r"O\d{5} ", ln):
            ln = "O10506 (MK-05_A10 TEN SUBSTRATE DISCS IN FIXTURE PLATE FX-1)"
        elif ln.startswith("(RUN TIME") or ln.startswith("(  CHANGES])"):
            i += 1
            continue
        elif ln.startswith("(SETUP:"):
            ln = "(SETUP: AS MK-05_A [O10501], TEN TIMES, TOOL BY TOOL)"
        elif ln.startswith("(HOLD:"):
            ln = "(HOLD: FX-1, THE TEN-POCKET FIXTURE PLATE [SHOP/PROGRAMS/FIXTURES.PY])"
        elif ln.startswith("(G54 ="):
            out += HP.wrap_comment("G54: POCKET P1'S CENTER [FRONT ROW, LEFT] ON ITS FLOOR, WHICH IS THE DISC'S "
                                   "UNDERSIDE: PROBE P1'S BORE FOR X Y, AND TOUCH A DISC'S TOP: Z = TOP - 6.00. THE "
                                   "OTHER NINE ARE AT X +50, +100, +150, +200 AND Y +50 FROM P1 [FX-1'S POCKETS]")
            i += 1
            continue
        out.append(ln)
        i += 1
    out += HP.wrap_comment("EACH DISC ON FX-1'S POCKET FLOOR, ITS M4 NYLON-TIP SET SCREW SNUG [ABOUT 0.5 N M]: THE "
                           "DRILLS EXIT 1.2 BELOW INTO FX-1'S RELIEF HOLES")
    out.append(src[i])
    i += 1
    end_i = next(k for k in range(len(src) - 1, -1, -1) if src[k].startswith("M05"))
    while i < end_i:
        ln = src[i]
        out.append(ln)
        if ln.startswith("G43 H"):
            z_clear = float(re.search(r"Z([-\d.]+)", ln).group(1))
            j = i + 1
            body = []
            while j < end_i and not src[j].startswith("N") and not src[j].startswith("M09"):
                body.append(src[j])
                j += 1
            for k, (dx, dy) in enumerate(offs):
                out.append("(DISC %d: P%d, X%s Y%s FROM P1)" % (k + 1, k + 1, HP.fnum(dx), HP.fnum(dy)))
                if k:
                    out.append("G00 Z%s" % HP.fnum(z_clear))
                for b in body:
                    out.append(shift_xy(b, dx, dy))
            out.append("G00 Z%s" % HP.fnum(z_clear))
            i = j
            continue
        i += 1
    out += src[end_i:]
    return "\n".join(out) + "\n"


def shift_xy(line, dx, dy):
    def rep(m):
        k, v = m.group(1), float(m.group(2))
        return k + HP.fnum(v + (dx if k == "X" else dy), 4)
    code, sep, cm = line.partition("(")
    code = re.sub(r"\b([XY])([-+]?\d*\.?\d+)", rep, code)
    return code + (sep + cm if sep else "")


def check_ten(single, ten):
    one = [m for m in HP.expand_moves(single) if m[0] != "rapid"]
    parts = re.split(r"\(DISC (\d+): P\d+, X([-\d.]+) Y([-\d.]+) FROM P1\)", ten)
    res = {}
    # group cutting moves per disc across both tools
    for k in range(1, len(parts), 4):
        d, dx, dy, chunk = int(parts[k]), float(parts[k + 1]), float(parts[k + 2]), parts[k + 3]
        mv = [m for m in HP.expand_moves(chunk) if m[0] != "rapid"]
        res.setdefault(d, dict(dx=dx, dy=dy, moves=[]))["moves"] += mv
    out = []
    for d, r in sorted(res.items()):
        mv = r["moves"]
        ok = len(mv) == len(one) and all(abs(a[2][0] - b[2][0] - r["dx"]) < 1e-6 and abs(a[2][1] - b[2][1] - r["dy"]) < 1e-6
                                         and abs(a[2][2] - b[2][2]) < 1e-6 for a, b in zip(mv, one)) \
            and all((a[3] or 0) == (b[3] or 0) for a, b in zip(mv, one))
        out.append(dict(disc=d, dx=r["dx"], dy=r["dy"], cutting_moves=len(mv), same_as_single=ok))
    return out


def run_ten():
    single = (HERE / "haas" / "O10501_MK-05_A.nc").read_text()
    ten = ten_discs()
    (HERE / "haas" / "O10506_MK-05_A10.nc").write_text(ten)
    same = check_ten(single, ten)
    # voxels: FX-1 (finished) and the ten discs, in O10506's G54 frame (P1's center, pocket floor = Z0)
    pk = pockets()
    x0, y0 = pk[0]
    zf = FX1["T"] - FX1["depth"]
    tools = {11: 24, 7: 7}
    import camotics_sim as CS
    tris = CS.read_stl("/tmp/ft-fab/pieces/MK-05.stl")
    out = []
    boxes = [("plate and ten discs", (-x0 - 3, -y0 - 3, -zf - 2), (FX1["L"] - x0 + 3, FX1["W"] - y0 + 3, 8.0), 0.5),
             ("disc 1 and its pocket", (-24, -24, -3.5), (24, 24, 7.0), 0.1),
             ("disc 10 and its pocket", (200 - 24, 50 - 24, -3.5), (200 + 24, 50 + 24, 7.0), 0.1)]
    for label, lo, hi, h in boxes:
        g = M4.Grid(lo, hi, h)
        X = g.coords()
        # the plate in this frame
        P = [X[0] + x0, X[1] + y0, X[2] + zf]
        _, plate = fx1_voxels(g, P)
        start = np.zeros(g.n, bool)
        target = np.zeros(g.n, bool)
        for (x, y) in pk:
            dx, dy = x - x0, y - y0
            start |= ((X[0] - dx) ** 2 + (X[1] - dy) ** 2 <= DISC_R ** 2) & (X[2] >= 0) & (X[2] <= DISC_T)
            if abs(dx - lo[0] - 24) < 30 or label == "plate and ten discs":
                gg = M4.Grid(np.array(lo) - (dx, dy, 0), np.array(hi) - (dx, dy, 0), h)
                target |= CS.voxelize(tris, gg)
        del X, P
        plate &= ~start
        res, final, moves = M4.simulate(ten, tools, g, start, target, lambda P, a: P, fixture=plate)
        res["check"] = label
        out.append(res)
        if label == "plate and ten discs":
            M4.backplot(OUTJ / "fixtures-backplot" / "O10506_MK-05_A10.png", "O10506 MK-05: ten discs in FX-1",
                        moves, g, final, target, lambda P, a: P, gouge=start & ~final & target, fixture=plate)
    return same, out


def main(argv=()):
    OUTD.mkdir(exist_ok=True)
    (OUTJ / "fixtures-backplot").mkdir(parents=True, exist_ok=True)
    export(fx1_solid(), OUTD / "FX-1.step")
    sol = fx2_solids()
    import cadquery as cq
    asm = cq.Assembly()
    for k, (name, s) in enumerate(sol.items()):
        asm.add(s, name=name.split()[0], loc=cq.Location((0, 0, 0) if k == 0 else (150 * k, 0, 0)))
    asm.save(str(OUTD / "FX-2.step"))
    draw_fx1(OUTD / "FX-1.png")
    draw_fx2(OUTD / "FX-2.png")
    progs, fx1_checks = run_fx1()
    same, ten_checks = run_ten()
    summ = dict(fx1_programs=[dict(onum=p.onum, name=p.name, ops=p.ops,
                                   tools=["T%d %s" % (h, M4.tool(k)["name"]) for k, h in sorted(p.tmap.items(), key=lambda kv: kv[1])],
                                   run_min=round(M4.run_minutes(M4.interp(p.text())), 2)) for p in progs],
                fx1_checks=fx1_checks, ten_discs_same_as_single=same, ten_disc_checks=ten_checks,
                ten_run_min=round(M4.run_minutes(M4.interp((HERE / "haas" / "O10506_MK-05_A10.nc").read_text())), 2),
                fx2_parts=list(sol.keys()))
    (OUTJ / "fixtures.json").write_text(json.dumps(summ, indent=1, default=float))
    for c in fx1_checks:
        print("FX-1 %-28s h %.2f removed %5.1f %% deep gouge %.4f (max %.2f) left %.3f thick %.4f rapids %d holder %d" % (
            c["check"], c["res_mm"], c["removed_pct"], c["gouge_deep_cm3"], c["gouge_max_mm"], c["left_cm3"],
            c["left_thick_cm3"], len(c["rapid_hits"]), len(c["holder_hits"])))
    print("O10506 discs same as O10501:", all(s["same_as_single"] for s in same), len(same))
    for c in ten_checks:
        print("O10506 %-24s h %.2f removed %5.1f %% gouge %.4f deep %.4f (max %.2f) left %.3f thick %.4f rapids %d "
              "holder %d fixture cut %.4f" % (c["check"], c["res_mm"], c["removed_pct"], c["gouge_cm3"],
                                             c["gouge_deep_cm3"], c["gouge_max_mm"], c["left_cm3"], c["left_thick_cm3"],
                                             len(c["rapid_hits"]), len(c["holder_hits"]), c["fixture_cut_cm3"]))


if __name__ == "__main__":
    main(sys.argv[1:])
