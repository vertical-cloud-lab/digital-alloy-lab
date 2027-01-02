"""Process-window sweep: alloy x heat source x preheat x travel speed (issue 469).

For each case the Eagar-Tsai (thick substrate) and 2D Gaussian thin-wall solutions give the
net absorbed power needed to reach each criterion; delivered power = (net + powder) / coupling.

Criteria (stated in README.md):
  layer height h, bead width w: laser h = 0.5 mm, w = 1 mm; arc h = 1.5 mm, w = 4 mm.
  * fusion (lack-of-fusion boundary, base): total pool depth >= 1.5 h, i.e. the liquidus
    isotherm reaches 0.5 h below the previous layer's top surface, AND width >= w (thick).
    Strict variant: penetration into the previous layer >= 1.5 h.
  * over-melting: penetration > 3 h (dilution > 75 %) or width > 2.5 w (thick); on a thin wall,
    penetration > 4 h (the pool spans more than four layers; wall slumps).
  * keyhole (lasers): normalized enthalpy dH/h_s > pi Tb/Tm (King et al. 2014,
    doi:10.1016/j.jmatprotec.2014.06.005). Reported separately, not used as a boundary: the
    power at which the pure-conduction peak surface temperature reaches the boiling point
    ("vapor onset"), which overstates peak temperatures because it has no Marangoni flow.
  * start-up: the peak surface temperature reaches the liquidus with the SOLID absorptance
    (no pool yet); compare with the fusion power, which uses the pool (liquid) absorptance.
Powder sink: the deposited bead (parabolic, area 2/3 w h) must be heated from T0 and melted,
paid from the absorbed power (in-flight beam heating of powder neglected).
"""
from __future__ import annotations

import csv
import os
import sys
from multiprocessing import Pool

import numpy as np

import analytic as an
from materials import ALLOYS, ORDER, SOURCES, coupling

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
T0S = (298.15, 473.15, 673.15)
SPEEDS = {"laser": (2, 3, 5, 7.5, 10, 15, 20, 30), "arc": (1, 2, 3, 5, 7.5, 10)}
SIGMAS = {"laser": 0.25e-3, "GTAW": 1.5e-3, "PTA": 1.0e-3}


def geometry(kind):
    if kind == "laser":
        return dict(h=0.5e-3, w=1.0e-3, t=1.0e-3, dmax=3e-3)
    return dict(h=1.5e-3, w=4.0e-3, t=4.0e-3, dmax=9e-3)


def case(args):
    akey, skey, T0, v_mm = args
    a = ALLOYS[akey]
    kind = "laser" if skey == "laser" else "arc"
    sigma = SIGMAS[skey]
    g = geometry(kind)
    v = v_mm * 1e-3
    k = a.k_avg(T0)
    alpha = a.alpha_avg(T0)
    rc = a.rho * a.c_avg(T0)
    dT = a.Tl - T0
    pe = an.profiles("et3d", v, sigma, k, alpha, rc, g["dmax"])
    pw = an.profiles("wall2d", v, sigma, k, alpha, rc, g["dmax"], t_wall=g["t"])
    h, w = g["h"], g["w"]
    P_powder = a.rho * (2.0 / 3.0) * w * h * v * a.melt_enthalpy(T0)
    res = dict(alloy=akey, source_class=skey, T0_C=round(T0 - 273.15), v_mm_s=v_mm,
               k_avg=k, alpha_avg_mm2_s=alpha * 1e6, P_powder_W=P_powder)
    # thick substrate (net absorbed, W)
    res["net_fusion_thick"] = max(an.power_for(pe, "g_depth", 0.5 * h, dT), an.power_for(pe, "g_width", 0.5 * w, dT))
    res["net_fusion_strict_thick"] = max(an.power_for(pe, "g_depth", 1.5 * h, dT), an.power_for(pe, "g_width", 0.5 * w, dT))
    res["net_overmelt_thick"] = min(an.power_for(pe, "g_depth", 3 * h, dT), an.power_for(pe, "g_width", 1.25 * w, dT))
    # keyhole: King et al. (2014) normalized enthalpy dH/h_s = A P / (pi h_s sqrt(a v r^3)) > pi Tb/Tm
    # with h_s = rho c Tm and r the 1/e^2 beam radius (lasers only; arcs: not applicable)
    h_s = a.rho * a.c_avg(298.15) * a.Tl
    r_b = 2 * sigma
    kh = (np.pi * a.Tb / a.Tl) * np.pi * h_s * np.sqrt(alpha * v * r_b**3) if kind == "laser" else np.inf
    res["net_keyhole_thick"] = kh
    res["net_keyhole_wall"] = kh
    # vaporization onset of the pure-conduction solution (peak surface temperature = boiling)
    res["net_vapor_thick"] = (a.Tb - T0) / pe["g_peak"]
    res["net_start_thick"] = dT / pe["g_peak"]
    # thin wall
    res["net_fusion_wall"] = an.power_for(pw, "g_depth", 0.5 * h, dT)
    res["net_fusion_strict_wall"] = an.power_for(pw, "g_depth", 1.5 * h, dT)
    res["net_overmelt_wall"] = an.power_for(pw, "g_depth", 4 * h, dT)
    res["net_vapor_wall"] = (a.Tb - T0) / pw["g_peak"]
    res["net_start_wall"] = dT / pw["g_peak"]
    # pool size curves at a few absorbed powers (for plots)
    Pgrid = np.geomspace(20, 20000, 61)
    res["_P"] = Pgrid
    res["_depth_thick"] = an.size_at(pe, "g_depth", Pgrid, dT)
    res["_width_thick"] = 2 * an.size_at(pe, "g_width", Pgrid, dT)
    res["_depth_wall"] = an.size_at(pw, "g_depth", Pgrid, dT)
    return res


