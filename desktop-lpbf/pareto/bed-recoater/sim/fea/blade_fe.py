#!/usr/bin/env python
"""Recoater blade deflection per newton (issue 388): CalculiX on the hopper-blade carrier as drawn.

The carrier is the load path from the blade edge to the Zaber X-LSM carriage, in FT-1's CAD (fast-track/cad/ft_model.py,
'recoater' block): the bracket foot (40 x 40 x 6) on the carriage, the upright (40 x 8, from the carriage top to the arm),
the arm (16 wide x 8 tall, MK-08d 69 long on the Ø40 / MK-28d 54 long on the T3), the hopper (20 ga 304 sheet, 0.91 mm:
Ø40 20 x 46 x 35 tall; T3 30 x 57 x 95 tall, a V below z 30), hung from the arm by its end wall, and the 4 mm cord
clamp on wall A, down to the blade line 3 mm above the bed. All joints bonded (rivets and screws are softer, so these
are lower bounds on the compliance); the carriage is rigid (Zaber gives no stiffness for it). Quadratic tetrahedra.

Loads: 1 N spread along the blade line, along the stroke (x, the drag) and upward (z, the lift a raised edge gives).
Output: the blade line's mean and max displacement per newton (µm/N) in x and z, and the force that lifts it 30 µm.

Run:  python blade_fe.py [d40|t3|all]      (gmsh and ccx on PATH; work files in /tmp/pareto-fea)
"""
import json
import os
import pathlib
import re
import subprocess
import sys

import gmsh
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
WORK = pathlib.Path("/tmp/pareto-fea")
T_SHEET = 0.91
BEDS = {   # hopper (x, y, z top), V top, slit, arm length, upright height (carriage top -25.7 to the arm top), clamp top
    "d40": dict(hl=20.0, hw=46.0, hh=35.0, vz=6.0, slit=3.0, arm=69.0, z_car=-25.7, clamp_top=12.0),
    "t3": dict(hl=30.0, hw=57.0, hh=95.0, vz=30.0, slit=1.5, arm=54.0, z_car=-25.7, clamp_top=42.0),
}
MAT = {"al": (68900.0, 0.33), "ss": (193000.0, 0.29)}


