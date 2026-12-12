#!/usr/bin/env python
"""Piston-rod O-ring: contact force and drag against squeeze, CalculiX (issue 388).
(cord_fe.py reuses this model in plane strain for the Ø3 silicone cord blade.)

AS568-112 (2.62 mm section) FKM 70A rod seal on the Ø12.7 rod (fast-track/cad/ft_model.py rod_od; the gland MK-07),
axisymmetric, half section (symmetry at mid-section), hyperelastic Mooney-Rivlin (C10 0.74, C01 0.18 MPa: initial
E = 6(C10 + C01) = 5.52 MPa, struct.md's FKM 70A from Gent's Shore-A relation; D1 0.01 /MPa). The rod and the groove
bottom are steel strips; the groove bottom moves in by the squeeze. Surface-to-surface penalty contact, no friction in
the squeeze (drag = friction coefficient x contact force, struct.md: 0.1-0.3 running, 0.5 breakout).
CalculiX reports an axisymmetric model's forces per 2° segment: x 180 for the whole ring.
Checked against Lindley's closed form (the one struct.md used): F per mm of circumference = E d (1.25 c^1.5 + 50 c^6).

Run:  python oring_fe.py      (work files in /tmp/pareto-fea)
"""
import json
import math
import pathlib
import re
import subprocess

import gmsh
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
WORK = pathlib.Path("/tmp/pareto-fea")
D_CS, R_ROD = 2.62, 6.35
A = D_CS / 2
C10, C01, D1 = 0.74, 0.18, 0.01
E0 = 6 * (C10 + C01)
SQ_MAX = 0.20
OVER = 0.004                      # initial overclosure on each side, so contact exists at the start (mm)


def lindley(c, E=E0, d=D_CS):
    return E * d * (1.25 * c ** 1.5 + 50 * c ** 6) * 2 * math.pi * R_ROD


def mesh(h=0.06):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    rc = R_ROD + A - OVER
    disk = occ.addDisk(rc, 0, 0, A, A)
    cut = occ.addRectangle(rc - A - 1, -A - 1, 0, 2 * A + 2, A + 1)
    half, _ = occ.cut([(2, disk)], [(2, cut)])
    rod = occ.addRectangle(R_ROD - 0.5, 0, 0, 0.5, A + 0.6)
    g0 = R_ROD + D_CS - 2 * OVER
    groove = occ.addRectangle(g0, 0, 0, 0.5, A + 0.6)
    occ.synchronize()
    ring = [s[1] for s in half]
    gmsh.model.addPhysicalGroup(2, ring, name="RING")
    gmsh.model.addPhysicalGroup(2, [rod], name="ROD")
    gmsh.model.addPhysicalGroup(2, [groove], name="GROOVE")
    gmsh.option.setNumber("Mesh.MeshSizeMax", h)
    gmsh.option.setNumber("Mesh.RecombineAll", 1)
    gmsh.option.setNumber("Mesh.Algorithm", 8)
    gmsh.option.setNumber("Mesh.ElementOrder", 2)
    gmsh.option.setNumber("Mesh.SecondOrderIncomplete", 1)
    gmsh.model.mesh.generate(2)
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    xyz = xyz.reshape(-1, 3)
    E = {}
    for name, ents in (("RING", ring), ("ROD", [rod]), ("GROOVE", [groove])):
        conn = []
        for e in ents:
            et, _, en = gmsh.model.mesh.getElements(2, e)
            for t, n in zip(et, en):
                if t == 16:                                    # 8-node quadrangle
                    conn.append(np.array(n, dtype=np.int64).reshape(-1, 8))
                elif t == 9:                                   # 6-node triangle (left over)
                    conn.append(np.array(n, dtype=np.int64).reshape(-1, 6))
        E[name] = conn
    gmsh.finalize()
    return tags, xyz, E, g0


def faces(conn, xyz, idx, test):
    """Element faces (CalculiX face ids for 8-node quads: S1..S4 on edges 1-2, 2-3, 3-4, 4-1) whose corner nodes pass
    test(x, y)."""
    out = []
    for c, eid in conn:
        nc = 4 if len(c) == 8 else 3
        for k in range(nc):
            a, b = c[k], c[(k + 1) % nc]
            pa, pb = xyz[idx[a]], xyz[idx[b]]
            if test(pa) and test(pb):
                out.append((eid, k + 1))
    return out


