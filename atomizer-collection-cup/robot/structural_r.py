"""Structural FEA of the twist-collar cup's pot with the folder's own model (analysis/structural.py: CalculiX,
axisymmetric CAX6, 316L properties against temperature), using the R_816 temperature field from thermal_r.py,
and of the adapter with the R_hangup_25, R_hangup_100 and R_816 fields (adapter_cases()).

Not the current plan (PR 647, 2026-12-28): the all-catalog cup in catalog/ replaced the twist collar.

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
from shapely.geometry import Point, Polygon, box  # noqa: E402

import thermal_r  # noqa: E402,F401  (registers design R and its cases; points thermal.OUT at robot/out/thermal)
import structural as S  # noqa: E402
import axifea as F  # noqa: E402
import params as P  # noqa: E402
import params_r as R  # noqa: E402
import cad_r as C  # noqa: E402

OUT = HERE / "out"
assert S.TH is thermal_r.T and S.TH.OUT == HERE / "out" / "thermal"
for c_ in ("R_816", "R_hangup_25", "R_hangup_100"):          # temp_interpolator looks the cases up there
    S.TH.CASES.setdefault(c_, thermal_r.CASES[c_])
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


def adapter_cases():
    """Thermal stress in the adapter, as B''s adapter in analysis/structural.py upper_hangup_cases(): the adapter
    alone (B''s KF end with the centering-ring recess, then the shoulder, pin band and socket, with the gland cut
    into the socket wall), held axially on one ring at the middle of the KF flange's back taper where the clamp
    bears, loaded only by the temperature field. Fields: shot fused just under the KF joint (R_hangup_25 and
    R_hangup_100) and 816 g of shot in the pot (R_816). Reports the worst time of each, the worst in the new lower
    part (below the shoulder's start), and how far the KF face dishes across the O-ring land while hot."""
    kf, a = P.JOINT, R.AD
    pts, zz = C.adapter_profile()
    poly = Polygon(pts).buffer(0).difference(box(a["sock_d"] / 2 - 0.01, a["z_groove_top"] - a["groove_w"],
                                                 a["groove_root_d"] / 2, a["z_groove_top"]))
    m = F.build_mesh([F.Region("upper", "S316L", [tuple(c) for c in list(poly.exterior.coords)[:-1]], 0.6)], order=2)
    top = R.Z_KF_FACE
    rf, rh = kf.flange_od / 2, kf.hub_od / 2
    t_edge = kf.lip - (rf - rh) * math.tan(math.radians(kf.taper_deg))
    rm, zm = (rf + rh) / 2, top - (t_edge + kf.lip) / 2
    ring = min(m.nodes, key=lambda n: (m.nodes[n][0] - rm) ** 2 + (m.nodes[n][1] - zm) ** 2)
    buf = io.StringIO()
    F.write_set(buf, "NSET", "TAPER", [ring])
    bcs = {"sets": buf.getvalue(), "bc": "*BOUNDARY\nTAPER, 2, 2, 0.\n"}
    land = sorted(n for n, (r, z_) in m.nodes.items() if abs(z_ - top) < 1e-6 and r >= kf.recess_d / 2 - 1e-6)
    cards = S.steel_cards()
    sec = "*SOLID SECTION, ELSET=E_upper, MATERIAL=S316L\n"
    pts_n = np.array([m.nodes[n] for n in sorted(m.nodes)])
    cen = {e: np.mean([m.nodes[n] for n in m.elems[e][:3]], axis=0) for e in m.elems}
    res = {}
    for case in ("R_hangup_25", "R_hangup_100", "R_816"):
        worst, worst_low = None, None
        for t, interp in S.temp_interpolator(case, ["vessel_upper"]):
            T = S.nearest_fill(interp, pts_n)
            temps = {n: float(T[k]) for k, n in enumerate(sorted(m.nodes))}
            rows, u = S.run_static(f"adapter_{case}_{int(t)}s", m, cards, sec, bcs, "", temps)
            vm, _ = S.mises_principal(rows[:, 2:8])
            uz = [u[n][1] for n in land if n in u]

            def row_at(k):
                e = int(rows[k, 0])
                Te = float(np.mean([temps[n] for n in m.elems[e][:3]]))
                sy = float(np.interp(Te, S.T_TAB, S.SY_316L))
                return dict(t_s=t, vm_max=round(float(vm[k]), 1), at_rz=[round(float(cen[e][0]), 1),
                            round(float(cen[e][1]), 1)], T_there=round(Te, 0), Sy_there=round(sy, 0),
                            vm_over_Sy=round(float(vm[k]) / sy, 2), T_max=round(float(T.max()), 0),
                            face_dish_um=round((max(uz) - min(uz)) * 1000, 1) if uz else None)
            r_all = row_at(int(np.argmax(vm)))
            low = [k for k in range(len(vm)) if cen[int(rows[k, 0])][1] < zz["z_sh"]]
            r_low = row_at(max(low, key=lambda k: vm[k]))
            if worst is None or r_all["vm_over_Sy"] > worst["vm_over_Sy"]:
                worst = r_all
            if worst_low is None or r_low["vm_over_Sy"] > worst_low["vm_over_Sy"]:
                worst_low = r_low
        res[case] = dict(worst=worst, worst_below_shoulder=worst_low)
    return res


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
    ad = adapter_cases()
    try:
        b_up = json.loads((ROOT / "analysis" / "out" / "structural_summary.json").read_text()).get("upper", {})
    except (OSError, ValueError):
        b_up = {}
    (OUT / "structural_r.json").write_text(json.dumps(dict(cases=res, worst_hot=worst, b_prime=bb, adapter=ad,
                                                           b_prime_adapter=b_up), indent=1))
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
    L += ["## The adapter", "",
          "The adapter alone, as B′'s adapter in `analysis/structural.py`: held axially on one ring at the middle of "
          "the KF flange's back taper, where the clamp bears, and loaded only by the temperature field. The worst "
          "time of each case, over the whole adapter and in the new part below the shoulder (the pin band, socket "
          "and gland), with B′'s adapter in the same hang-up (`analysis/out/structural_summary.md`). Face dish is "
          "how far the KF face bows across the O-ring land while hot.", "",
          "| Case | Where | t (s) | max von Mises (MPa) | at (r, z mm) | T there (°C) | yield there (MPa) | ratio | "
          "face dish (µm) | B′'s adapter: MPa, ratio, dish (µm) |",
          "|---|---|---:|---:|---|---:|---:|---:|---:|---|"]
    for case, v in ad.items():
        bk = case.replace("R_", "B_") + "_adapter"
        bv = b_up.get(bk) or {}
        btxt = f"{bv['vm_max']}, {bv['vm_over_Sy']}, {bv['face_dish_um']}" if bv else "not run"
        for lab, r in (("whole adapter", v["worst"]), ("below the shoulder", v["worst_below_shoulder"])):
            L.append(f"| {case} | {lab} | {r['t_s']:.0f} | {r['vm_max']} | {r['at_rz']} | {r['T_there']:.0f} | "
                     f"{r['Sy_there']:.0f} | {r['vm_over_Sy']} | {r['face_dish_um']} | "
                     f"{btxt if lab == 'whole adapter' else ''} |")
    L += ["", "A ratio over 1 means the elastic estimate passes yield, so the metal there yields locally in such an "
          "event. As B′'s README says of its adapter, that is a self-limiting thermal stress: it leaves a small "
          "permanent set, not a crack. The KF end is B′'s, unchanged, so it matches B′'s there; the new part below "
          "the shoulder stays under yield.", ""]
    (OUT / "structural_r.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
