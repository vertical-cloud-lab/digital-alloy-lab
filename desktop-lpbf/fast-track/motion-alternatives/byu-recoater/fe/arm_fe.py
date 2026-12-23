#!/usr/bin/env python
"""The BYU arm's stiffness at the blade: CalculiX, by the base FE's method, with the BYU arm in place of the upright.

The base FE ([`pareto/bed-recoater/sim/fea/blade_fe.py`], issue 388) models the hopper-blade carrier on the Zaber's
carriage: the hopper (20 ga 304), the cord clamp, the arm, a 121 mm upright and its foot, all bonded, the carriage
rigid. It gives 11.0 µm/N (Ø40) and 16.8 µm/N (T3) of lift at the blade line. This script keeps its hopper, clamp,
mesh, materials and loads, and swaps the load path above the hopper for the BYU arm as drawn in `cad/byu_recoater.py`:

  T3 (MK-46): the arm bar (16 x 8) from the hopper's end wall back to a 60 mm riser (40 x 8), a gusset (8 x 22 x 22)
              under the bar at the riser, and the foot (50 x 32 x 8) on the kinematic seat;
  Ø40 (MK-47): the arm bar (16 x 8) straight back to the foot (no riser).

The seat's three balls are bonded into the foot; the foot is held at the three balls' footprints (r 2 mm on its
bottom face, all three directions), so the result is the arm's own compliance on a rigid seat. The seat's contacts
(six ball-on-pin Hertz contacts under the magnets' pull) are added after, from seat_compliance(). Bonded joints make
both numbers lower bounds, as in the base FE.

Run:  python arm_fe.py [t3|d40|all]     (gmsh and ccx on PATH; work files in /tmp/byu-arm-fea)
Output: ../out/arm_fe_<bed>.json and ../out/arm_fe.md
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import re
import subprocess
import sys

import gmsh
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "out"
WORK = pathlib.Path(os.environ.get("BYU_FE_WORK", "/tmp/byu-arm-fea"))
BASE_FE = HERE.parents[3] / "pareto" / "bed-recoater" / "sim" / "fea"
sys.path.insert(0, str(BASE_FE))
sys.path.insert(0, str(HERE.parent / "cad"))
import blade_fe as F  # noqa: E402  the base FE: hopper geometry, materials, element writer, result reader
import byu_recoater as B  # noqa: E402  the BYU CAD's constants (no geometry is built here)

BALL_R_FIX = 2.0        # mm, the footprint of each bonded ball held fixed
E_STEEL, NU_STEEL = 200e3, 0.30   # MPa: 440C balls on hardened steel pins (Hertz)
MAG_PULL_N = 46.0       # N, the two pot magnets at the 0.5 mm gap (estimate; K&J rates 54 N each at contact)
BASE_RESULT = {"t3": 16.76518230193906, "d40": None}   # µm/N mean lift, base FE (blade_t3.json; d40 read below)


def frame(bed):
    """The BYU arm in the base FE's frame: hopper x +-hl/2, y 0..hw, z up to hh (z as in the CAD)."""
    H = B.HOPPER[bed]
    dy = H["hw"] / 2 - H["hy"]            # local y = global y + dy (the hopper's -y wall at local 0)
    y_front = H["hy"] + H["hw"] / 2       # the arm's front end, global
    arm_z0 = H["hh"] - 8.0
    f0 = B.FOOT_Z0
    g = dict(dy=dy, foot=(-B.MOUNT_HX, B.MOUNT_HX, B.MOUNT_Y[0] + dy, B.MOUNT_Y[1] + dy, f0, f0 + 8.0))
    if bed == "t3":
        g["arm"] = (-8.0, 8.0, y_front + dy, B.MOUNT_Y[0] + 8.0 + dy, arm_z0, arm_z0 + 8.0)
        g["riser"] = (-20.0, 20.0, B.MOUNT_Y[0] + dy, B.MOUNT_Y[0] + 8.0 + dy, f0 + 8.0, arm_z0 + 8.0)
        g["gusset"] = (-4.0, 4.0, B.MOUNT_Y[0] - 22.0 + dy, B.MOUNT_Y[0] + dy, arm_z0 - 22.0, arm_z0)
    else:                                  # the Ø40 arm sits level with the foot; drawn 0.03 mm lower, taken level here
        g["arm"] = (-8.0, 8.0, y_front + dy, B.MOUNT_Y[0] + dy, f0, f0 + 8.0)
    g["balls"] = [(B.KIN_R * math.cos(math.radians(a)), B.KIN_YC + B.KIN_R * math.sin(math.radians(a)) + dy)
                  for a in (90.0, 210.0, 330.0)]
    g["seat_center_y"] = B.KIN_YC + dy
    g["z_fix"] = f0
    return g


