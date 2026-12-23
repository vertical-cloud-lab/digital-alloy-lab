"""Structural FEA of the twist-collar cup's pot with the folder's own model (analysis/structural.py: CalculiX,
axisymmetric CAX6, 316L properties against temperature), using the R_816 temperature field from thermal_r.py.

    python robot/thermal_r.py R_816     # first, if robot/out/thermal/R_816/pass2.frd isn't there
    python robot/structural_r.py        # writes robot/out/structural_r.{json,md} and robot/out/img/structural_R_*.png

The pot is the spigot ring, the 3 in tube and the end cap as one 316L body (cad_r.pot_profile(); the welds are
full penetration, as B''s; the retaining ring's groove is left out). Cases, as B''s in analysis/structural.py:
  R_pressure   +1.2 bar gauge inside (1.5 x the relief setting), 25 C. The pot hangs on the collar's lip, so it is
               held axially on one ring of nodes under the shoulder.
  R_vacuum     full vacuum: 1.0 bar outside, 25 C. The pot is pushed up onto the socket floor, so it is held on
               one ring of nodes on the spigot's top face.
  R_hot_<t>    the R_816 field (816 g of shot) at t = 10 ... 3600 s, plus the run pressure (+0.15 bar), held under
               the shoulder.
Chamber pressure acts on the bore, the floor and the spigot's top face.
"""

import io
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for p_ in (ROOT, ROOT / "analysis", ROOT / "cad", HERE):
    sys.path.insert(0, str(p_))
import numpy as np  # noqa: E402
from shapely.geometry import Point, Polygon  # noqa: E402

import thermal_r  # noqa: E402,F401  (registers design R and its cases; points thermal.OUT at robot/out/thermal)
import structural as S  # noqa: E402
import axifea as F  # noqa: E402
import params as P  # noqa: E402
import params_r as R  # noqa: E402
import cad_r as C  # noqa: E402

OUT = HERE / "out"
assert S.TH is thermal_r.T and S.TH.OUT == HERE / "out" / "thermal"
S.TH.CASES.setdefault("R_816", thermal_r.CASES["R_816"])     # temp_interpolator looks the case up there
S.OUT = OUT / "structural"          # decks and results (the folder's .gitignore keeps the big files out)
S.IMG = OUT / "img"
S.OUT.mkdir(parents=True, exist_ok=True)


def pot_mesh():
    return F.build_mesh([F.Region("vessel", "S316L", C.pot_profile(), 0.8)], order=2)


def hold_ring(m, r_target, z_target, normal_z):
    """The one boundary node nearest (r, z) on a face whose outward normal points along normal_z (+1 up, -1 down)."""
    cand = sorted({n for e in m.edges for n in e["n"] if e["mid"][0] > 1e-6 and e["normal"][1] * normal_z > 0.9
                   and abs(e["mid"][1] - z_target) < 0.05})
    return min(cand, key=lambda n: (m.nodes[n][0] - r_target) ** 2 + (m.nodes[n][1] - z_target) ** 2)


