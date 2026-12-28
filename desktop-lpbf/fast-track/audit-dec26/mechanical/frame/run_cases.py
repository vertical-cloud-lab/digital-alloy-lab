"""Sweeps and static checks on frame_beam_model.py. Usage: python run_cases.py  (writes results_cases.json)."""
import json
import numpy as np
import frame_beam_model as F

out = {}


def run(tag, nm=6, JF=0.15, **kw):
    SEC = F.sections(JF)
    m, N = F.build(**kw)
    f, U, st = F.solve(m, N, SEC, nm)
    rows = F.describe(m, N, f, U)
    out[tag] = dict(f=[round(float(x), 2) for x in f], share=[round(r["share"], 2) for r in rows])
    print(f"{tag:58s} " + "  ".join(f"{x:5.1f}({r['share']:.2f})" for x, r in zip(f, rows)))
    return m, N, st, SEC


print("first modes in Hz (spot-against-bed share)")
run("rigid joints, as drawn (g3), fixed at bolts", case="rigid")
run("rigid, back posts fixed at the rail, 7.14 kg (repo round 3)", case="rigid", fix_back=True, mk09_extra=False)
run("rigid, g4b diagonals", case="rigid", g4b=True)
for kb in (1e6, 3e6, 1e7, 3e7):
    run(f"spring kb={kb/1e6:.0f} kN m/rad per bracket", case="spring", kb=kb)
run("spring 3, kt_b 10 kN/mm, pivots 5 kN/mm (soft)", case="spring", kt_b=1e4, kt_piv=5e3)
run("spring 3, kt_b 50 kN/mm, pivots 40 kN/mm (stiff)", case="spring", kt_b=5e4, kt_piv=4e4)
run("spring 3, foot 30 kN m/rad", case="spring", k_foot=3e7)
run("spring 3, J = 0.05 I", case="spring", JF=0.05)
run("spring 3, J = 0.5 I", case="spring", JF=0.5)
run("spring 3, base rails and cross members fully held", case="spring", base="all")
run("spring 3, head 7.14 kg only", case="spring", mk09_extra=False)
run("spring 3, g4b diagonals (the repo's FEA variant)", case="spring", g4b=True)
run("spring 3, g4b, 7.14 kg", case="spring", g4b=True, mk09_extra=False)
run("spring 3, no side diagonals", case="spring", no_diag=True)
run("spring 3, no B10 knee supports", case="spring", no_b10=True)
run("spring 3, box 15 kg", case="spring", box_kg=15.0)
run("spring 3, box 30 kg", case="spring", box_kg=30.0)
run("spring 3, box not tying the rails (mass only)", case="spring", box_bolts=False)
run("spring 3, box on pads +3.18 mm", case="spring", box_dz=3.18)
run("spring 3, front posts tied to the front support rail", case="spring", tie_front=True)
run("pinned", case="pinned")
for kz, kr in ((1e3, 2e7), (3e3, 5e7), (1e4, 1e8)):
    run(f"spring 3, on ground springs kz={kz/1e3:.0f} kN/mm kr={kr/1e6:.0f} kN m/rad", case="spring",
        ground=dict(kz=kz, kxy=5 * kz, kr=kr))
    run(f"   the same + front posts tied to the support rail", case="spring", tie_front=True,
        ground=dict(kz=kz, kxy=5 * kz, kr=kr))

# ---- statics ----
print("\nstatics (head = rigid body; spot = its focus point carried rigidly; bed = the box's)")
stat = {}
for case in ("rigid", "spring", "pinned"):
    m, N, st, SEC = run(f"[static base] {case}", case=case)
    hn, bn = N["head"], N["box"]
    for tag, load in (("gravity", ("g", (0, 0, -1))), ("50 N +x at the head", ("F", hn, (50.0, 0, 0))),
                      ("50 N +y at the head", ("F", hn, (0, 50.0, 0))), ("1 g in x", ("g", (1, 0, 0))),
                      ("1 g in y", ("g", (0, 1, 0)))):
        u = F.static(m, N, st, load)
        h = u[6 * hn:6 * hn + 6]
        spot, bed = F.body_at(u, m, hn, F.FOCUS), F.body_at(u, m, bn, F.FOCUS)
        rel = spot - bed
        sf = [r for r in m.spring_forces(u) if r[0] != "ground"]
        worst = sorted(sf, key=lambda r: -np.linalg.norm(r[2]))[:4]
        worstf = sorted(sf, key=lambda r: -np.linalg.norm(r[1]))[:4]
        stat[f"{case} | {tag}"] = dict(head_mm=h[:3].tolist(), head_urad=(h[3:] * 1e6).tolist(), spot_rel_um=(rel * 1e3).tolist(),
                                       worst_moment=[(n, np.round(mm / 1e3, 2).tolist(), np.round(ff, 1).tolist()) for n, ff, mm in worst],
                                       worst_force=[(n, np.round(ff, 1).tolist(), np.round(mm / 1e3, 2).tolist()) for n, ff, mm in worstf])
        print(f"{case:7s} {tag:22s} head u (um) {np.round(h[:3] * 1e3, 1)}  rot (urad) {np.round(h[3:] * 1e6, 1)}  "
              f"spot-bed (um) {np.round(rel * 1e3, 1)}")
        if case == "spring":
            for n, ff, mm in worst[:3]:
                print(f"         moment {np.linalg.norm(mm) / 1e3:7.2f} N m, force {np.linalg.norm(ff):7.1f} N  at {n}")
            for n, ff, mm in worstf[:3]:
                print(f"         force  {np.linalg.norm(ff):7.1f} N, moment {np.linalg.norm(mm) / 1e3:7.2f} N m at {n}")
out["static"] = stat
json.dump(out, open("results_cases.json", "w"), indent=1)