def build(bed, h_sheet=1.0, h_solid=3.0):
    b = F.BEDS[bed]
    g = frame(bed)
    hl, hw, hh, vz = b["hl"], b["hw"], b["hh"], b["vz"]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("byu_" + bed)
    occ = gmsh.model.occ

    def prism(pts, y0, y1):                # as in the base FE
        ps = [occ.addPoint(x, y0, z) for x, z in pts]
        ls = [occ.addLine(ps[i], ps[(i + 1) % len(ps)]) for i in range(len(ps))]
        s = occ.addPlaneSurface([occ.addCurveLoop(ls)])
        return occ.extrude([(2, s)], 0, y1 - y0, 0)[1][1]

    t = F.T_SHEET
    out_pts = [(-hl / 2, hh), (-hl / 2, vz), (-b["slit"] / 2 - 1.0, 2.0), (b["slit"] / 2 + 1.0, 2.0), (hl / 2, vz),
               (hl / 2, hh)]
    in_pts = [(-hl / 2 + t, hh + 1), (-hl / 2 + t, vz + 0.4), (-b["slit"] / 2 - 0.6, 2.0 + t),
              (b["slit"] / 2 + 0.6, 2.0 + t), (hl / 2 - t, vz + 0.4), (hl / 2 - t, hh + 1)]
    hop, _ = occ.cut([(3, prism(out_pts, 0.0, hw))], [(3, prism(in_pts, t, hw - t))])
    hop, _ = occ.cut(hop, [(3, occ.addBox(-b["slit"] / 2, t, 0.0, b["slit"], hw - 2 * t, 4.0))])
    occ.addBox(-hl / 2 - 4.0, 0.0, 3.0, 4.0, hw, b["clamp_top"] - 3.0)          # the cord clamp on wall A
    for key in ("arm", "riser", "gusset", "foot"):
        if key in g:
            x0, x1, y0, y1, z0, z1 = g[key]
            occ.addBox(x0, y0, z0, x1 - x0, y1 - y0, z1 - z0)
    occ.synchronize()
    allv = occ.getEntities(3)
    occ.fragment(allv[:1], allv[1:])
    occ.synchronize()
    ss, al = [], []
    for v in [v[1] for v in occ.getEntities(3)]:
        x, y, z = occ.getCenterOfMass(3, v)
        bb = occ.getBoundingBox(3, v)
        thin = min(bb[3] - bb[0], bb[4] - bb[1], bb[5] - bb[2]) < 1.5 or (0 < y < hw and -hl / 2 < x < hl / 2)
        (ss if (0 <= y <= hw and x > -hl / 2 - 0.01 and thin) else al).append(v)
    gmsh.model.addPhysicalGroup(3, ss, name="SS")
    gmsh.model.addPhysicalGroup(3, al, name="AL")
    gmsh.option.setNumber("Mesh.MeshSizeMax", h_solid)
    gmsh.option.setNumber("Mesh.MeshSizeMin", 0.3)
    fld = gmsh.model.mesh.field
    bf = fld.add("Box")
    for k, v in (("VIn", h_sheet), ("VOut", h_solid), ("XMin", -hl / 2 - 0.5), ("XMax", hl / 2 + 0.5),
                 ("YMin", -0.5), ("YMax", hw + 0.5), ("ZMin", -0.5), ("ZMax", hh + 0.5)):
        fld.setNumber(bf, k, v)
    # finer at the balls' footprints, so each holds a few dozen nodes
    balls = []
    for bx, by in g["balls"]:
        ball = fld.add("Ball")
        for k, v in (("Radius", 3.0), ("Thickness", 2.0), ("VIn", 0.6), ("VOut", h_solid), ("XCenter", bx),
                     ("YCenter", by), ("ZCenter", g["z_fix"])):
            fld.setNumber(ball, k, v)
        balls.append(ball)
    mn = fld.add("Min")
    fld.setNumbers(mn, "FieldsList", [bf] + balls)
    fld.setAsBackgroundMesh(mn)
    gmsh.option.setNumber("Mesh.ElementOrder", 2)
    gmsh.option.setNumber("Mesh.Algorithm3D", 1)
    gmsh.model.mesh.generate(3)
    nodes = gmsh.model.mesh.getNodes()
    tags, xyz = nodes[0], nodes[1].reshape(-1, 3)
    els = {}
    for name, vl in (("SS", ss), ("AL", al)):
        conn = []
        for v in vl:
            et, _etags, enodes = gmsh.model.mesh.getElements(3, v)
            for t_, n_ in zip(et, enodes):
                if t_ == 11:
                    conn.append(np.array(n_, dtype=np.int64).reshape(-1, 10))
        els[name] = np.vstack(conn) if conn else np.zeros((0, 10), dtype=np.int64)
    gmsh.finalize()
    return tags, xyz, els, b, g


