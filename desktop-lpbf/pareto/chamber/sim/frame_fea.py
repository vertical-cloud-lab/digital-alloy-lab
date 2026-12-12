"""First natural frequency of the scan-head mount for chamber architectures that carry the head themselves (issue #387).

The repo's g3 gantry (an open 80/20 frame over the stock box) is 43.7-54.7 Hz with bolted joints, 62.0 Hz braced with
stiff feet (head and lens, 7.14 kg) and 55.4 Hz with everything the mount carries (10.37 kg), against a 60 Hz minimum
(desktop-lpbf/fast-track/analysis/out/configurations/README.md, finding 3; analysis/out/fea/struct-joints.json). This
script asks whether the chamber itself can carry the head instead, with the repo's own joint model
(desktop-lpbf/fast-track/analysis/fea/ft_joints.py, reused here unchanged):

  - every member is meshed on its own (gmsh, second-order tetrahedra);
  - wherever two members touch, each side's nodes in the contact zone are tied to a rigid patch, and the two patches'
    reference nodes are joined by three translational springs (kt, N/mm) and three rotational springs (kr, N mm/rad);
  - the head (5.8 kg housing, 206.9 x 140 x 180 mm) and the LINOS objective (1.34 kg) are one rigid body with their
    rotary inertia, on the nodes they sit on; the 'fullhead' cases add the other 3.23 kg the mount carries (10.37 kg in
    all, as struct_cfg.py's fullhead case) to the housing;
  - the feet are fixed (a rigid bench).

Geometries (world frame: the powder plane at z = 0, the lens axis on z; the head's bottom face, which carries the lens
flange, at z = 348.1 as in ft_struct):
  cube_riser   the Ideal Vacuum 12 in. cube (frame and plates as one 15.24 mm aluminum shell, bonded; its front door is
               part of it) with a 'table' of laser-cut 12.7 mm 6061 plates on its top plate: two 220 x 107 mm legs and a
               260 x 220 mm head plate with a Ø125 bore for the lens; the head sits on the head plate.
  panel_box    a 30 mm T-slot box frame (4 posts, 8 rails) with 6.35 mm 5052 panels on its four sides and floor,
               bonded to the frame (bolted at ~75 mm pitch; the lid is not counted), the four posts running on up to
               two 30 x 60 bridge beams under a 12.7 mm head plate. 460 x 380 mm outside, the box's top rails at z 237.
  panel_open   the same frame without its panels: what the panels buy.
  portal_*     the bolted plate portal (geo_plate_portal): laser-cut walls and a head plate joined by angles, each its
               own member (angle_layout). Suffix _mk09: the head hangs by its entrance face (M6 screws and pins, FT-1's
               MK-09a) from a 12 mm flange standing on the head plate, tied to the flange only, as FT-1 hangs it; the
               other runs tie the head's base to the head plate. _mk09 has FT-1's two bolted gussets, _mk09w four
               welded ones, _mk09w2 six (two beside the head), _mk09w2r the same with the head where ft_model puts it
               (46.3 mm toward +x of the centered head the other runs use) and the flange's window for its plugs.
Joint stiffness cases: the repo's single-bracket range (soft 1e6 N mm/rad and 1e4 N/mm, middle 3e6 / 2e4, stiff
1e7 / 5e4), a plate edge bolted with several screws (3e7 / 1e5, estimate) and rigid.

Run:  OMP_NUM_THREADS=4 /tmp/venv/bin/python desktop-lpbf/pareto/chamber/sim/frame_fea.py <geometry> [hmax] [cases]
Writes desktop-lpbf/pareto/chamber/out/frame_fea.json (and .md). Scratch in /tmp/pareto-chamber/frame.
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import sys
import time

os.environ.setdefault("FT_STRUCT_RUN", "/tmp/pareto-chamber/frame")
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "desktop-lpbf/fast-track/analysis/fea"))
import numpy as np  # noqa: E402
import cadquery as cq  # noqa: E402
import ft_struct as S  # noqa: E402
import ft_joints as J  # noqa: E402

OUT = HERE.parent / "out"
JSON = OUT / "frame_fea.json"
Z_HB = 348.1                       # head bottom face = the lens flange, above the powder plane (ft_struct LENS)
LENS_BOT = 299.5                   # lens's lower end (P['lens_wd'])
FULLHEAD_EXTRA = 10.37 - 7.14      # kg (configurations README section 4)

CASES = {
    "soft": J.case(1e6, 1e4),
    "middle": J.case(3e6, 2e4),
    "stiff": J.case(1e7, 5e4),
    "plate_edge": J.case(3e7, 1e5),
    "rigid": J.case(J.STIFF, J.STIFF_T),
}


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def head_data():
    c_head = np.array([0.0, 0.0, Z_HB + S.HEAD["size"][2] / 2])
    c_lens = np.array([0.0, 0.0, (Z_HB + LENS_BOT) / 2])
    hb = S.HEAD["size"]
    return dict(c_head=c_head, c_lens=c_lens, lens_h=Z_HB - LENS_BOT, lens_r=119.8 / 2,
                foot_box=(-hb[0] / 2, hb[0] / 2, -hb[1] / 2, hb[1] / 2))


def head_table(z_base, legs_x=125.0, plate=(260.0, 220.0), t=12.7):
    """Laser-cut 'table' for the head: two legs (t thick, plate[1] wide in y) standing on z_base at x = +-legs_x, and the
    head plate on top of them, its top face at Z_HB, with a Ø125 bore for the lens."""
    zt0 = Z_HB - t
    legs = []
    for s in (-1, 1):
        x0 = s * legs_x - t / 2
        legs.append(box(x0, x0 + t, -plate[1] / 2, plate[1] / 2, z_base, zt0))
    hp = box(-plate[0] / 2, plate[0] / 2, -plate[1] / 2, plate[1] / 2, zt0, Z_HB).cut(
        cq.Solid.makeCylinder(62.5, t + 2, cq.Vector(0, 0, zt0 - 1)))
    return legs, hp


def geo_cube_riser():
    al = S.MAT["al6061"]
    t = 15.24
    z_floor_in = -76.0                       # powder plane 76 mm above the cube's inner floor (ft_model levels, FT-1V)
    zo0 = z_floor_in - t
    s = 320.0                                # 12 in. frame + plates proud of it (estimate of the outside)
    zo1 = zo0 + s
    cube = box(-s / 2, s / 2, -s / 2, s / 2, zo0, zo1).cut(box(-s / 2 + t, s / 2 - t, -s / 2 + t, s / 2 - t, zo0 + t, zo1 - t))
    cube = cube.cut(cq.Solid.makeCylinder(32.0, t + 2, cq.Vector(0, 0, zo1 - t - 1)))      # window bore
    legs, hp = head_table(zo1)
    G = [dict(name="cube (frame and plates, bonded)", kind="post", bodies=[("cube", cube)], mats=[al],
              env=("box", (-s / 2, s / 2, -s / 2, s / 2, zo0, zo1))),
         dict(name="head-table leg -x", kind="mount", bodies=[("leg -x", legs[0])], mats=[al], env=("box", tuple(_bb(legs[0])))),
         dict(name="head-table leg +x", kind="mount", bodies=[("leg +x", legs[1])], mats=[al], env=("box", tuple(_bb(legs[1])))),
         dict(name="head plate", kind="mount", bodies=[("head plate", hp)], mats=[al], env=("box", tuple(_bb(hp))))]
    return dict(G=G, held=[], posts=[], head=head_data(), feet_z=zo0, feet_box=(-s / 2, s / 2, -s / 2, s / 2), head_group=3,
                note="cube as one bonded aluminum shell 320 mm outside, 15.24 mm walls; table of 12.7 mm 6061 plates")


def geo_cube_boxriser():
    """The same cube with a closed riser: four 12.7 mm 6061 walls (a 260 x 220 mm square tube of laser-cut plates,
    joined at its corners by angle brackets) under the head plate."""
    g = geo_cube_riser()
    al = S.MAT["al6061"]
    zo1 = g["G"][0]["env"][1][5]
    t = 12.7
    zt0 = Z_HB - t
    W, D = 260.0, 220.0
    walls = [("wall -x", box(-W / 2, -W / 2 + t, -D / 2, D / 2, zo1, zt0)), ("wall +x", box(W / 2 - t, W / 2, -D / 2, D / 2, zo1, zt0)),
             ("wall -y", box(-W / 2 + t, W / 2 - t, -D / 2, -D / 2 + t, zo1, zt0)), ("wall +y", box(-W / 2 + t, W / 2 - t, D / 2 - t, D / 2, zo1, zt0))]
    hp = g["G"][3]
    G = [g["G"][0]] + [dict(name=f"riser {n}", kind="mount", bodies=[(n, w)], mats=[al], env=("box", tuple(_bb(w)))) for n, w in walls] + [hp]
    g.update(G=G, head_group=len(G) - 1, note="cube as one bonded aluminum shell; closed riser of four 12.7 mm 6061 walls under the head plate")
    return g


def _bb(shape):
    b = shape.BoundingBox()
    return [b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax]


def geo_panel_box(panels=True):
    """A 30 mm T-slot box with a front door: 4 posts and 8 rails, 6.35 mm 5052 panels bonded on the back, both sides,
    the floor and the top (the top carries the window; the front is the gasketed door and is not counted). Above the
    top, four post stubs (the same extrusions continuing up, joined to the box rigidly) carry two 30 x 60 bridge beams
    and the 12.7 mm head plate. Each stub is its own member so that every joint is local (ft_joints ties each pair of
    members with one pair of rigid patches, so two contacts far apart in one pair would act as one joint)."""
    al = S.MAT["al6061"]
    eq = S.equivalent_tube(S.I_TSLOT, 380.0)                 # 30 mm 8-slot: I 2.7 cm4 (ft_struct), A ~3.8 cm2 (estimate)
    fr = dict(al, rho=al["rho"] * eq["rho_scale"])
    X, Y = 460.0, 380.0
    zb, zt = -63.0 - 30.0, 237.0                             # bottom rails' underside; top rails' top (box top)
    zp1 = Z_HB - 12.7 - 60.0                                 # stubs run up to the bridge beams
    posts, rails, stubs = [], [], []
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0 = sx * X / 2 - (30.0 if sx > 0 else 0.0)
            y0 = sy * Y / 2 - (30.0 if sy > 0 else 0.0)
            posts.append(S.tube_box(x0, x0 + 30, y0, y0 + 30, zb, zt, eq["t"], "z"))
            stubs.append((sx, sy, S.tube_box(x0, x0 + 30, y0, y0 + 30, zt, zp1, eq["t"], "z")))
    for z0 in (zb, zt - 30.0):
        for sy in (-1, 1):
            y0 = sy * Y / 2 - (30.0 if sy > 0 else 0.0)
            rails.append(S.tube_box(-X / 2 + 30, X / 2 - 30, y0, y0 + 30, z0, z0 + 30, eq["t"], "x"))
        for sx in (-1, 1):
            x0 = sx * X / 2 - (30.0 if sx > 0 else 0.0)
            rails.append(_tube_y(x0, x0 + 30, -Y / 2 + 30, Y / 2 - 30, z0, z0 + 30, eq["t"]))
    bodies = [(f"post {k}", p) for k, p in enumerate(posts)] + [(f"rail {k}", r) for k, r in enumerate(rails)]
    mats = [fr] * len(bodies)
    tp = 6.35
    if panels:
        a52 = dict(al, E=70300.0)
        top = box(-X / 2, X / 2, -Y / 2, Y / 2, zt, zt + tp).cut(cq.Solid.makeCylinder(47.0, tp + 2, cq.Vector(0, 0, zt - 1)))
        for sx in (-1, 1):                                    # the stubs pass through the top panel's corners
            for sy in (-1, 1):
                x0 = sx * X / 2 - (30.0 if sx > 0 else 0.0)
                y0 = sy * Y / 2 - (30.0 if sy > 0 else 0.0)
                top = top.cut(box(x0 - 0.5, x0 + 30.5, y0 - 0.5, y0 + 30.5, zt - 1, zt + tp + 1))
        bodies += [("panel +y", box(-X / 2, X / 2, Y / 2, Y / 2 + tp, zb, zt)),
                   ("panel -x", box(-X / 2 - tp, -X / 2, -Y / 2, Y / 2, zb, zt)), ("panel +x", box(X / 2, X / 2 + tp, -Y / 2, Y / 2, zb, zt)),
                   ("floor", box(-X / 2, X / 2, -Y / 2, Y / 2, zb - tp, zb)), ("top", top)]
        mats += [a52] * 5
    G = [dict(name="box frame" + (" with bonded panels (front = door, not counted)" if panels else ""), kind="box", bodies=bodies, mats=mats,
              env=("box", (-X / 2 - 7, X / 2 + 7, -Y / 2 - 7, Y / 2 + 7, zb - 7, zt + (tp if panels else 0.0))))]
    for sx, sy, st in stubs:
        G.append(dict(name=f"post stub {'+' if sx > 0 else '-'}x{'+' if sy > 0 else '-'}y", kind="post", bodies=[("stub", st)], mats=[fr],
                      env=("box", tuple(_bb(st)))))
    I60 = 2 * S.I_TSLOT + 2 * 380.0 * 15.0 ** 2                # two 30 mm profiles stacked (estimate for a 30 x 60 profile)
    t60 = _wall_for(30.0, 60.0, I60)
    for sy in (-1, 1):
        y0 = sy * Y / 2 - (30.0 if sy > 0 else 0.0)
        b = S.tube_box(-X / 2, X / 2, y0, y0 + 30.0, zp1, zp1 + 60.0, t60, "x")
        G.append(dict(name=f"bridge beam {'+' if sy > 0 else '-'}y", kind="beam", bodies=[(f"bridge {sy}", b)], mats=[fr],
                      env=("box", tuple(_bb(b)))))
    hp = box(-130.0, 130.0, -Y / 2, Y / 2, Z_HB - 12.7, Z_HB).cut(cq.Solid.makeCylinder(62.5, 16.0, cq.Vector(0, 0, Z_HB - 14.0)))
    G.append(dict(name="head plate", kind="mount", bodies=[("head plate", hp)], mats=[al], env=("box", tuple(_bb(hp)))))
    return dict(G=G, held=[], posts=[], head=head_data(), feet_z=zb - (tp if panels else 0.0), feet_box=(-X / 2, X / 2, -Y / 2, Y / 2),
                head_group=len(G) - 1, rigid_classes=("other",),
                note=f"30 mm T-slot box {X:.0f} x {Y:.0f} mm, front door; panels {'6.35 mm 5052 bonded on back, sides, floor, top' if panels else 'none'}; head on two 30 x 60 bridge beams over four post stubs")


MILD_STEEL = dict(E=200e3, nu=0.29, rho=7850.0, sy=250.0, su=400.0, label="mild steel (A36 / 1008-1018)")


def geo_plate_portal(xw=240.0, yb=200.0, yf=-150.0, zb=-80.0, t=12.7, slots=False, feet_joints=False, xn=None, notch=None, label="", brackets=False,
                     front=None, nbrk=3, tw=None, wmat=None, edges=0, one_leg=False, layout=False, foot_l=None, mk09=False):
    """A bolted portal of laser-cut 12.7 mm 6061 plates standing on the bench around a stock box on its back (FT-1's
    layout): two side walls (inner faces at x = -xn and x = +xw) and a back wall (inner face at y = yb), all from the
    bench (z = zb) up to the head plate, which spans them with its top face at Z_HB. The front (-y) stays open for the
    lid and the operator. Each plate is its own member; every wall-to-wall and wall-to-plate edge is one bolted joint
    (angle brackets or tapped edge screws). feet_joints: the walls stand on a held 20 mm plate through bolted joints
    (foot angles), as the repo's gantry feet do; otherwise the walls' feet are held. notch: (x0, x1, y0, y1) cut from
    the head plate (FT-1's input-mirror block hangs 6 mm below the head's bottom face). front: (x0, x1, z0, z1), a front
    frame plate between the side walls with that opening cut from it, which closes the walls into a ring so that the
    head plate's front edge can't swing sideways about the back wall (the open portal's first mode). tw and wmat: the
    walls' (sides, back, front frame) thickness and material, when they differ from the head plate's 12.7 mm 6061.
    edges: angles per plate edge, each its own member. The walls then stand 1 mm apart from each other and from the
    head plate, so every edge carries load only through its angles (40 x 40 x 60 mm blocks in the inside corner, like
    the foot brackets), and a wall's rocking against its neighbor is resisted by the angles' couple, not by one joint's
    rotational spring at the edge's centroid. one_leg: each angle (foot and edge) gets one spring set, at the plate it
    is not on; its leg on its home plate is held stiff (class "angle-home"). That is the convention of the repo's gantry
    model, where a bracket's connection is one joint; without it, both legs are joints and act in series. layout: the
    angles where angle_layout() puts them (the layout the fit check and the plates' holes use), as ANG_LEG-square
    blocks ANG_L long with the angles' mass, in place of the evenly spaced 40 x 40 x 60 mm blocks."""
    al = S.MAT["al6061"]
    wm = wmat or al
    xn = xw if xn is None else xn
    zt0 = Z_HB - t
    head_t = t
    t = tw or t                                     # from here on, t is the walls' thickness
    gap = 1.0 if edges else 0.0
    ztw = zt0 - gap * (2.0 if brackets else 1.0)    # the walls' top before the brackets' 1 mm lift
    sides = []
    for sx in (-1, 1):
        x0 = xw if sx > 0 else -xn - t
        w = box(x0, x0 + t, yf, yb, zb, ztw)
        if slots:                                   # a 200 x 220 mm opening in each side wall, at the box's height, for its feedthroughs
            w = w.cut(box(x0 - 1, x0 + t + 1, -100.0, 100.0, -40.0, 180.0))
        sides.append((sx, w))
    back = box(-xn + gap, xw - gap, yb - t, yb, zb, ztw)   # between the side walls: its end faces bear on their inner faces
    hp = box(-xn - t, xw + t, yf, yb, zt0, Z_HB).cut(cq.Solid.makeCylinder(62.5, head_t + 2, cq.Vector(0, 0, zt0 - 1)))
    if notch:
        hp = hp.cut(box(notch[0], notch[1], notch[2], notch[3], zt0 - 1, Z_HB + 1))
    G = [dict(name=f"side wall {'+' if sx > 0 else '-'}x", kind="mount", bodies=[("side", w)], mats=[wm], env=("box", tuple(_bb(w)))) for sx, w in sides]
    G.append(dict(name="back wall", kind="mount", bodies=[("back", back)], mats=[wm], env=("box", tuple(_bb(back)))))
    G.append(dict(name="head plate", kind="mount", bodies=[("head plate", hp)], mats=[al], env=("box", tuple(_bb(hp)))))
    if front:                                       # after the head plate, so that head_group stays 3
        fr = box(-xn + gap, xw - gap, yf, yf + t, zb, ztw).cut(box(front[0], front[1], yf - 1, yf + t + 1, front[2], front[3]))
        G.append(dict(name="front frame", kind="mount", bodies=[("front", fr)], mats=[wm], env=("box", tuple(_bb(fr)))))
    feet_z = zb
    fb = (-xn - t - 40, xw + t + 40, yf - 40, yb + 40)
    if brackets:
        # the walls stand 1 mm clear of a held 20 mm bench plate and are bolted to it through three foot brackets each
        # (60 x 40 x 40 mm blocks standing in for angles), each bracket its own member: a wall's rocking in its own plane
        # is then resisted by the brackets' couple, as bolts spread along a foot are, not by one bracket's rotational spring
        fb = (-xn - t - 60, xw + t + 60, yf - 60, yb + 60)
        for k, g in enumerate(G[:3]):
            for b in g["bodies"]:
                pass
        G[0]["bodies"] = [("side", G[0]["bodies"][0][1].translate(cq.Vector(0, 0, 1.0)))]
        G[1]["bodies"] = [("side", G[1]["bodies"][0][1].translate(cq.Vector(0, 0, 1.0)))]
        G[2]["bodies"] = [("back", G[2]["bodies"][0][1].translate(cq.Vector(0, 0, 1.0)))]
        walls = [0, 1, 2] + ([4] if front else [])
        if front:
            G[4]["bodies"] = [("front", G[4]["bodies"][0][1].translate(cq.Vector(0, 0, 1.0)))]
        for k in walls:
            G[k]["env"] = ("box", tuple(_bb(G[k]["bodies"][0][1])))
        lay = angle_layout(xn, xw, yb, yf, zb, zt0, t, notch, nfeet=nbrk, foot_l=foot_l or ANG_L) if layout else None
        amat = ANGLE_BLOCK_MAT if layout else al
        brk = [(n, b) for n, b in angle_blocks(lay, xn, xw, yb, yf, zb, zt0, t) if n.startswith("foot")] if layout else []
        for y in ([] if layout else np.linspace(yf + 30.0, yb - 30.0, nbrk)):
            brk.append((f"foot bracket -x y{y:.0f}", box(-xn - t - 40.0, -xn - t, y - 30.0, y + 30.0, zb, zb + 40.0)))
            brk.append((f"foot bracket +x y{y:.0f}", box(xw + t, xw + t + 40.0, y - 30.0, y + 30.0, zb, zb + 40.0)))
        for x in ([] if layout else np.linspace(-xn + 40.0, xw - 40.0, nbrk)):
            brk.append((f"foot bracket back x{x:.0f}", box(x - 30.0, x + 30.0, yb, yb + 40.0, zb, zb + 40.0)))
            if front:
                brk.append((f"foot bracket front x{x:.0f}", box(x - 30.0, x + 30.0, yf - 40.0, yf, zb, zb + 40.0)))
        for n, b in brk:
            G.append(dict(name=n, kind="post", bodies=[(n, b)], mats=[amat], env=("box", tuple(_bb(b)))))
        bench = box(fb[0], fb[1], fb[2], fb[3], zb - 20.0, zb)
        G.append(dict(name="bench plate (held)", kind="post", bodies=[("bench", bench)], mats=[S.MAT["ss304"]], env=("box", tuple(_bb(bench)))))
        feet_z = zb - 20.0
    elif feet_joints:
        bench = box(fb[0], fb[1], fb[2], fb[3], zb - 20.0, zb)
        G.append(dict(name="bench plate (held)", kind="post", bodies=[("bench", bench)], mats=[S.MAT["ss304"]], env=("box", tuple(_bb(bench)))))
        feet_z = zb - 20.0
    if edges:
        # the angles at the four vertical corners (side wall to back wall or front frame) and under the head plate
        # along each wall, each touching both plates it joins; positions clear the head plate's notch and bore
        lay = angle_layout(xn, xw, yb, yf, zb, zt0, t, notch, n=edges, nfeet=nbrk, foot_l=foot_l or ANG_L) if layout else None
        e = [(n, b) for n, b in angle_blocks(lay, xn, xw, yb, yf, zb, zt0, t) if not n.startswith("foot")] if layout else []
        yi_b, yi_f = yb - t, yf + t                   # the back wall's and the front frame's inner faces
        for zc in ([] if layout else np.linspace(zb + 100.0, ztw - 100.0, edges)):
            for xs, (xa, xb) in (("-x", (-xn, -xn + 40.0)), ("+x", (xw - 40.0, xw))):
                e.append((f"edge angle {xs}/back z{zc:.0f}", box(xa, xb, yi_b - 40.0, yi_b, zc - 30.0, zc + 30.0)))
                if front:
                    e.append((f"edge angle {xs}/front z{zc:.0f}", box(xa, xb, yi_f, yi_f + 40.0, zc - 30.0, zc + 30.0)))
        for yc in ([] if layout else np.linspace(yi_f + 35.0, yi_b - 35.0, edges)):
            e.append((f"head angle -x y{yc:.0f}", box(-xn, -xn + 40.0, yc - 30.0, yc + 30.0, zt0 - 40.0, zt0)))
            e.append((f"head angle +x y{yc:.0f}", box(xw - 40.0, xw, yc - 30.0, yc + 30.0, zt0 - 40.0, zt0)))
        for xc in ([] if layout else np.linspace(-xn + 75.0, xw - 75.0, edges)):
            e.append((f"head angle back x{xc:.0f}", box(xc - 30.0, xc + 30.0, yi_b - 40.0, yi_b, zt0 - 40.0, zt0)))
            if front:
                e.append((f"head angle front x{xc:.0f}", box(xc - 30.0, xc + 30.0, yi_f, yi_f + 40.0, zt0 - 40.0, zt0)))
        for n, b in e:
            G.append(dict(name=n, kind="post", bodies=[(n, b)], mats=[ANGLE_BLOCK_MAT if layout else al], env=("box", tuple(_bb(b)))))
    head_face, weld, mk_note, real, hdx, hdy = None, False, "", False, 0.0, 0.0
    if mk09:
        # the head hangs by its entrance face (-x) from an MK-09a-style flange plate, as on FT-1's gantry (SCANLAB's
        # drawing: M6 screws and 6 h6 pins in that face): 12 mm 6061, 278 x 120, standing on the head plate, with
        # FT-1's opening for the input turret (52 wide, Ø52 centered 30 above the head's bottom, so it breaks through
        # the bottom edge; drawn square) and 12 mm gussets on its outer face, clear of the input stack's notch (y -80..20).
        # The head is tied to the flange only. mk09=True: FT-1's way, 2 gussets 80 mm deep, bolted (each its own joint);
        # mk09=(gusset y's, depth, welded): welded gussets are held stiff to the flange (their feet stay joints)
        gys, gb, weld, gyi, gbi, real = (tuple(mk09) + ((), 0.0, False))[:6] if isinstance(mk09, tuple) else ((-139.0, 127.0), 80.0, False, (), 0.0, False)
        # real: the head where ft_model puts it (entrance face 57.15 from the lens axis, so 46.3 mm toward +x of the
        # centered head every other run uses; its sides at y -79.88 and +60.12), and the flange's window for the head's
        # DB-25 and DB-9 plugs and their cables (fit_checks.py flange: y -8.4..47.3, from 87.6 above the head's bottom
        # up through the flange's top edge)
        hdx, hdy = (S.HEAD["size"][0] / 2.0 - 57.15, -9.88) if real else (0.0, 0.0)
        xh = -S.HEAD["size"][0] / 2.0 + hdx           # the entrance face
        fname = "head flange (MK-09a style)"
        fl = box(xh - 12.0, xh, -139.0, 139.0, Z_HB, Z_HB + 120.0).cut(box(xh - 13.0, xh + 1.0, -56.0, -4.0, Z_HB - 1.0, Z_HB + 56.0))
        if real:
            fl = fl.cut(box(xh - 13.0, xh + 1.0, -8.4, 47.3, Z_HB + 87.6, Z_HB + 121.0))
        G.append(dict(name=fname, kind="mount", bodies=[("head flange", fl)], mats=[al], env=("box", tuple(_bb(fl)))))
        for yg in gys:
            assert yg + 12.0 <= -80.0 or yg >= 20.0 or xh - 12.0 - gb >= -105.0, "a gusset in the input stack's notch"
            gz = (cq.Workplane("XZ", origin=(0, yg + 12.0, 0)).polyline([(xh - 12.0, Z_HB), (xh - 12.0 - gb, Z_HB), (xh - 12.0, Z_HB + 100.0)])
                  .close().extrude(12.0).val())
            G.append(dict(name=f"head flange gusset y{yg + 6:.0f}", kind="mount", bodies=[("gusset", gz)], mats=[al], env=("box", tuple(_bb(gz)))))
        for yg in gyi:                                # gussets on the head's side of the flange, beside the head (|y| > 70)
            assert yg >= 72.0 or yg + 12.0 <= -72.0, "a gusset on the head's side must stand clear of the head"
            gz = (cq.Workplane("XZ", origin=(0, yg + 12.0, 0)).polyline([(xh, Z_HB), (xh + gbi, Z_HB), (xh, Z_HB + 100.0)])
                  .close().extrude(12.0).val())
            G.append(dict(name=f"head flange gusset in y{yg + 6:.0f}", kind="mount", bodies=[("gusset", gz)], mats=[al], env=("box", tuple(_bb(gz)))))
        head_face = dict(x=xh, y=(-70.0 + hdy, 70.0 + hdy), z=(Z_HB, Z_HB + 120.0), notch=(-30.0, 26.0, Z_HB + 56.0))
        mk_note = ("; the head at ft_model's position (46.3 mm toward +x of the centered head) with the flange's window for its plugs" if real else "") + (
                   f"; the head hangs by its entrance face from an MK-09a-style 12 mm flange (278 x 120) on the head plate, "
                   f"{len(gys)} gussets {gb:.0f} mm deep outside" + (f" and {len(gyi)} {gbi:.0f} mm deep beside the head" if gyi else "")
                   + f", {'welded to it' if weld else 'bolted'}, tied to the flange only")
    home = {}
    if one_leg:
        HOME = (("foot bracket -x", "side wall -x"), ("foot bracket +x", "side wall +x"), ("foot bracket back", "back wall"),
                ("foot bracket front", "front frame"), ("edge angle -x", "side wall -x"), ("edge angle +x", "side wall +x"),
                ("head angle -x", "side wall -x"), ("head angle +x", "side wall +x"), ("head angle back", "back wall"),
                ("head angle front", "front frame"))
        home = {g["name"]: h for g in G for pre, h in HOME if g["name"].startswith(pre)}
    if weld:                                          # welded gussets: their weld to the flange held stiff
        home.update({g["name"]: fname for g in G if g["name"].startswith("head flange gusset")})
    hd = head_data()
    if real:                                           # the head's own mass where ft_model puts it (the lens stays on the axis)
        hd["c_head"] = hd["c_head"] + np.array([hdx, hdy, 0.0])
    return dict(G=G, held=[], posts=[], head=hd, feet_z=feet_z, feet_box=fb, head_group=3, home=home, head_face=head_face,
                rigid_classes=("angle-home",) if one_leg or weld else (),
                note=(label or "bolted portal of 12.7 mm 6061 plates") + (f"; walls {t:.2f} mm {wm['label']}, head plate {head_t:.1f} mm 6061" if (tw or wmat) else "")
                     + f": side walls at x -{xn:.0f}/+{xw:.0f}, back wall at y {yb:.0f}, {zt0 - zb:.0f} mm tall, "
                     "head plate on top; " + (f"front frame with a {front[1] - front[0]:.0f} x {front[3] - front[2]:.0f} opening" if front else "front open")
                     + ("; 200 x 220 openings in the side walls" if slots else "") + ("; head-plate notch" if notch else "")
                     + (f"; feet: {nbrk} bolted brackets a wall on the bench (joints)" + (f", {foot_l:.0f} mm long" if foot_l else "") if brackets else "; feet bolted to the bench (one joint a wall)" if feet_joints else "; feet held")
                     + (f"; plates 1 mm apart, joined only by {edges} angles an edge (each a member)" if edges else "")
                     + ("; angles where angle_layout() puts them (2 under the head plate on the -x wall, clear of the notch), 50.8 x 50.8 x 100 mm blocks with the angles' mass" if layout else "")
                     + ("; one spring set an angle (its home leg held stiff)" if one_leg else "; both legs of every angle are joints" if edges else "")
                     + mk_note)


# FT-1's frame (ft_model.build('FT-1')) has the lens axis at (0, -30) and the bench top at z -272.6; the box body spans
# x -231.2..175.2, y -107.4..197.4 (its hinge axis at y 188.0), and the head's input-mirror block and its mount reach
# x -233.0 and hang to z 340.7 under x -233..-110, y -105..-15. In this script's frame (axis at the origin) that puts
# the walls' inner faces at x -248 and +190 (15 mm clear of the box and the mirror mount), the back wall at y 245
# (17 mm behind the box), the bench at z -272.6, and the notch at x -238..-105, y -80..20.
FT1_PORTAL_V1 = dict(xn=248.0, xw=190.0, yb=257.7, yf=-150.0, zb=-272.6, notch=(-238.0, -105.0, -80.0, 20.0))
# v2 (fit_checks.py, 2026-12-12): v1's back wall met what FT-1 hangs on the box's back wall (the enclosure fan to y 254.7,
# the glands, the exhaust bulkhead) and the +x wall the dump water-line glands (to x 197.2), so the back wall's inner
# face moves to FT-1 y 260 (290 here) and the +x wall's to x 205; the bench items behind the box (the trace O2
# analyzer and its valve, the OX-6 stand, the G-06 transmitter) move beside the portal, and the exhaust line and
# cables pass through holes in the back wall.
FT1_PORTAL = dict(xn=248.0, xw=205.0, yb=302.7, yf=-150.0, zb=-272.6, notch=(-238.0, -105.0, -80.0, 20.0))
# The front frame's opening (x0, x1, z0, z1): 70 mm stiles, a bottom rail to z -150 (the box's floor is at -64.6) and a
# 50 mm top rail under the head plate (z 284..334). FT-1's raking light from -y (MON3, x -15..15, z 64..118) passes
# through it, and the operator reaches the lid and the box's front over it, as with FT-1's gantry.
FT1_FRONT_OPENING = (-178.0, 135.0, -150.0, 284.0)


ANG_LEG, ANG_T, ANG_L = 50.8, 6.35, 100.0           # the portal's angles: 2 x 2 x 1/4 in. aluminum, 100 mm long
MK09W = ((-139.0, -100.0, 28.0, 127.0), 120.0, True)   # a stiffer head flange: 4 gussets 120 mm deep, welded to it
# the same and 2 more beside the head, 100 mm deep; the outer one at y 28 moved to y 48 (FT-1's own full gusset is at
# script y 52): in FT-1's model the input stack's rail and the head's DB-9 plug reach y 37 (fit_checks.py flange)
MK09W2 = ((-139.0, -100.0, 48.0, 127.0), 120.0, True, (-95.0, 80.0), 100.0)
# the same at the head's real position, with the plugs' window (y -8.4..47.3 at the top). Its outer gusset at y 48 stood
# 0.7 mm from the window's edge, too close to weld, and the first _mk09w2r runs with it there returned an erratic
# one-leg mode; here it stands at y 54 (54..66), 6.7 mm from the window, still clear of FT-1's parts (fit_checks.py
# flange). This is the drawn flange (cad/head_flange.py): 72.4 / 89.9 / 113.3 Hz one leg, 40.6 / 58.4 / 84.4 both legs
# (3/8 in. aluminum walls, 12 mm mesh); 70.9 / 90.5 / 118.2 one leg on the 1/4 in. steel walls (14 mm)
MK09W2R = ((-139.0, -100.0, 54.0, 127.0), 120.0, True, (-95.0, 80.0), 100.0, True)
FOOT_N, FOOT_L = 5, 80.0        # the design's feet: five 80 mm foot angles a wall (four 100 mm ones gave 58.8 Hz with both legs sprung)


def angle_layout(xn, xw, yb, yf, zb, zt0, t, notch=None, slot=(-100.0, 100.0, -40.0, 180.0), n=3, nfeet=FOOT_N, gap=60.0, foot_l=FOOT_L):
    """Where the portal's angles go, in frame_fea's frame (lens axis at the origin): the one layout the FEA blocks, the
    CAD fit check (fit_checks.py) and the plates' screw holes (cad/portal_plates.py) share. Inside corners: n angles at
    each of the four vertical corners, kept off the side walls' feedthrough openings (slot: y0, y1, z0, z1); under the
    head plate: n angles along each wall, kept 60 mm from the corners, and on the -x wall clear of the head plate's
    notch for the input-mirror block (only the angles that fit there); outside at the feet: nfeet angles foot_l long a
    wall (five 80 mm ones fit along a 453 mm wall with 11 mm between them; five 100 mm ones would overlap). Returns
    lists of dicts: corner (side, end, zc), head (wall, c: y for the side walls, x for the back and front), foot
    (wall, c, l). Raises ValueError if two angles on one wall would overlap."""
    yib, yif = yb - t, yf + t                       # the back wall's and the front frame's inner faces
    L2 = ANG_L / 2.0
    corner = []
    for side in ("-x", "+x"):
        for end, yin in (("back", yib), ("front", yif)):
            legy = (yin - ANG_LEG, yin) if end == "back" else (yin, yin + ANG_LEG)
            zs = list(np.linspace(zb + 100.0, zt0 - 100.0, n))
            if slot and legy[1] > slot[0] and legy[0] < slot[1]:
                # the side-wall leg would cross the feedthrough opening's height: move those angles below or above it
                lo, hi = slot[2] - L2, slot[3] + L2
                free_lo = [z for z in zs if z <= lo]
                free_hi = [z for z in zs if z >= hi]
                k = n - len(free_lo) - len(free_hi)
                below = [lo - i * (ANG_L + 5.0) for i in range(n)]
                zs = sorted(set(free_hi + sorted(below[:max(1, k + len(free_lo))], reverse=False)))[-n:]
                zs = sorted(zs)
            corner += [dict(side=side, end=end, zc=float(z)) for z in zs]
    head = []
    span_y = (yif + gap + L2, yib - gap - L2)
    even = list(np.linspace(span_y[0], span_y[1], n))
    cs_nx = list(even)
    if notch:
        ny0, ny1 = notch[2] - 10.0, notch[3] + 10.0         # the notch's y range with a bolt-hole margin
        cs_nx = [c for c in even if c + L2 <= ny0 or c - L2 >= ny1]
        if len(cs_nx) < 2:                                  # pack what fits behind the notch
            c0 = max(ny1 + L2, span_y[0])
            cs_nx = [c for c in (c0, c0 + ANG_L + 3.0) if c <= span_y[1] + 2.0]
    # the +x wall takes the -x wall's positions plus any evenly spaced one that clears them, so both side walls share
    # one hole pattern (one part, quantity 2, at the plate cutter) and the +x wall keeps its angle near the front
    cs_px = sorted(cs_nx + [c for c in even if all(abs(c - d) > ANG_L + 3.0 for d in cs_nx)])
    head += [dict(wall="-x", c=float(c)) for c in cs_nx] + [dict(wall="+x", c=float(c)) for c in cs_px]
    span_x = (-xn + ANG_LEG + 5.0 + L2, xw - ANG_LEG - 5.0 - L2)
    for wall in ("back", "front"):
        head += [dict(wall=wall, c=float(c)) for c in np.linspace(span_x[0], span_x[1], n)]
    foot = []
    fl = foot_l or ANG_L                            # the foot angles' length
    F2 = fl / 2.0
    for wall in ("-x", "+x"):
        foot += [dict(wall=wall, c=float(c), l=fl) for c in np.linspace(yf + F2 + 5.0, yb - F2 - 5.0, nfeet)]
    for wall in ("back", "front"):
        foot += [dict(wall=wall, c=float(c), l=fl) for c in np.linspace(-xn + F2 + 5.0, xw - F2 - 5.0, nfeet)]
    groups = {}
    for a in corner:
        groups.setdefault(("corner", a["side"], a["end"]), []).append(a["zc"])
    for kind, lst in (("head", head), ("foot", foot)):
        for a in lst:
            groups.setdefault((kind, a["wall"]), []).append(a["c"])
    for key, cs in groups.items():
        cs = sorted(cs)
        ln = fl if key[0] == "foot" else ANG_L
        if any(b - a < ln for a, b in zip(cs, cs[1:])):
            raise ValueError(f"angle_layout: {key} angles overlap at {[round(c, 1) for c in cs]} ({ln:.0f} mm angles)")
    return dict(corner=corner, head=head, foot=foot)


# an angle drawn as a solid ANG_LEG x ANG_LEG block (its legs' contact faces), its density scaled to the angle's mass
ANGLE_BLOCK_MAT = dict(E=68.9e3, nu=0.33, rho=2700.0 * (2 * ANG_LEG * ANG_T - ANG_T ** 2) / ANG_LEG ** 2, sy=276.0, su=310.0,
                       label="6061 angle as a solid block, density scaled to the angle's mass")


def angle_blocks(lay, xn, xw, yb, yf, zb, zt0, t):
    """The layout's angles as (name, solid) blocks in frame_fea's frame: corner and head angles inside, foot angles
    outside on the bench (z = zb). Names carry the wall each angle sits on for geo_plate_portal's one_leg."""
    A, L2 = ANG_LEG, ANG_L / 2.0
    yib, yif = yb - t, yf + t
    out = []
    for a in lay["corner"]:
        xa = (-xn, -xn + A) if a["side"] == "-x" else (xw - A, xw)
        ya = (yib - A, yib) if a["end"] == "back" else (yif, yif + A)
        out.append((f"edge angle {a['side']}/{a['end']} z{a['zc']:.0f}", box(xa[0], xa[1], ya[0], ya[1], a["zc"] - L2, a["zc"] + L2)))
    for a in lay["head"]:
        c = a["c"]
        if a["wall"] == "-x":
            b = box(-xn, -xn + A, c - L2, c + L2, zt0 - A, zt0)
        elif a["wall"] == "+x":
            b = box(xw - A, xw, c - L2, c + L2, zt0 - A, zt0)
        elif a["wall"] == "back":
            b = box(c - L2, c + L2, yib - A, yib, zt0 - A, zt0)
        else:
            b = box(c - L2, c + L2, yif, yif + A, zt0 - A, zt0)
        out.append((f"head angle {a['wall']} {'y' if a['wall'] in ('-x', '+x') else 'x'}{c:.0f}", b))
    for a in lay["foot"]:
        c, F2 = a["c"], a.get("l", ANG_L) / 2.0
        if a["wall"] == "-x":
            b = box(-xn - t - A, -xn - t, c - F2, c + F2, zb, zb + A)
        elif a["wall"] == "+x":
            b = box(xw + t, xw + t + A, c - F2, c + F2, zb, zb + A)
        elif a["wall"] == "back":
            b = box(c - F2, c + F2, yb, yb + A, zb, zb + A)
        else:
            b = box(c - F2, c + F2, yf - A, yf, zb, zb + A)
        out.append((f"foot bracket {a['wall']} {'y' if a['wall'] in ('-x', '+x') else 'x'}{c:.0f}", b))
    return out


def geo_nema_upright(W=508.0, H=406.0, D=305.0, t_true=1.9, t_eq=3.8, e_scale=None, z_top=165.0, tp=12.7):
    """A stock 304 NEMA 4X box standing upright (door at the front, -y, not counted: a gasketed door carries no shear),
    a 12.7 mm 6061 stiffener plate bolted on its top wall (both drilled for the window), and FT-1V's closed riser (four
    12.7 mm 6061 walls, 260 x 220 mm) with the head plate on top. The 1.9 mm walls are meshed t_eq thick with E and
    density scaled by t_true / t_eq (membrane stiffness and mass kept; bending stiffness then (t_eq / t_true)^2 too high),
    or with e_scale given explicitly for the bending-matched bound. The box and its top plate are one bonded member
    (the plate bolted at a close pitch); the floor is held (bolted to a rigid bench)."""
    ss = S.MAT["ss304"]
    al = S.MAT["al6061"]
    es = (t_true / t_eq) if e_scale is None else e_scale
    wall = dict(ss, E=ss["E"] * es, rho=ss["rho"] * t_true / t_eq)
    z0 = z_top - H
    outer = box(-W / 2, W / 2, -D / 2, D / 2, z0, z_top)
    inner = box(-W / 2 + t_eq, W / 2 - t_eq, -D / 2 - 1.0, D / 2 - t_eq, z0 + t_eq, z_top - t_eq)    # front face open
    shell = outer.cut(inner).cut(cq.Solid.makeCylinder(47.0, t_eq + 2, cq.Vector(0, 0, z_top - t_eq - 1)))
    top = box(-W / 2, W / 2, -D / 2, D / 2, z_top, z_top + tp).cut(cq.Solid.makeCylinder(47.0, tp + 2, cq.Vector(0, 0, z_top - 1)))
    zr0 = z_top + tp
    zt0 = Z_HB - 12.7
    Wr, Dr, tr = 260.0, 220.0, 12.7
    walls = [("wall -x", box(-Wr / 2, -Wr / 2 + tr, -Dr / 2, Dr / 2, zr0, zt0)), ("wall +x", box(Wr / 2 - tr, Wr / 2, -Dr / 2, Dr / 2, zr0, zt0)),
             ("wall -y", box(-Wr / 2 + tr, Wr / 2 - tr, -Dr / 2, -Dr / 2 + tr, zr0, zt0)), ("wall +y", box(-Wr / 2 + tr, Wr / 2 - tr, Dr / 2 - tr, Dr / 2, zr0, zt0))]
    hp = box(-Wr / 2, Wr / 2, -Dr / 2, Dr / 2, zt0, Z_HB).cut(cq.Solid.makeCylinder(62.5, 16.0, cq.Vector(0, 0, zt0 - 1)))
    G = [dict(name="NEMA box (upright, door open) + 12.7 mm top plate, bonded", kind="box", bodies=[("box", shell), ("top plate", top)], mats=[wall, al],
              env=("box", (-W / 2, W / 2, -D / 2, D / 2, z0, z_top + tp)))]
    G += [dict(name=f"riser {n}", kind="mount", bodies=[(n, w)], mats=[al], env=("box", tuple(_bb(w)))) for n, w in walls]
    G.append(dict(name="head plate", kind="mount", bodies=[("head plate", hp)], mats=[al], env=("box", tuple(_bb(hp)))))
    return dict(G=G, held=[], posts=[], head=head_data(), feet_z=z0, feet_box=(-W / 2, W / 2, -D / 2, D / 2), head_group=len(G) - 1,
                note=f"stock {W / 25.4:.0f}x{H / 25.4:.0f}x{D / 25.4:.0f} in. box upright, {t_true} mm walls as {t_eq} mm with E x {es:.3f}; 12.7 mm top plate; closed riser 260 x 220")


def _tube_y(x0, x1, y0, y1, z0, z1, t):
    b = box(x0, x1, y0, y1, z0, z1)
    return b.cut(box(x0 + t, x1 - t, y0 - 1, y1 + 1, z0 + t, z1 - t))


def _wall_for(w, h, I):
    """Wall t of a w x h rectangular tube with second moment I about the axis parallel to w."""
    lo, hi = 0.3, min(w, h) / 2 - 0.1
    for _ in range(60):
        t = (lo + hi) / 2
        Ii = (w * h ** 3 - (w - 2 * t) * (h - 2 * t) ** 3) / 12
        lo, hi = (t, hi) if Ii < I else (lo, t)
    return t


def head_nodes(m, geo):
    """The head plate's top face (z = Z_HB) under the head's footprint, outside the lens bore; or, with an MK-09a-style
    flange (geo['head_face']), the flange's face under the head's entrance face, outside the turret bore."""
    hf = geo.get("head_face")
    if hf:
        (ya, yb_), (za, zb_), (yc, hw, zn) = hf["y"], hf["z"], hf["notch"]
        return S.nodes_on(m, S.surfaces(m, S.planar("x", hf["x"])),
                          lambda q: (q[:, 1] >= ya) & (q[:, 1] <= yb_) & (q[:, 2] >= za) & (q[:, 2] <= zb_)
                          & ~((np.abs(q[:, 1] - yc) < hw + 1.0) & (q[:, 2] < zn + 1.0)))
    x0, x1, y0, y1 = geo["head"]["foot_box"]
    ids = S.nodes_on(m, S.surfaces(m, S.planar("z", Z_HB)),
                     lambda q: (q[:, 0] >= x0) & (q[:, 0] <= x1) & (q[:, 1] >= y0) & (q[:, 1] <= y1) & (np.hypot(q[:, 0], q[:, 1]) > 63.0))
    return ids


def feet_nodes(m, geo):
    x0, x1, y0, y1 = geo["feet_box"]
    ids = S.nodes_on(m, S.surfaces(m, S.planar("z", geo["feet_z"])),
                     lambda q: (q[:, 0] >= x0 - 8) & (q[:, 0] <= x1 + 8) & (q[:, 1] >= y0 - 8) & (q[:, 1] <= y1 + 8))
    return {0: ids}


def run(geom, hmax=10.0, which=("soft", "middle", "stiff", "plate_edge", "rigid"), fullhead=(False, True)):
    geo = {"cube_riser": geo_cube_riser, "cube_boxriser": geo_cube_boxriser, "panel_box": lambda: geo_panel_box(True), "panel_open": lambda: geo_panel_box(False),
           "plate_portal": geo_plate_portal, "plate_portal_slots": lambda: geo_plate_portal(slots=True),
           "plate_portal_feet": lambda: geo_plate_portal(slots=True, feet_joints=True),
           "portal_ft1": lambda: geo_plate_portal(slots=True, feet_joints=True, label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_brk": lambda: geo_plate_portal(slots=True, brackets=True, label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1v1_brk": lambda: geo_plate_portal(slots=True, brackets=True, label="bolted plate portal, v1 position", **FT1_PORTAL_V1),
           "portal_ft1_held": lambda: geo_plate_portal(slots=True, feet_joints=False, label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           # cheaper walls under the same 12.7 mm 6061 head plate: 1/4 in. or 3/16 in. mild steel, or 3/8 in. 6061
           "portal_ft1_front5_st6": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=6.35, wmat=MILD_STEEL,
                                                             label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_st5": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=4.76, wmat=MILD_STEEL,
                                                             label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_al10_e2": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=9.53, edges=2,
                                                                 label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_al10_e3": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=9.53, edges=3,
                                                                 label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_al10_e2j": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=9.53, edges=2, one_leg=True,
                                                                  label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_st6_e2j": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=6.35, wmat=MILD_STEEL, edges=2,
                                                                 one_leg=True, label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_al10_e3j": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=9.53, edges=3, one_leg=True,
                                                                  label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_st6_e2": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=6.35, wmat=MILD_STEEL, edges=2,
                                                                label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_st6_e3j": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=6.35, wmat=MILD_STEEL, edges=3,
                                                                 one_leg=True, label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_st6_e3": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=6.35, wmat=MILD_STEEL, edges=3,
                                                                label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front4_al10_L3j": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=4, tw=9.53, edges=3, one_leg=True,
                                                                  layout=True, label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front4_al10_L3": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=4, tw=9.53, edges=3,
                                                                 layout=True, label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_al10_L3j_f80": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=9.53, edges=3, one_leg=True,
                                                                      layout=True, foot_l=80.0, label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_al10_L3_f80": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=9.53, edges=3,
                                                                     layout=True, foot_l=80.0, label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_st6_L3j_f80": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=6.35, wmat=MILD_STEEL, edges=3,
                                                                     one_leg=True, layout=True, foot_l=80.0, label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_st6_L3_f80": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=6.35, wmat=MILD_STEEL, edges=3,
                                                                    layout=True, foot_l=80.0, label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_al10_L3j_f80_mk09w2r": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=9.53, edges=3,
                                                                              one_leg=True, layout=True, foot_l=80.0, mk09=MK09W2R,
                                                                              label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_al10_L3_f80_mk09w2r": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=9.53, edges=3,
                                                                             layout=True, foot_l=80.0, mk09=MK09W2R,
                                                                             label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_st6_L3j_f80_mk09w2": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=6.35, wmat=MILD_STEEL,
                                                                            edges=3, one_leg=True, layout=True, foot_l=80.0, mk09=MK09W2,
                                                                            label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_st6_L3j_f80_mk09w2r": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=6.35, wmat=MILD_STEEL,
                                                                             edges=3, one_leg=True, layout=True, foot_l=80.0, mk09=MK09W2R,
                                                                             label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_st6_L3_f80_mk09w2": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=6.35, wmat=MILD_STEEL,
                                                                           edges=3, layout=True, foot_l=80.0, mk09=MK09W2,
                                                                           label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_al10_L3j_f80_mk09": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=9.53, edges=3,
                                                                           one_leg=True, layout=True, foot_l=80.0, mk09=True,
                                                                           label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_al10_L3_f80_mk09": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=9.53, edges=3,
                                                                          layout=True, foot_l=80.0, mk09=True,
                                                                          label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_al10_L3j_f80_mk09w": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=9.53, edges=3,
                                                                            one_leg=True, layout=True, foot_l=80.0, mk09=MK09W,
                                                                            label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_al10_L3_f80_mk09w": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=9.53, edges=3,
                                                                           layout=True, foot_l=80.0, mk09=MK09W,
                                                                           label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_al10_L3j_f80_mk09w2": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=9.53, edges=3,
                                                                             one_leg=True, layout=True, foot_l=80.0, mk09=MK09W2,
                                                                             label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_al10_L3_f80_mk09w2": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=9.53, edges=3,
                                                                            layout=True, foot_l=80.0, mk09=MK09W2,
                                                                            label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front4_st6_L3j": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=4, tw=6.35, wmat=MILD_STEEL, edges=3,
                                                                 one_leg=True, layout=True, label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front4_st6_L3": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=4, tw=6.35, wmat=MILD_STEEL, edges=3,
                                                                layout=True, label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front5_al10": lambda: geo_plate_portal(slots=True, brackets=True, front=FT1_FRONT_OPENING, nbrk=5, tw=9.53,
                                                              label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "portal_ft1_front_held": lambda: geo_plate_portal(slots=True, feet_joints=False, front=FT1_FRONT_OPENING, label="bolted plate portal at FT-1's real positions", **FT1_PORTAL),
           "nema_upright": geo_nema_upright, "nema_upright_bend": lambda: geo_nema_upright(e_scale=(1.9 / 3.8) ** 3),
           "nema_upright10": lambda: geo_nema_upright(D=254.0), "nema_upright10_bend": lambda: geo_nema_upright(D=254.0, e_scale=(1.9 / 3.8) ** 3)}[geom]()
    J.geo_cache["geo"] = geo
    m, mats = J.mesh_model(geo, hmax, False, f"{geom}_h{hmax:g}")
    foot = head_nodes(m, geo)
    feet = feet_nodes(m, geo)
    print(f"  head nodes {len(foot)}, feet nodes {len(feet[0])}")
    excl = np.union1d(foot, feet[0])
    joints = J.find_joints(m, geo, excl)
    home = geo.get("home") or {}
    for j in joints:                                   # an angle's leg on its home plate (geo_plate_portal one_leg)
        na, nb = geo["G"][j["a"]]["name"], geo["G"][j["b"]]["name"]
        if home.get(na) == nb or home.get(nb) == na:
            j["cls"] = "angle-home"
    if home:
        print(f"  {sum(j['cls'] == 'angle-home' for j in joints)} angle legs held stiff, {sum(j['cls'] != 'angle-home' for j in joints)} joints sprung")
    R = json.loads(JSON.read_text()) if JSON.exists() else {}
    base_mass = S.HEAD["mass"]
    for fh in fullhead:
        S.HEAD["mass"] = base_mass + (FULLHEAD_EXTRA if fh else 0.0)
        for cn in which:
            key = f"{geom}_{cn}_{'fullhead' if fh else 'head'}_h{hmax:g}"
            t0 = time.time()
            case = dict(CASES[cn])
            if geo.get("rigid_classes"):                     # continuous members split only for the joint search
                case["kr_by"] = {**case.get("kr_by", {}), **{c: J.STIFF for c in geo["rigid_classes"]}}
                case["kt_by"] = {**case.get("kt_by", {}), **{c: J.STIFF_T for c in geo["rigid_classes"]}}
            r = J.modal(key, m, mats, foot, feet, joints, case, True)
            r.update(geometry=geom, joints_case=cn, kr_N_mm_per_rad=CASES[cn]["kr"], kt_N_per_mm=CASES[cn]["kt"],
                     head_kg=S.HEAD["mass"] + S.LENS["mass"], hmax=hmax, n_joints=len(joints),
                     joints=[dict(name=j["name"], cls=j["cls"]) for j in joints], note=geo["note"],
                     utc=time.strftime("%Y-%m-%d %H:%M", time.gmtime()), status="simulated (CalculiX 2.21, ft_joints.py joint model)")
            R = json.loads(JSON.read_text()) if JSON.exists() else {}      # re-read: another run may have written meanwhile
            R[key] = r
            JSON.write_text(json.dumps(R, indent=1, default=float))
            print(f"  {key}: {r['freqs_hz'][:3]} ({time.time() - t0:.0f} s)", flush=True)
    S.HEAD["mass"] = base_mass
    write_md(R)


def write_md(R):
    L = ["# Head-mount first natural frequency per architecture (CalculiX, the repo's joint model)", "",
         "Written by [`../sim/frame_fea.py`](../sim/frame_fea.py), which reuses "
         "[`ft_joints.py`](../../../fast-track/analysis/fea/ft_joints.py) unchanged. Status: simulated. The 60 Hz minimum is the repo's.", "",
         "| Run | Geometry | Joints (kr N·mm/rad, kt N/mm) | Head + lens (kg) | Modes 1-3 (Hz) | Mode 1 moves the head along | Joints found |",
         "|---|---|---|---:|---|---|---:|"]
    for k, r in sorted(R.items()):
        modes = [m for m in r.get("modes", []) if m["f_hz"] > 1.0]       # a mode under 1 Hz is a solver artifact; dropped
        fs = [f for f in r["freqs_hz"] if f > 1.0]
        m1 = modes[0] if modes else {}
        drop = " (a 0 Hz solver mode dropped)" if len(fs) < len(r["freqs_hz"]) else ""
        L.append(f"| `{k}` | {r['note']} | {r['joints_case']} ({r['kr_N_mm_per_rad']:.0e}, {r['kt_N_per_mm']:.0e}) | {r['head_kg']:.2f} | "
                 f"{', '.join(f'{f:.1f}' for f in fs[:3])}{drop} | {m1.get('dominant_head_axis', '')} | {r['n_joints']} |")
    (OUT / "frame_fea.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    g = sys.argv[1]
    h = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0
    w = tuple(sys.argv[3].split(",")) if len(sys.argv) > 3 else ("soft", "middle", "stiff", "plate_edge", "rigid")
    OUT.mkdir(parents=True, exist_ok=True)
    run(g, h, w)
