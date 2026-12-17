"""FEM check of the magnetic shielding model: GetDP + Gmsh, 2D magnetodynamics (issue 551).

A long shell (2D cross-section) sits in a uniform transverse field B0 set by a_z = B0 y on a far boundary. GetDP
solves curl(nu curl a) + j omega sigma a = 0 (the a-formulation; induced currents flow along z and close at the
ends) and returns B at the center. Two cross-sections:
- ring: a circular shell (inner radius a, wall t), which Kaden's cylinder formula describes exactly, so it checks
  shielding.py's formula and its log-domain implementation;
- rect: the Hammond 1590D's long section (187.75 x 56 mm outside, 2 mm wall), checked against the cylinder formula
  at the area-equivalent radius, which shows how much the box's shape moves the answer.
The 3D enclosure model in shielding.py uses Kaden's sphere; the 2D cylinder is its closest FEM-checkable cousin.
Walls are meshed with structured quads, ~6 layers per skin depth.

    python3 getdp_check.py           # out/getdp_check.json (needs gmsh's Python API and the getdp binary)
"""
from __future__ import annotations

import json
import math
import pathlib
import subprocess
import tempfile
import time

import gmsh

import shielding as SH

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"

PRO = r"""
DefineConstant[ Freq = 60, Sigma = 1e7, MuR = 1, B0 = 1, Cx = 1, Cy = 0 ];
Group {
  Air = Region[1]; Wall = Region[2]; Inside = Region[3]; Bnd = Region[10];
  Domain = Region[{Air, Wall, Inside}];
  DomainC = Region[{Wall}];
}
Function {
  mu0 = 4e-7*Pi;
  nu[Region[{Air, Inside}]] = 1/mu0;
  nu[Wall] = 1/(mu0*MuR);
  sigma[Wall] = Sigma;
  aApplied[] = B0 * (Cx * Y[] - Cy * X[]);   // B0 along x (Cx = 1) or along y (Cy = 1)
}
Constraint {
  { Name a_bc; Case { { Region Bnd; Value aApplied[]; } } }
}
FunctionSpace {
  { Name Hcurl_a; Type Form1P;
    BasisFunction { { Name se; NameOfCoef ae; Function BF_PerpendicularEdge; Support Domain; Entity NodesOf[All]; } }
    Constraint { { NameOfCoef ae; EntityType NodesOf; NameOfConstraint a_bc; } }
  }
}
Jacobian { { Name Vol; Case { { Region All; Jacobian Vol; } } } }
Integration { { Name I1; Case { { Type Gauss; Case {
  { GeoElement Triangle; NumberOfPoints 3; }
  { GeoElement Quadrangle; NumberOfPoints 4; } } } } } }
Formulation {
  { Name MagDyn_a; Type FemEquation;
    Quantity { { Name a; Type Local; NameOfSpace Hcurl_a; } }
    Equation {
      Galerkin { [ nu[] * Dof{d a}, {d a} ]; In Domain; Jacobian Vol; Integration I1; }
      Galerkin { DtDof [ sigma[] * Dof{a}, {a} ]; In DomainC; Jacobian Vol; Integration I1; }
    }
  }
}
Resolution {
  { Name MagDyn;
    System { { Name A; NameOfFormulation MagDyn_a; Type ComplexValue; Frequency Freq; } }
    Operation { Generate[A]; Solve[A]; SaveSolution[A]; }
  }
}
PostProcessing {
  { Name MagDyn; NameOfFormulation MagDyn_a;
    Quantity { { Name b; Value { Local { [ {d a} ]; In Domain; Jacobian Vol; } } } }
  }
}
PostOperation {
  { Name Probe; NameOfPostProcessing MagDyn;
    Operation { Print[ b, OnPoint {0, 0, 0}, Format Table, File "probe.txt" ]; } }
}
"""


def n_across(t, d):
    return max(6, min(60, int(math.ceil(6 * t / min(d, t)))))


