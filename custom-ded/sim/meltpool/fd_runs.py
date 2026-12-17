"""Finite-volume (fd3d) runs: cross-check of the analytic models and the IR start-up effect.

Each case is run at a given ABSORBED power (coupling 1 in the solver, i.e. P_abs passed as
P with A = 1), except the start-up cases, which use delivered power with A switching from
the solid to the liquid value. Results go to out/fd_results.json (small).
"""
from __future__ import annotations

import json
import os
import sys
from multiprocessing import Pool

import numpy as np

import analytic as an
import fd3d
from materials import ALLOYS

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SIG = 0.25e-3

# (label, alloy, P (W), v (m/s), A_s, A_l, mode, T0 K)
CASES = [
    ("Cu thick 1300 W abs", "Cu", 1300.0, 0.010, 1.0, 1.0, "thick", 298.15),
    ("Cu thick 1300 W abs, 400 C", "Cu", 1300.0, 0.010, 1.0, 1.0, "thick", 673.15),
    ("CuNi70 thick 300 W abs", "CuNi70", 300.0, 0.010, 1.0, 1.0, "thick", 298.15),
    ("CuNi90 thick 300 W abs", "CuNi90", 300.0, 0.010, 1.0, 1.0, "thick", 298.15),
    ("NAB thick 300 W abs", "NAB", 300.0, 0.010, 1.0, 1.0, "thick", 298.15),
    ("AlSi10Mg thick 400 W abs", "AlSi10Mg", 400.0, 0.010, 1.0, 1.0, "thick", 298.15),
    ("Cu wall 400 W abs", "Cu", 400.0, 0.010, 1.0, 1.0, "wall", 298.15),
    ("NAB wall 150 W abs", "NAB", 150.0, 0.010, 1.0, 1.0, "wall", 298.15),
    # IR start-up on a Cu wall: solid A 0.05 or 0.10 -> liquid 0.15
    ("Cu wall IR 2.5 kW, A 0.05->0.15", "Cu", 2500.0, 0.010, 0.05, 0.15, "wall", 298.15),
    ("Cu wall IR 2.5 kW, A 0.10->0.15", "Cu", 2500.0, 0.010, 0.10, 0.15, "wall", 298.15),
    ("Cu wall IR 2.5 kW, A 0.15 const", "Cu", 2500.0, 0.010, 0.15, 0.15, "wall", 298.15),
]


def analytic_pair(alloy, P_abs, v, mode, T0):
    a = ALLOYS[alloy]
    k, al, rc = a.k_avg(T0), a.alpha_avg(T0), a.rho * a.c_avg(T0)
    dT = a.Tl - T0
    if mode == "thick":
        pe = an.profiles("et3d", v, SIG, k, al, rc, 3e-3)
        pr = an.profiles("ros3d", v, SIG, k, al, rc, 3e-3)
        return dict(et_depth=float(an.size_at(pe, "g_depth", P_abs, dT)), et_width=float(2 * an.size_at(pe, "g_width", P_abs, dT)),
                    ros_depth=float(an.size_at(pr, "g_depth", P_abs, dT)), ros_width=float(2 * an.size_at(pr, "g_width", P_abs, dT)))
    pw = an.profiles("wall2d", v, SIG, k, al, rc, 3e-3, t_wall=1e-3)
    pl = an.profiles("ros2d", v, SIG, k, al, rc, 3e-3, t_wall=1e-3)
    # the FD wall receives the beam fraction landing on a 1 mm wall
    from scipy.special import erf
    f = erf(0.5e-3 / (np.sqrt(2) * SIG))
    return dict(et_depth=float(an.size_at(pw, "g_depth", P_abs * f, dT)), ros_depth=float(an.size_at(pl, "g_depth", P_abs * f, dT)))


def one(case):
    label, alloy, P, v, As, Al, mode, T0 = case
    # 4x smaller time step than one cell per step (fd_dt_check.py showed ~10 % error for Cu at dt = dx/v)
    kw = dict(mode=mode, T0=T0, dt_factor=0.25, travel=7e-3)
    if mode == "wall":
        kw.update(Lz=12e-3, growth=1.12, travel=14e-3, bottom="T0")
    r = fd3d.run(ALLOYS[alloy], P, v, SIG, As, Al, **kw)
    out = dict(label=label, alloy=alloy, P=P, v=v, A_s=As, A_l=Al, mode=mode, T0=T0,
               fd_depth=r["depth"], fd_width=r["width"], fd_length=r["length"], fd_Tpeak=r["Tpeak"],
               cells=r["cells"], steps=r["steps"], seconds=r["seconds"], cg_fail=r["cg_fail"],
               hist_x=r["hist"][:, 0].tolist(), hist_depth=r["hist"][:, 1].tolist(), hist_Tpeak=r["hist"][:, 4].tolist())
    if As == Al:
        out.update(analytic_pair(alloy, P * As, v, mode, T0))
    return out


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    sel = CASES if len(sys.argv) < 2 else [c for c in CASES if sys.argv[1] in c[0]]
    with Pool(3) as pool:
        res = pool.map(one, sel, chunksize=1)
    path = os.path.join(OUT, "fd_results.json")
    old = json.load(open(path)) if os.path.exists(path) else []
    keep = {r["label"]: r for r in old}
    for r in res:
        keep[r["label"]] = r
    json.dump(list(keep.values()), open(path, "w"), indent=1)
    for r in res:
        print(f"{r['label']:36s} FD depth {r['fd_depth']*1e3:.3f} width {r['fd_width']*1e3:.3f} mm "
              f"| ET depth {r.get('et_depth', float('nan'))*1e3:.3f} width {r.get('et_width', float('nan'))*1e3:.3f} "
              f"| Ros depth {r.get('ros_depth', float('nan'))*1e3:.3f} | {r['seconds']:.0f} s cg_fail {r['cg_fail']}")