def build(bed, h_sheet=1.0, h_solid=3.0):
    b = BEDS[bed]
    hl, hw, hh, vz = b["hl"], b["hw"], b["hh"], b["vz"]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add(bed)
    occ = gmsh.model.occ
    # hopper: outer shape = box (z vz..hh) + V (z 2..vz), y 0..hw; inner offset by the sheet; open top; slit at the bottom
    def prism(pts, y0, y1):
        ps = [occ.addPoint(x, y0, z) for x, z in pts]
        ls = [occ.addLine(ps[i], ps[(i + 1) % len(ps)]) for i in range(len(ps))]
        cl = occ.addCurveLoop(ls)
        s = occ.addPlaneSurface([cl])
        return occ.extrude([(2, s)], 0, y1 - y0, 0)[1][1]
    out_pts = [(-hl / 2, hh), (-hl / 2, vz), (-b["slit"] / 2 - 1.0, 2.0), (b["slit"] / 2 + 1.0, 2.0), (hl / 2, vz),
               (hl / 2, hh)]
    t = T_SHEET
    in_pts = [(-hl / 2 + t, hh + 1), (-hl / 2 + t, vz + 0.4), (-b["slit"] / 2 - 0.6, 2.0 + t),
              (b["slit"] / 2 + 0.6, 2.0 + t), (hl / 2 - t, vz + 0.4), (hl / 2 - t, hh + 1)]
    outer = prism(out_pts, 0.0, hw)
    inner = prism(in_pts, t, hw - t)
    hop, _ = occ.cut([(3, outer)], [(3, inner)])
    slit = occ.addBox(-b["slit"] / 2, t, 0.0, b["slit"], hw - 2 * t, 4.0)
    hop, _ = occ.cut(hop, [(3, slit)])
    # clamp on wall A (x = -hl/2), 4 mm thick, from z 3 to clamp_top, full length
    clamp = occ.addBox(-hl / 2 - 4.0, 0.0, 3.0, 4.0, hw, b["clamp_top"] - 3.0)
    # arm: x +-8, from the hopper's +y end wall (y = hw) to the upright, z hh-8..hh
    y_up = hw + b["arm"]
    arm = occ.addBox(-8.0, hw, hh - 8.0, 16.0, b["arm"], 8.0)
    up = occ.addBox(-20.0, y_up, b["z_car"] + 6.0, 40.0, 8.0, hh - b["z_car"] - 6.0)
    foot = occ.addBox(-20.0, y_up - 32.0, b["z_car"], 40.0, 40.0, 6.0)
    occ.synchronize()
    allv = occ.getEntities(3)
    frag, fmap = occ.fragment(allv[:1], allv[1:])
    occ.synchronize()
    vols = [v[1] for v in occ.getEntities(3)]
    # classify volumes by centre of mass: sheet (ss) vs aluminium
    ss, al = [], []
    for v in vols:
        x, y, z = occ.getCenterOfMass(3, v)
        bb = occ.getBoundingBox(3, v)
        thin = min(bb[3] - bb[0], bb[4] - bb[1], bb[5] - bb[2]) < 1.5 or (0 < y < hw and -hl / 2 < x < hl / 2)
        (ss if (0 <= y <= hw and x > -hl / 2 - 0.01 and thin) else al).append(v)
    gmsh.model.addPhysicalGroup(3, ss, name="SS")
    gmsh.model.addPhysicalGroup(3, al, name="AL")
    # mesh sizes: fine on the sheet
    gmsh.option.setNumber("Mesh.MeshSizeMax", h_solid)
    gmsh.option.setNumber("Mesh.MeshSizeMin", 0.3)
    f = gmsh.model.mesh.field
    box_f = f.add("Box")
    f.setNumber(box_f, "VIn", h_sheet)
    f.setNumber(box_f, "VOut", h_solid)
    f.setNumber(box_f, "XMin", -hl / 2 - 0.5)
    f.setNumber(box_f, "XMax", hl / 2 + 0.5)
    f.setNumber(box_f, "YMin", -0.5)
    f.setNumber(box_f, "YMax", hw + 0.5)
    f.setNumber(box_f, "ZMin", -0.5)
    f.setNumber(box_f, "ZMax", hh + 0.5)
    f.setAsBackgroundMesh(box_f)
    gmsh.option.setNumber("Mesh.ElementOrder", 2)
    gmsh.option.setNumber("Mesh.Algorithm3D", 1)
    gmsh.model.mesh.generate(3)
    nodes = gmsh.model.mesh.getNodes()
    tags, xyz = nodes[0], nodes[1].reshape(-1, 3)
    els = {}
    for name, vl in (("SS", ss), ("AL", al)):
        conn = []
        for v in vl:
            et, etags, enodes = gmsh.model.mesh.getElements(3, v)
            for t_, e_, n_ in zip(et, etags, enodes):
                if t_ == 11:                       # 10-node tetrahedron
                    conn.append(np.array(n_, dtype=np.int64).reshape(-1, 10))
        els[name] = np.vstack(conn) if conn else np.zeros((0, 10), dtype=np.int64)
    gmsh.finalize()
    return tags, xyz, els, b


