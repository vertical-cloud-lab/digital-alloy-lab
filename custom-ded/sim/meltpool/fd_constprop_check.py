"""Discretization check: FV model with constant properties (k_avg, c_avg, tiny latent heat) vs Eagar-Tsai."""
import copy
import json
import os

import numpy as np

import analytic as an
import fd3d
from materials import ALLOYS

HERE = os.path.dirname(os.path.abspath(__file__))
if __name__ == "__main__":
    out = []
    for key, P in (("Cu", 1300.0), ("CuNi70", 300.0)):
        a = copy.deepcopy(ALLOYS[key])
        T0 = 298.15
        kav, cav = a.k_avg(T0), a.c_avg(T0)
        a.kT = (np.array([200.0, 5000.0]), np.array([kav, kav]))
        a.k_liq = kav
        a.cT = (np.array([200.0, 5000.0]), np.array([cav, cav]))
        a.c_liq = cav
        a.L = 1.0
        r = fd3d.run(a, P, 0.010, 0.25e-3, 1.0, 1.0, eps=0.0)
        pe = an.profiles("et3d", 0.010, 0.25e-3, kav, kav / (a.rho * cav), a.rho * cav, 3e-3)
        dT = a.Tl - T0
        res = dict(alloy=key, P_abs=P, fd_depth_mm=r["depth"] * 1e3, fd_width_mm=r["width"] * 1e3,
                   et_depth_mm=float(an.size_at(pe, "g_depth", P, dT)) * 1e3,
                   et_width_mm=float(2 * an.size_at(pe, "g_width", P, dT)) * 1e3)
        out.append(res)
        print(res, flush=True)
    json.dump(out, open(os.path.join(HERE, "out", "fd_constprop_check.json"), "w"), indent=1)