def mesh_ring(path, a, t, d, r_out):
    """Circular shell: inner radius a, wall t; structured quads in the wall."""
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("ring")
    g = gmsh.model.geo
    c = g.addPoint(0, 0, 0, a / 8)
    n_th = max(256, int(math.ceil(2 * math.pi * a / max(min(d, t) * 4, 0.4e-3))))
    n_th = min(n_th, 2400) // 4 * 4
    rin, rout = a, a + t
    pin = [g.addPoint(rin * math.cos(k * math.pi / 2), rin * math.sin(k * math.pi / 2), 0, 2 * math.pi * a / n_th)
           for k in range(4)]
    pout = [g.addPoint(rout * math.cos(k * math.pi / 2), rout * math.sin(k * math.pi / 2), 0, 2 * math.pi * a / n_th)
            for k in range(4)]
    ain = [g.addCircleArc(pin[k], c, pin[(k + 1) % 4]) for k in range(4)]
    aout = [g.addCircleArc(pout[k], c, pout[(k + 1) % 4]) for k in range(4)]
    rad = [g.addLine(pin[k], pout[k]) for k in range(4)]
    wall = []
    for k in range(4):
        cl = g.addCurveLoop([ain[k], rad[(k + 1) % 4], -aout[k], -rad[k]])
        wall.append(g.addPlaneSurface([cl]))
    inner = g.addPlaneSurface([g.addCurveLoop(ain)])
    pb = [g.addPoint(r_out * math.cos(k * math.pi / 2), r_out * math.sin(k * math.pi / 2), 0, r_out / 12)
          for k in range(4)]
    cb = [g.addCircleArc(pb[k], c, pb[(k + 1) % 4]) for k in range(4)]
    air = g.addPlaneSurface([g.addCurveLoop(cb), g.addCurveLoop(aout)])
    g.synchronize()
    na = n_across(t, d)
    for k in range(4):
        gmsh.model.mesh.setTransfiniteCurve(ain[k], n_th // 4 + 1)
        gmsh.model.mesh.setTransfiniteCurve(aout[k], n_th // 4 + 1)
        gmsh.model.mesh.setTransfiniteCurve(rad[k], na + 1, "Bump", 0.3)
    for s in wall:
        gmsh.model.mesh.setTransfiniteSurface(s)
        gmsh.model.mesh.setRecombine(2, s)
    return finish(path, wall, inner, air, cb), dict(n_theta=n_th, n_across=na)


def mesh_rect(path, W, Hb, t, d, r_out):
    """Rectangular shell, W x Hb outside, wall t; structured quads in 4 sides and 4 corner squares."""
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("rect")
    g = gmsh.model.geo
    X, Y, x, y = W / 2, Hb / 2, W / 2 - t, Hb / 2 - t
    h_line = min(2e-3, max(min(d, t) * 4, 0.4e-3))
    P = {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            P[("O", sx, sy)] = g.addPoint(sx * X, sy * Y, 0, h_line)
            P[("I", sx, sy)] = g.addPoint(sx * x, sy * y, 0, h_line)
            P[("Ex", sx, sy)] = g.addPoint(sx * X, sy * y, 0, h_line)
            P[("Ey", sx, sy)] = g.addPoint(sx * x, sy * Y, 0, h_line)
    L = {}

    def line(p, q):
        key = (p, q)
        if key in L:
            return L[key]
        if (q, p) in L:
            return -L[(q, p)]
        L[key] = g.addLine(P[p], P[q])
        return L[key]

    across, along = [], []
    wall = []
    corners = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    for sx, sy in corners:          # corner squares O, Ey, I, Ex
        l1, l2 = line(("O", sx, sy), ("Ey", sx, sy)), line(("Ey", sx, sy), ("I", sx, sy))
        l3, l4 = line(("I", sx, sy), ("Ex", sx, sy)), line(("Ex", sx, sy), ("O", sx, sy))
        across += [l1, l2, l3, l4]
        wall.append(g.addPlaneSurface([g.addCurveLoop([l1, l2, l3, l4])]))
    sides = []
    for sy in (1, -1):              # top and bottom
        a1 = line(("I", -1, sy), ("I", 1, sy))
        a2 = line(("Ey", -1, sy), ("Ey", 1, sy))
        along += [(a1, W), (a2, W)]
        sides.append(g.addPlaneSurface([g.addCurveLoop([a1, line(("I", 1, sy), ("Ey", 1, sy)), -a2,
                                                        line(("Ey", -1, sy), ("I", -1, sy))])]))
    for sx in (1, -1):              # right and left
        a1 = line(("I", sx, -1), ("I", sx, 1))
        a2 = line(("Ex", sx, -1), ("Ex", sx, 1))
        along += [(a1, Hb), (a2, Hb)]
        sides.append(g.addPlaneSurface([g.addCurveLoop([a1, line(("I", sx, 1), ("Ex", sx, 1)), -a2,
                                                        line(("Ex", sx, -1), ("I", sx, -1))])]))
    wall += sides

    def loop(names):
        return g.addCurveLoop([line(names[i], names[(i + 1) % len(names)]) for i in range(len(names))])

    inner = g.addPlaneSurface([loop([("I", 1, 1), ("I", -1, 1), ("I", -1, -1), ("I", 1, -1)])])
    outer = loop([("O", 1, 1), ("Ey", 1, 1), ("Ey", -1, 1), ("O", -1, 1), ("Ex", -1, 1), ("Ex", -1, -1),
                  ("O", -1, -1), ("Ey", -1, -1), ("Ey", 1, -1), ("O", 1, -1), ("Ex", 1, -1), ("Ex", 1, 1)])
    c = g.addPoint(0, 0, 0, r_out / 12)
    pb = [g.addPoint(r_out * math.cos(k * math.pi / 2), r_out * math.sin(k * math.pi / 2), 0, r_out / 12)
          for k in range(4)]
    cb = [g.addCircleArc(pb[k], c, pb[(k + 1) % 4]) for k in range(4)]
    air = g.addPlaneSurface([g.addCurveLoop(cb), outer])
    g.synchronize()
    na = n_across(t, d)
    for l in across:
        gmsh.model.mesh.setTransfiniteCurve(abs(l), na + 1, "Bump", 0.3)
    for l, length in along:
        gmsh.model.mesh.setTransfiniteCurve(abs(l), max(20, min(1500, int(length / h_line))) + 1)
    for s in wall:
        gmsh.model.mesh.setTransfiniteSurface(s)
        gmsh.model.mesh.setRecombine(2, s)
    return finish(path, wall, inner, air, cb), dict(n_across=na)


def finish(path, wall, inner, air, cb):
    m = gmsh.model
    m.addPhysicalGroup(2, [air], 1)
    m.addPhysicalGroup(2, wall, 2)
    m.addPhysicalGroup(2, [inner], 3)
    m.addPhysicalGroup(1, cb, 10)
    gmsh.option.setNumber("Mesh.MshFileVersion", 2.2)
    m.mesh.generate(2)
    n_el = sum(len(t) for t in m.mesh.getElements(2)[1])
    gmsh.write(str(path))
    gmsh.finalize()
    return n_el


def solve(msh, f, sigma, mu_r, work, along="x"):
    pro = work / "shell.pro"
    pro.write_text(PRO)
    cmd = ["getdp", str(pro), "-msh", str(msh), "-setnumber", "Freq", repr(f), "-setnumber", "Sigma", repr(sigma),
           "-setnumber", "MuR", repr(mu_r), "-setnumber", "Cx", "1" if along == "x" else "0",
           "-setnumber", "Cy", "0" if along == "x" else "1", "-solve", "MagDyn", "-pos", "Probe", "-v", "1"]
    subprocess.run(cmd, cwd=work, check=True, capture_output=True, timeout=600)
    vals = [float(v) for v in (work / "probe.txt").read_text().split()]
    # Format Table, complex: element type and number, x y z, u v w, then (bx, by, bz) real, then imaginary
    bx = complex(vals[-6], vals[-3])
    by = complex(vals[-5], vals[-2])
    return math.hypot(abs(bx), abs(by))


def main():
    OUT.mkdir(exist_ok=True)
    al, st, el = SH.MATERIALS["al_diecast"], SH.MATERIALS["steel_din"], SH.MATERIALS["electrifi"]
    a_ring = 0.069
    W, Hb = 0.18775, 0.056
    a_eq = math.sqrt((W - 2 * al["t"]) * (Hb - 2 * al["t"]) / math.pi)
    cases = [("ring", "al_diecast", al, f) for f in (60.0, 1e3, 2e4, 1e5)]
    cases += [("ring", "steel_din", st, f) for f in (60.0, 1e3, 2e4)]
    cases += [("ring", "electrifi", el, f) for f in (1e5, 2e6)]
    cases += [("rect", "al_diecast", al, f) for f in (60.0, 1e3, 2e4, 1e5)]
    cases += [("rect_y", "al_diecast", al, f) for f in (60.0, 1e3, 2e4, 1e5)]
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        work = pathlib.Path(tmp)
        for geo, mk, m, f in cases:
            t0 = time.time()
            d = SH.delta(f, m["sigma"], m["mu_r"])
            msh = work / f"{geo}.msh"
            if geo == "ring":
                n_el, info = mesh_ring(msh, a_ring, m["t"], d, 15 * a_ring)
                a_model = a_ring
            else:
                n_el, info = mesh_rect(msh, W, Hb, m["t"], d, 15 * W / 2)
                a_model = a_eq
            b = solve(msh, f, m["sigma"], m["mu_r"], work, "y" if geo == "rect_y" else "x")
            se_fem = -20 * math.log10(max(b, 1e-300))
            se_cyl = SH.se_kaden_cylinder(f, m["sigma"], m["mu_r"], m["t"], a_model)
            rows.append(dict(geometry=geo, field_along=("y (across the 56 mm side)" if geo == "rect_y" else
                                                        "x (along the 187.75 mm side)" if geo == "rect" else "x"),
                             material=mk, f_Hz=f, skin_depth_mm=round(d * 1e3, 4),
                             a_model_m=round(a_model, 4), elements=n_el, mesh=info,
                             SE_fem_dB_simulated=round(se_fem, 2), SE_kaden_cylinder_dB_model=round(se_cyl, 2),
                             diff_dB=round(se_fem - se_cyl, 2), seconds=round(time.time() - t0, 1)))
            print(rows[-1], flush=True)
    res = dict(what="GetDP + Gmsh 2D magnetodynamic check of the magnetic shielding formula (simulated vs model)",
               setup="uniform transverse B0 from a_z = B0 y on a circle of radius 15 a; B at the center; wall meshed "
                     "with structured quads (Bump progression, >= 6 layers per skin depth); "
                     "ring: inner radius 69 mm; rect: 1590D long section 187.75 x 56 mm outside, compared with "
                     "the cylinder formula at the area-equivalent radius",
               cases=rows)
    (OUT / "getdp_check.json").write_text(json.dumps(res, indent=1))
    print("wrote out/getdp_check.json")


if __name__ == "__main__":
    main()
