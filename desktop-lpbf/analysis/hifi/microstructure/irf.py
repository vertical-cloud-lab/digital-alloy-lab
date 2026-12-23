"""Interfacial response functions for ExaCA (issue 503): dendrite-tip growth speed against undercooling, V(dT), for
the candidate aluminum alloys, from a multicomponent dendrite-tip model, fitted to ExaCA's power law V = A dT^B.

Model (model; inputs labeled lit / est): the LGK/KGT tip solution with the Rappaz-Boettinger multicomponent sum. For a
tip speed V and radius R, each solute i has a Peclet number Pe_i = V R / (2 D_i), an Ivantsov supersaturation
Iv(Pe_i), a tip liquid composition C*_i = C0_i / (1 - (1 - k_i(V)) Iv(Pe_i)), and a gradient G_i = -V (1 - k_i) C*_i / D_i.
Marginal stability sets R^2 = Gamma / (sigma* sum_i m_i G_i xi_i) (Trivedi's xi_i for high Peclet numbers), and the
undercooling is dT = sum_i m_i (C0_i - C*_i) + 2 Gamma / R. k_i(V) follows Aziz's solute trapping with V_D = 5 m/s
(est). The thermal undercooling of the tip is left out (alloy dendrites, as ExaCA's own files assume).

Check: the same model for AlSi10Mg against ExaCA's shipped examples/Materials/AlSi10Mg.json (V = 7.3e-8 dT^3.34).

    python irf.py --out out/        # writes <alloy>.json for ExaCA and irf.csv, prints the fits
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib

import numpy as np
from scipy.special import exp1

GAMMA = 2.4e-7            # K m, Gibbs-Thomson coefficient of aluminum (lit, Gunduz & Hunt)
SIGMA_STAR = 1 / (4 * math.pi ** 2)
V_D = 5.0                 # m/s, diffusive speed for solute trapping (est)
D_L = 3.0e-9              # m2/s, solute diffusivity in liquid aluminum near the liquidus (lit, 2-5e-9)
# solute: (C0 wt%, m K/wt%, k)  -- nominal compositions (lit: AA registration midpoints); slopes and partition
# coefficients from the Al-rich binaries (lit: Mondolfo; Al-Zn m -1.6, k 0.4; Al-Fe k 0.03)
ALLOYS = {
    "AlSi10Mg": dict(solutes={"Si": (10.0, -6.6, 0.13), "Mg": (0.35, -5.6, 0.40)}, freezing_range=13.0),
    "6061": dict(solutes={"Mg": (1.0, -5.6, 0.40), "Si": (0.6, -6.6, 0.13), "Cu": (0.28, -3.4, 0.17),
                          "Fe": (0.35, -3.0, 0.03)}, freezing_range=70.0),
    "7075": dict(solutes={"Zn": (5.6, -1.6, 0.40), "Mg": (2.5, -5.6, 0.40), "Cu": (1.6, -3.4, 0.17)},
                 freezing_range=158.0),
    "2024": dict(solutes={"Cu": (4.4, -3.4, 0.17), "Mg": (1.5, -5.6, 0.40), "Mn": (0.6, -1.6, 0.90)},
                 freezing_range=136.0),
    "AlMg5083": dict(solutes={"Mg": (4.45, -5.6, 0.40), "Mn": (0.7, -1.6, 0.90)}, freezing_range=64.0),
}
# freezing_range: the repo's T_liq - T_sol (200w-induction/models/alloys.py), K


def iv(p):
    """Ivantsov function p e^p E1(p); asymptotic series above p = 30 (e^p overflows)."""
    p = float(p)
    if p > 30:
        return 1 - 1 / p + 2 / p ** 2 - 6 / p ** 3 + 24 / p ** 4
    return p * math.exp(p) * float(exp1(p))


def tip(v, solutes):
    """Undercooling (total, constitutional, curvature) and tip radius at tip speed v (m/s)."""
    r = 1e-6
    for _ in range(400):
        den, cstar = 0.0, {}
        for s, (c0, m, k0) in solutes.items():
            k = (k0 + v / V_D) / (1 + v / V_D)
            pe = v * r / (2 * D_L)
            cs = c0 / (1 - (1 - k) * iv(pe))
            g = -v * (1 - k) * cs / D_L
            xi = 1 - 2 * k / (math.sqrt(1 + 1 / (SIGMA_STAR * pe ** 2)) - 1 + 2 * k)
            den += m * g * xi
            cstar[s] = cs
        r_new = math.sqrt(GAMMA / (SIGMA_STAR * den)) if den > 0 else 10 * r
        r_new = min(max(r_new, 1e-10), 1e-3)
        if abs(r_new - r) < 1e-6 * r:
            r = r_new
            break
        r = 0.5 * r + 0.5 * r_new
    dtc = sum(m * (c0 - cstar[s]) for s, (c0, m, k0) in solutes.items())
    dtr = 2 * GAMMA / r
    return dtc + dtr, dtc, dtr, r


def fit(name, vmin=1e-3, vmax=2.0):
    vs = np.logspace(math.log10(vmin), math.log10(vmax), 60)
    rows = [(v, *tip(v, ALLOYS[name]["solutes"])) for v in vs]
    dt = np.array([r[1] for r in rows])
    b, loga = np.polyfit(np.log(dt), np.log(vs), 1)
    return dict(A=float(math.exp(loga)), B=float(b)), rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="out")
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    lines = ["alloy,V_m_s,dT_K,dT_constitutional_K,dT_curvature_K,tip_radius_m"]
    print("alloy        A (m/s/K^B)   B      dT at 0.01 / 0.1 / 1 m/s (K)")
    for name in ALLOYS:
        c, rows = fit(name)
        for r in rows:
            lines.append(f"{name},{r[0]:.5g},{r[1]:.5g},{r[2]:.5g},{r[3]:.5g},{r[4]:.5g}")
        mat = {"function": "power", "coefficients": {"A": c["A"], "B": c["B"], "C": 0},
               "freezing_range": ALLOYS[name]["freezing_range"],
               "_source": "issue 503 hifi/microstructure/irf.py: multicomponent LGK/KGT tip model fitted over 1e-3-2 m/s (model)"}
        (out / f"{name}.json").write_text(json.dumps(mat, indent=3) + "\n")
        dts = [tip(v, ALLOYS[name]["solutes"])[0] for v in (0.01, 0.1, 1.0)]
        print(f"{name:12s} {c['A']:.3e}    {c['B']:.3f}  {dts[0]:6.1f} / {dts[1]:6.1f} / {dts[2]:6.1f}")
    (out / "irf.csv").write_text("\n".join(lines) + "\n")
    # ExaCA's own AlSi10Mg file for comparison
    ex = dict(A=7.3e-8, B=3.34)
    for v in (0.01, 0.1, 1.0):
        print(f"ExaCA AlSi10Mg.json: dT at {v:g} m/s = {(v / ex['A']) ** (1 / ex['B']):.1f} K")


if __name__ == "__main__":
    main()