def write_inp(path, tags, xyz, els, b, g, load_dir):
    hl = b["hl"]
    used = np.unique(np.concatenate([e.ravel() for e in els.values()]))
    idx = {int(t): i for i, t in enumerate(tags)}
    P = np.array([xyz[idx[int(t)]] for t in used])
    blade = used[(np.abs(P[:, 2] - 3.0) < 1e-6) & (P[:, 0] < -hl / 2 - 0.5) & (P[:, 0] > -hl / 2 - 3.5)]
    on_face = np.abs(P[:, 2] - g["z_fix"]) < 1e-6
    fix = []
    for bx, by in g["balls"]:
        sel = used[on_face & (np.hypot(P[:, 0] - bx, P[:, 1] - by) <= BALL_R_FIX)]
        fix.append(sel)
    L = ["*HEADING", "BYU recoater arm on a rigid seat", "*NODE"]
    L += [f"{int(t)}, {xyz[idx[int(t)]][0]:.6f}, {xyz[idx[int(t)]][1]:.6f}, {xyz[idx[int(t)]][2]:.6f}" for t in used]
    eid = 1
    ranges = {}
    for name, conn in els.items():
        if not len(conn):
            continue
        L.append(f"*ELEMENT, TYPE=C3D10, ELSET=E{name}")
        ranges[name] = (eid, eid + len(conn) - 1)
        for c in conn:
            L.append(f"{eid}, " + ", ".join(str(int(n)) for n in list(c[:8]) + [c[9], c[8]]))
            eid += 1
    allfix = np.concatenate(fix)
    L += ["*NSET, NSET=NFIX"] + [", ".join(str(int(n)) for n in allfix[i:i + 12]) for i in range(0, len(allfix), 12)]
    L += ["*NSET, NSET=NBLADE"] + [", ".join(str(int(n)) for n in blade[i:i + 12]) for i in range(0, len(blade), 12)]
    for name, (E, nu) in (("AL", F.MAT["al"]), ("SS", F.MAT["ss"])):
        L += [f"*MATERIAL, NAME={name}", "*ELASTIC", f"{E}, {nu}", f"*SOLID SECTION, ELSET=E{name}, MATERIAL={name}"]
    L += ["*BOUNDARY", "NFIX, 1, 3", "*STEP", "*STATIC", "*CLOAD"]
    f = 1.0 / len(blade)
    dof = {"x": 1, "z": 3}[load_dir]
    L += [f"{int(n)}, {dof}, {f:.8e}" for n in blade]
    L += ["*NODE PRINT, NSET=NBLADE", "U"]
    if load_dir == "x":                                    # stresses for the 50 N hit (linear: scale the 1 N case)
        L += ["*EL PRINT, ELSET=EAL", "S", "*EL PRINT, ELSET=ESS", "S"]
    L += ["*END STEP"]
    path.write_text("\n".join(L) + "\n")
    return len(blade), [int(len(s)) for s in fix], eid - 1, len(used), ranges


def read_stress(path):
    """Integration-point stresses from *EL PRINT S: rows (element, sxx, syy, szz, sxy, sxz, syz) in MPa per N."""
    rows = re.findall(r"^\s*(\d+)\s+\d+\s+([-\d.E+]+)\s+([-\d.E+]+)\s+([-\d.E+]+)\s+([-\d.E+]+)\s+([-\d.E+]+)"
                      r"\s+([-\d.E+]+)\s*$", path.read_text(), re.M)
    return np.array(rows, dtype=float)


def von_mises(S):
    sx, sy, sz, txy, txz, tyz = S.T
    return np.sqrt(0.5 * ((sx - sy) ** 2 + (sy - sz) ** 2 + (sz - sx) ** 2) + 3 * (txy ** 2 + txz ** 2 + tyz ** 2))


