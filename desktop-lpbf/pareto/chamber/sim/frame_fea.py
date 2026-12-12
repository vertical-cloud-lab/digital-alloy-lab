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
    """The head plate's top face (z = Z_HB) under the head's footprint, outside the lens bore."""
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
    geo = {"cube_riser": geo_cube_riser, "cube_boxriser": geo_cube_boxriser, "panel_box": lambda: geo_panel_box(True), "panel_open": lambda: geo_panel_box(False)}[geom]()
    J.geo_cache["geo"] = geo
    m, mats = J.mesh_model(geo, hmax, False, f"{geom}_h{hmax:g}")
    foot = head_nodes(m, geo)
    feet = feet_nodes(m, geo)
    print(f"  head nodes {len(foot)}, feet nodes {len(feet[0])}")
    excl = np.union1d(foot, feet[0])
    joints = J.find_joints(m, geo, excl)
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
        m1 = r["modes"][0] if r.get("modes") else {}
        L.append(f"| `{k}` | {r['note']} | {r['joints_case']} ({r['kr_N_mm_per_rad']:.0e}, {r['kt_N_per_mm']:.0e}) | {r['head_kg']:.2f} | "
                 f"{', '.join(f'{f:.1f}' for f in r['freqs_hz'][:3])} | {m1.get('dominant_head_axis', '')} | {r['n_joints']} |")
    (OUT / "frame_fea.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    g = sys.argv[1]
    h = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0
    w = tuple(sys.argv[3].split(",")) if len(sys.argv) > 3 else ("soft", "middle", "stiff", "plate_edge", "rigid")
    OUT.mkdir(parents=True, exist_ok=True)
    run(g, h, w)