def write(path, tags, xyz, E, g0):
    idx = {int(t): i for i, t in enumerate(tags)}
    L = ["*HEADING", "O-ring squeeze", "*NODE"]
    L += [f"{int(t)}, {xyz[i][0]:.7f}, {xyz[i][1]:.7f}" for i, t in enumerate(tags)]
    eid = 1
    sets = {}
    for name, conns in E.items():
        for conn in conns:
            typ = "CAX8R" if conn.shape[1] == 8 else "CAX6"
            L.append(f"*ELEMENT, TYPE={typ}, ELSET=E{name}")
            for c in conn:
                L.append(f"{eid}, " + ", ".join(str(int(n)) for n in c))
                sets.setdefault(name, []).append((list(map(int, c)), eid))
                eid += 1
    rc = R_ROD + A - OVER
    ring_out = faces(sets["RING"], xyz, idx, lambda p: abs(math.hypot(p[0] - rc, p[1]) - A) < 1e-4)
    rod_face = faces(sets["ROD"], xyz, idx, lambda p: abs(p[0] - R_ROD) < 1e-6)
    gr_face = faces(sets["GROOVE"], xyz, idx, lambda p: abs(p[0] - g0) < 1e-6)
    for nm, fl in (("SRING", ring_out), ("SROD", rod_face), ("SGROOVE", gr_face)):
        L.append(f"*SURFACE, NAME={nm}, TYPE=ELEMENT")
        L += [f"{e}, S{k}" for e, k in fl]
    sym = [int(t) for i, t in enumerate(tags) if abs(xyz[i][1]) < 1e-7]
    rodn = sorted({n for c, _ in sets["ROD"] for n in c})
    grn = sorted({n for c, _ in sets["GROOVE"] for n in c})
    for nm, ns in (("NSYM", sym), ("NROD", rodn), ("NGROOVE", grn)):
        L.append(f"*NSET, NSET={nm}")
        L += [", ".join(map(str, ns[i:i + 12])) for i in range(0, len(ns), 12)]
    L += ["*MATERIAL, NAME=FKM", "*HYPERELASTIC, MOONEY-RIVLIN", f"{C10}, {C01}, {D1}",
          "*MATERIAL, NAME=STEEL", "*ELASTIC", "200000., 0.3",
          "*SOLID SECTION, ELSET=ERING, MATERIAL=FKM", "*SOLID SECTION, ELSET=EROD, MATERIAL=STEEL",
          "*SOLID SECTION, ELSET=EGROOVE, MATERIAL=STEEL",
          "*SURFACE INTERACTION, NAME=SI", "*SURFACE BEHAVIOR, PRESSURE-OVERCLOSURE=LINEAR", "2000., 0.",
          "*CONTACT PAIR, INTERACTION=SI, TYPE=SURFACE TO SURFACE", "SRING, SROD",
          "*CONTACT PAIR, INTERACTION=SI, TYPE=SURFACE TO SURFACE", "SRING, SGROOVE",
          "*BOUNDARY", "NSYM, 2, 2", "NROD, 1, 2", "NGROOVE, 2, 2",
          "*STEP, NLGEOM, INC=400", "*STATIC", "0.025, 1.0, 1e-6, 0.025",
          "*BOUNDARY", f"NGROOVE, 1, 1, {-(SQ_MAX * D_CS - 2 * OVER):.6f}",
          "*NODE PRINT, NSET=NGROOVE, TOTALS=ONLY", "RF", "*END STEP"]
    path.write_text("\n".join(L) + "\n")


def parse(dat):
    txt = dat.read_text()
    out = []
    for m in re.finditer(r"total force \(fx,fy,fz\) for set NGROOVE and time\s+([-\d.E+]+)\s*\n\s*\n?\s*([-\d.E+]+)\s+([-\d.E+]+)",
                         txt):
        out.append((float(m.group(1)), float(m.group(2))))
    return out


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    tags, xyz, E, g0 = mesh()
    job = WORK / "oring"
    write(job.with_suffix(".inp"), tags, xyz, E, g0)
    r = subprocess.run(["ccx", "-i", str(job)], cwd=WORK, capture_output=True, text=True, timeout=3000)
    rows = parse(job.with_suffix(".dat"))
    res = dict(section_mm=D_CS, rod_mm=2 * R_ROD, E0_MPa=E0, C10=C10, C01=C01, D1=D1, ccx_ok="Job finished" in r.stdout,
               curve=[])
    for t, f in rows:
        sq = (2 * OVER + t * (SQ_MAX * D_CS - 2 * OVER)) / D_CS
        res["curve"].append(dict(squeeze=round(sq, 4), F_ring_N=round(abs(f) * 180, 3),
                                 lindley_N=round(lindley(sq), 3)))
    for s in (0.10, 0.15, 0.20):
        pts = [(c["squeeze"], c["F_ring_N"]) for c in res["curve"]]
        if pts and pts[-1][0] >= s - 1e-6:
            F = float(np.interp(s, [p[0] for p in pts], [p[1] for p in pts]))
            res[f"sq{int(s * 100)}"] = dict(F_ring_N=round(F, 2), lindley_N=round(lindley(s), 2),
                                            drag_running_N=[round(0.1 * F, 2), round(0.3 * F, 2)],
                                            drag_breakout_N=round(0.5 * F, 2))
    if not res["curve"]:
        res["log_tail"] = r.stdout[-2000:]
    OUT.mkdir(exist_ok=True)
    (OUT / "oring.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "curve"}, indent=1))
    print(len(res["curve"]), "increments")


if __name__ == "__main__":
    main()