def delivered(res, alloy, src):
    (s_pol, s_ox), (lo, base, hi) = coupling(alloy, src)
    out = {}
    pp = res["P_powder_W"]
    for geo in ("thick", "wall"):
        out[f"P_fusion_{geo}"] = (res[f"net_fusion_{geo}"] + pp) / base
        out[f"P_fusion_strict_{geo}"] = (res[f"net_fusion_strict_{geo}"] + pp) / base
        out[f"P_fusion_{geo}_lowA"] = (res[f"net_fusion_{geo}"] + pp) / lo
        out[f"P_fusion_{geo}_highA"] = (res[f"net_fusion_{geo}"] + pp) / hi
        out[f"P_overmelt_{geo}"] = (res[f"net_overmelt_{geo}"] + pp) / base
        out[f"P_keyhole_{geo}"] = (res[f"net_keyhole_{geo}"] + pp) / base
        out[f"P_vapor_onset_{geo}"] = (res[f"net_vapor_{geo}"] + pp) / base
        out[f"P_start_{geo}_polished"] = res[f"net_start_{geo}"] / s_pol
        out[f"P_start_{geo}_oxidized"] = res[f"net_start_{geo}"] / s_ox
        upper = min(out[f"P_overmelt_{geo}"], out[f"P_keyhole_{geo}"])
        out[f"window_{geo}"] = bool(out[f"P_fusion_{geo}"] < upper)
    out["A_start_polished"], out["A_start_oxidized"] = s_pol, s_ox
    out["A_pool_low"], out["A_pool_base"], out["A_pool_high"] = lo, base, hi
    return out


def main(nproc=3):
    os.makedirs(OUT, exist_ok=True)
    jobs = []
    for akey in ORDER:
        for skey in ("laser", "GTAW", "PTA"):
            kind = "laser" if skey == "laser" else "arc"
            for T0 in T0S:
                for v in SPEEDS[kind]:
                    jobs.append((akey, skey, T0, v))
    with Pool(nproc) as pool:
        results = pool.map(case, jobs, chunksize=4)
    rows = []
    curves = {}
    for r in results:
        a = ALLOYS[r["alloy"]]
        srcs = ["IR1070", "G515", "B450"] if r["source_class"] == "laser" else [r["source_class"]]
        for skey in srcs:
            d = delivered(r, a, SOURCES[skey])
            row = {k: v for k, v in r.items() if not k.startswith("_")}
            row["source"] = skey
            row.update(d)
            rows.append(row)
        curves[(r["alloy"], r["source_class"], r["T0_C"], r["v_mm_s"])] = (r["_P"], r["_depth_thick"], r["_width_thick"], r["_depth_wall"])
    keys = list(rows[0].keys())
    with open(os.path.join(HERE, "process_windows.csv"), "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=keys)
        wr.writeheader()
        for row in rows:
            wr.writerow({k: (f"{v:.4g}" if isinstance(v, float) else v) for k, v in row.items()})
    np.save(os.path.join(OUT, "curves.npy"), curves, allow_pickle=True)
    print(f"{len(rows)} rows written")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 3)