def main():
    p = R.POT
    m = pot_mesh()
    ri = p["bore"] / 2
    # chamber side: the bore, the floor and the spigot's top face
    cav = Polygon([(0, p["z_inner_floor"] + 0.01), (ri + 0.3, p["z_inner_floor"] + 0.01), (ri + 0.3, p["z_top"] + 0.1),
                   (p["spig_d"] / 2 + 1.0, p["z_top"] + 0.1), (p["spig_d"] / 2 + 1.0, p["z_top"] + 5.0),
                   (0, p["z_top"] + 5.0)])
    inside = [e for e in m.edges if e["mid"][0] > 1e-6 and cav.contains(Point(*(e["mid"] + 0.3 * e["normal"])))]
    outside = [e for e in m.edges if e["mid"][0] > 1e-6 and e not in inside]
    r_lip = (R.COL["lip_id"] / 2 + p["shoulder_od"] / 2) / 2
    n_sh = hold_ring(m, r_lip, p["z_shoulder_bot"], -1)          # under the shoulder, where the collar's lip bears
    n_top = hold_ring(m, (ri + p["spig_d"] / 2 - p["nose_dr"]) / 2, p["z_top"], +1)   # the spigot's top face

    def sets_bc(node):
        buf = io.StringIO()
        F.write_set(buf, "NSET", "HOLD", [node])
        return {"sets": buf.getvalue(), "bc": "*BOUNDARY\nHOLD, 2, 2, 0.\n"}

    def pressure(edges, pr):
        return "*DLOAD\n" + "".join(f"{e['elem']}, P{e['face']}, {pr}\n" for e in edges)

    cards = S.steel_cards()
    sec = "*SOLID SECTION, ELSET=E_vessel, MATERIAL=S316L\n"
    res = {}

    def record(name, rows, u, temps, t=None):
        vm, _ = S.mises_principal(rows[:, 2:8])
        k = int(np.argmax(vm))
        e_max = int(rows[k, 0])
        cen = np.mean([m.nodes[n] for n in m.elems[e_max][:3]], axis=0)
        Te = 25.0 if temps is None else float(np.mean([temps[n] for n in m.elems[e_max][:3]]))
        sy = float(np.interp(Te, S.T_TAB, S.SY_316L))
        umax = max(math.hypot(v[0], v[1]) for v in u.values())
        res[name] = dict(vm_max=round(float(vm.max()), 1), at_rz=[round(float(cen[0]), 1), round(float(cen[1]), 1)],
                         T_there=round(Te, 0), Sy_there=round(sy, 0), vm_over_Sy=round(float(vm.max()) / sy, 2),
                         u_max_mm=round(umax, 4))
        if t is not None:
            res[name]["t_s"] = t
            res[name]["T_max"] = round(max(temps.values()), 0)

    rows, u = S.run_static("R_pressure", m, cards, sec, sets_bc(n_sh), pressure(inside, 0.12), None)
    record("R_pressure", rows, u, None)
    rows, u = S.run_static("R_vacuum", m, cards, sec, sets_bc(n_top), pressure(outside, 0.10), None)
    record("R_vacuum", rows, u, None)
    fields = S.temp_interpolator("R_816", ["vessel"])
    pts = np.array([m.nodes[n] for n in sorted(m.nodes)])
    for t, interp in fields:
        T = S.nearest_fill(interp, pts)
        temps = {n: float(T[k]) for k, n in enumerate(sorted(m.nodes))}
        name = f"R_hot_{int(t)}s"
        rows, u = S.run_static(name, m, cards, sec, sets_bc(n_sh), pressure(inside, 0.015), temps)
        record(name, rows, u, temps, t)
    worst = max((k for k in res if k.startswith("R_hot")), key=lambda k: res[k]["vm_max"])
    S.plot_vm(m, S.OUT / worst / "static.dat", worst, res[worst])
    # B''s pot, the same cases (analysis/out/structural_summary.json), for comparison
    try:
        b = json.loads((ROOT / "analysis" / "out" / "structural_summary.json").read_text())
        bb = b.get("B", {})
    except (OSError, ValueError):
        bb = {}
    (OUT / "structural_r.json").write_text(json.dumps(dict(cases=res, worst_hot=worst, b_prime=bb), indent=1))
    L = ["# Twist-collar cup: structural FEA of the pot", "",
         "Written by `robot/structural_r.py` with `analysis/structural.py` (CalculiX, axisymmetric CAX6): the spigot "
         "ring, 3 in tube and end cap as one 316L body, with the R_816 temperature field (816 g of shot) from "
         "`robot/thermal_r.py`. Under pressure and when hot it hangs on the collar's lip under its shoulder; under "
         "vacuum it bears on the socket floor. B′'s pot, from `analysis/out/structural_summary.md`, is in the last "
         "column.", "",
         "| Case | max von Mises (MPa) | where (r, z mm) | T there (°C) | 316L yield there (MPa) | ratio | "
         "max displacement (mm) | B′'s pot: max von Mises (MPa), and ratio when hot |",
         "|---|---:|---|---:|---:|---:|---:|---|"]
    for k, v in res.items():
        bk = "B_" + k[2:]
        bv = bb.get(bk, {}) if isinstance(bb, dict) else {}
        btxt = (f"{bv['vm_max']}" + (f", {bv['vm_over_Sy']}" if "vm_over_Sy" in bv else "")) if bv else ""
        L.append(f"| {k} | {v['vm_max']} | {v['at_rz']} | {v['T_there']:.0f} | {v['Sy_there']:.0f} | "
                 f"{v['vm_over_Sy']} | {v['u_max_mm']} | {btxt} |")
    L += ["", f"The worst hot case is {worst}: `out/img/structural_{worst}.png`. Elastic stresses against the minimum "
          "yield of 316L at the temperature where the peak sits (ASME II-D style values, as B′'s).", ""]
    (OUT / "structural_r.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