def write_inp(path, tags, xyz, els, b, load_dir):
    hl, hw = b["hl"], b["hw"]
    used = np.unique(np.concatenate([e.ravel() for e in els.values()]))
    idx = {int(t): i for i, t in enumerate(tags)}
    P = np.array([xyz[idx[int(t)]] for t in used])
    # blade line: clamp bottom edge, x within 0.6 of -hl/2-2 (the cord's centre), z = 3
    sel = used[(np.abs(P[:, 2] - 3.0) < 1e-6) & (P[:, 0] < -hl / 2 - 0.5) & (P[:, 0] > -hl / 2 - 3.5)]
    fix = used[np.abs(P[:, 2] - b["z_car"]) < 1e-6]
    L = ["*HEADING", "recoater carrier", "*NODE"]
    L += [f"{int(t)}, {xyz[idx[int(t)]][0]:.6f}, {xyz[idx[int(t)]][1]:.6f}, {xyz[idx[int(t)]][2]:.6f}" for t in used]
    eid = 1
    for name, conn in els.items():
        if not len(conn):
            continue
        L.append(f"*ELEMENT, TYPE=C3D10, ELSET=E{name}")
        # gmsh 10-node tet order -> Abaqus/CalculiX: swap nodes 9 and 10 (0-based 8, 9)
        for c in conn:
            c2 = list(c[:8]) + [c[9], c[8]]
            L.append(f"{eid}, " + ", ".join(str(int(n)) for n in c2))
            eid += 1
    L += ["*NSET, NSET=NFIX"] + [", ".join(str(int(n)) for n in fix[i:i + 12]) for i in range(0, len(fix), 12)]
    L += ["*NSET, NSET=NBLADE"] + [", ".join(str(int(n)) for n in sel[i:i + 12]) for i in range(0, len(sel), 12)]
    for name, (E, nu) in (("AL", MAT["al"]), ("SS", MAT["ss"])):
        L += [f"*MATERIAL, NAME={name}", "*ELASTIC", f"{E}, {nu}", f"*SOLID SECTION, ELSET=E{name}, MATERIAL={name}"]
    L += ["*BOUNDARY", "NFIX, 1, 3", "*STEP", "*STATIC", "*CLOAD"]
    f = 1.0 / len(sel)
    dof = {"x": 1, "z": 3}[load_dir]
    L += [f"{int(n)}, {dof}, {f:.8e}" for n in sel]
    L += ["*NODE PRINT, NSET=NBLADE", "U", "*END STEP"]
    path.write_text("\n".join(L) + "\n")
    return len(sel), len(fix), eid - 1, len(used)


def read_dat(path):
    txt = path.read_text()
    rows = re.findall(r"^\s*(\d+)\s+([-\d.E+]+)\s+([-\d.E+]+)\s+([-\d.E+]+)\s*$", txt, re.M)
    return np.array([[float(r[1]), float(r[2]), float(r[3])] for r in rows])


def run(bed):
    WORK.mkdir(parents=True, exist_ok=True)
    tags, xyz, els, b = build(bed)
    res = dict(bed=bed, geometry=b, sheet_mm=T_SHEET, elements=int(sum(len(e) for e in els.values())))
    for d in ("x", "z"):
        job = WORK / f"blade_{bed}_{d}"
        nb, nf, ne, nn = write_inp(job.with_suffix(".inp"), tags, xyz, els, b, d)
        r = subprocess.run(["ccx", "-i", str(job)], cwd=WORK, capture_output=True, text=True, timeout=3000)
        U = read_dat(job.with_suffix(".dat"))
        res[f"load_{d}"] = dict(blade_nodes=nb, fixed_nodes=nf, elements=ne, nodes=nn,
                                ux_um_per_N_mean=float(1000 * U[:, 0].mean()), uz_um_per_N_mean=float(1000 * U[:, 2].mean()),
                                ux_um_per_N_max=float(1000 * np.abs(U[:, 0]).max()),
                                uz_um_per_N_max=float(1000 * np.abs(U[:, 2]).max()),
                                ccx_ok="Job finished" in r.stdout)
    lz = res["load_z"]["uz_um_per_N_max"]
    res["lift_N_for_30um"] = 30.0 / lz if lz > 0 else None
    res["x_drag_lifts_blade_um_per_N"] = res["load_x"]["uz_um_per_N_mean"]
    OUT.mkdir(exist_ok=True)
    (OUT / f"blade_{bed}.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "geometry"}, indent=1))
    return res


if __name__ == "__main__":
    for bed in (["d40", "t3"] if len(sys.argv) < 2 or sys.argv[1] == "all" else [sys.argv[1]]):
        run(bed)