def hit_stresses(path, tags, xyz, els, ranges, g, force=50.0):
    """The 50 N hit along x at the blade with the seat jammed (the rigid seat of this model): von Mises in MPa, per
    material, everywhere and away from the fixed balls (5 mm), where a fixed patch's edge makes a false peak."""
    S = read_stress(path)
    if not len(S):
        return None
    idx = {int(t): i for i, t in enumerate(tags)}
    out = {}
    for name, (e0, e1) in ranges.items():
        m = (S[:, 0] >= e0) & (S[:, 0] <= e1)
        el = S[m, 0].astype(int) - e0
        vm = von_mises(S[m, 1:]) * force
        conn = els[name][el]
        cen = np.array([[xyz[idx[int(n)]] for n in c[:4]] for c in conn]).mean(axis=1)
        near = np.zeros(len(cen), dtype=bool)
        for bx, by in g["balls"]:
            near |= np.hypot(cen[:, 0] - bx, cen[:, 1] - by) < 5.0
        far = vm[~near]
        k = int(np.argmax(far)) if len(far) else None
        out[name] = dict(max_MPa=float(vm.max()), max_away_from_balls_MPa=float(far.max()) if len(far) else None,
                         p999_away_MPa=float(np.percentile(far, 99.9)) if len(far) else None,
                         where_max_away=[round(float(v), 1) for v in cen[~near][k]] if k is not None else None)
    return out


def seat_compliance(g, blade_y):
    """Lift at the blade per newton of upward force there, from the six ball-on-pin contacts (Hertz, model).

    Each ball sits on two Ø4 pins 5 mm apart (centers), so each contact's normal is 30 degrees from vertical. The
    magnets' pull (MAG_PULL_N) plus the arm's weight preload the contacts; Hertz stiffness is taken at that preload.
    A vertical force at the blade tips the arm about x: k_theta = sum(k_v * y_i^2) about the balls' centroid."""
    r_ball, r_pin = B.BALL_D / 2, B.PIN_D / 2
    sin_t = (B.PIN_GAP / 2) / (r_ball + r_pin)
    cos_t = math.sqrt(1 - sin_t ** 2)
    rx, ry = r_ball, 1.0 / (1.0 / r_ball + 1.0 / r_pin)     # ball on a cylinder: an elliptical contact
    re_ = math.sqrt(rx * ry) * 1e-3                         # m
    e_star = E_STEEL * 1e6 / (2 * (1 - NU_STEEL ** 2))      # Pa
    w_arm = 0.52 * 9.81                                     # the hopper with powder and the arm (estimate, requirements.py)
    fn = (MAG_PULL_N + w_arm) / 6 / cos_t                   # N per contact
    delta = (9 * fn ** 2 / (16 * e_star ** 2 * re_)) ** (1 / 3)
    k_n = 1.5 * fn / delta                                  # N/m, tangent stiffness of one contact
    k_v = 2 * k_n * cos_t ** 2                              # one ball, vertical
    ys = np.array([by for _bx, by in g["balls"]])
    yc = ys.mean()
    k_th = float(np.sum(k_v * (ys - yc) ** 2)) * 1e-6       # N·m/rad
    arm = (yc - blade_y) * 1e-3
    c = arm ** 2 / k_th + 1.0 / (3 * k_v)                   # m/N
    return dict(contact_N=fn, k_contact_N_per_um=k_n * 1e-6, k_ball_vertical_N_per_um=k_v * 1e-6,
                k_tilt_Nm_per_rad=k_th, blade_to_seat_mm=arm * 1e3, lift_um_per_N=c * 1e6)


def run(bed):
    WORK.mkdir(parents=True, exist_ok=True)
    tags, xyz, els, b, g = build(bed)
    res = dict(bed=bed, sheet_mm=F.T_SHEET, elements=int(sum(len(e) for e in els.values())),
               arm={k: v for k, v in g.items() if k in ("arm", "riser", "gusset", "foot")},
               balls_local_xy=g["balls"])
    for d in ("x", "z"):
        job = WORK / f"byu_arm_{bed}_{d}"
        nb, nf, ne, nn, ranges = write_inp(job.with_suffix(".inp"), tags, xyz, els, b, g, d)
        r = subprocess.run(["ccx", "-i", str(job)], cwd=WORK, capture_output=True, text=True, timeout=5400)
        U = F.read_dat(job.with_suffix(".dat"))
        if d == "x":
            res["hit_50N_x"] = hit_stresses(job.with_suffix(".dat"), tags, xyz, els, ranges, g)
        res[f"load_{d}"] = dict(blade_nodes=nb, fixed_nodes_per_ball=nf, elements=ne, nodes=nn,
                                ux_um_per_N_mean=float(1000 * U[:, 0].mean()),
                                uz_um_per_N_mean=float(1000 * U[:, 2].mean()),
                                ux_um_per_N_max=float(1000 * np.abs(U[:, 0]).max()),
                                uz_um_per_N_max=float(1000 * np.abs(U[:, 2]).max()),
                                ccx_ok="Job finished" in r.stdout)
    blade_y = b["hw"] / 2                                   # the load's center along the blade (local y)
    res["seat"] = seat_compliance(g, blade_y)
    res["total_lift_um_per_N_mean"] = res["load_z"]["uz_um_per_N_mean"] + res["seat"]["lift_um_per_N"]
    base = json.loads((BASE_FE / "out" / f"blade_{bed}.json").read_text())
    res["base_fe_lift_um_per_N_mean"] = base["load_z"]["uz_um_per_N_mean"]
    res["base_fe_lift_um_per_N_max"] = base["load_z"]["uz_um_per_N_max"]
    OUT.mkdir(exist_ok=True)
    (OUT / f"arm_fe_{bed}.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k not in ("arm", "balls_local_xy")}, indent=1), flush=True)
    return res


def report():
    rows = []
    for bed in ("t3", "d40"):
        p = OUT / f"arm_fe_{bed}.json"
        if p.exists():
            rows.append(json.loads(p.read_text()))
    L = ["# The BYU arm's stiffness at the blade (CalculiX, model)", "",
         "Written by [`../fe/arm_fe.py`](../fe/arm_fe.py). The base FE's hopper, clamp, mesh, materials and loads "
         "([`pareto/bed-recoater/sim/fea/blade_fe.py`](../../../../pareto/bed-recoater/sim/fea/blade_fe.py)), with the "
         "BYU arm in place of the upright, held at the seat's three balls. Bonded joints, so lower bounds on the "
         "compliance. 1 N spread along the blade line. The seat's contacts are added by Hertz (model, "
         "`seat_compliance()`).", "",
         "| bed | arm | lift, arm on a rigid seat: mean (max) µm/N | seat contacts µm/N | BYU total, mean µm/N | "
         "base FE (Zaber upright, carriage rigid): mean (max) µm/N | drag: back / lift µm/N |",
         "|---|---|---:|---:|---:|---:|---:|"]
    for r in rows:
        z, x = r["load_z"], r["load_x"]
        name = "MK-46 (60 mm riser)" if r["bed"] == "t3" else "MK-47 (no riser)"
        L.append(f"| {'T3' if r['bed'] == 't3' else 'Ø40'} | {name} | {z['uz_um_per_N_mean']:.1f} "
                 f"({z['uz_um_per_N_max']:.1f}) | {r['seat']['lift_um_per_N']:.1f} | "
                 f"**{r['total_lift_um_per_N_mean']:.1f}** | {r['base_fe_lift_um_per_N_mean']:.1f} "
                 f"({r['base_fe_lift_um_per_N_max']:.1f}) | {x['ux_um_per_N_mean']:.1f} / {x['uz_um_per_N_mean']:+.1f} |")
    hits = [r for r in rows if r.get("hit_50N_x")]
    if hits:
        L += ["", "**The 50 N hit along x at the blade, with the seat jammed** (this model's rigid seat; von Mises, "
              "MPa; the 1 N case scaled, linear). 6061-T6 yields at 276 MPa, 304 sheet at about 205 MPa (annealed, "
              "minimum).", "",
              "| bed | 6061 parts: max away from the balls (99.9th percentile) | where (x, y, z, mm, FE frame) | "
              "304 hopper sheet: max away from the balls (99.9th percentile) |", "|---|---:|---|---:|"]
        for r in hits:
            a, h = r["hit_50N_x"].get("AL", {}), r["hit_50N_x"].get("SS", {})
            L.append(f"| {'T3' if r['bed'] == 't3' else 'Ø40'} | {a.get('max_away_from_balls_MPa', 0):.0f} "
                     f"({a.get('p999_away_MPa', 0):.0f}) | {a.get('where_max_away')} | "
                     f"{h.get('max_away_from_balls_MPa', 0):.0f} ({h.get('p999_away_MPa', 0):.0f}) |")
    if rows:
        s = rows[0]["seat"]
        L += ["", f"- Seat (model): {s['contact_N']:.1f} N per contact from {MAG_PULL_N:.0f} N of magnet pull "
              f"(estimate) and the arm's weight; {s['k_contact_N_per_um']:.1f} N/µm per contact, "
              f"{s['k_ball_vertical_N_per_um']:.1f} N/µm per ball upright; {s['k_tilt_Nm_per_rad']:,.0f} N·m/rad in "
              f"tilt about x; the blade line's middle is {s['blade_to_seat_mm']:.1f} mm in front of the balls' "
              "centroid.",
              f"- Elements: {', '.join(str(r['elements']) for r in rows)} (quadratic tetrahedra); every run's "
              "`ccx_ok` is in the JSON."]
    (OUT / "arm_fe.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which != "report":
        for bed in (["t3", "d40"] if which == "all" else [which]):
            run(bed)
    report()
