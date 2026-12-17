"""Optical constants and reflectances at 1,080 nm for the CuDED-1 back-reflection study (issue 514).

Normal-incidence reflectances R0 = 1 - absorptance. The absorptances repeat the melt-pool model's table
(custom-ded/sim/meltpool/materials.py, sources in custom-ded/survey/physics.md section 1); `check.py` asserts that the
two agree. For back reflection the worst case is the LOW absorptance (high reflectance), so every material carries a
`liquid` (base), `liquid_hi` (the melt-pool model's low absorptance, the worst case here) and `liquid_lo` value.

Angle dependence: each R0 is turned into a complex index n + ik on the line through the measured indices of copper,
nickel and iron at 1,080 nm (Johnson and Christy 1972 and 1974, read from the refractiveindex.info database,
https://refractiveindex.info, files data/main/{Cu,Ni,Fe}/nk/Johnson.yml), so that R(theta) has a metal's shape.
Measured indices at 1,080 nm (linear interpolation between the tabulated 0.984 and 1.088 um points):
    Cu 0.357 + 7.156i (R0 0.973), Ni 2.637 + 5.901i (R0 0.781), Fe 2.966 + 4.039i (R0 0.630).
Everything except those three indices is an estimate on that line.
"""
from __future__ import annotations

import numpy as np

LAM_MM = 1.080e-3
N_FS = 1.4496          # fused silica at 1,080 nm (Malitson 1965 dispersion formula)

NK_CU = 0.357 + 7.156j
NK_NI = 2.637 + 5.901j
NK_FE = 2.966 + 4.039j


def fresnel_R(cos_i, n_c):
    """Unpolarized reflectance of a metal (complex index n_c) from air, at incidence cosine cos_i."""
    c = np.clip(np.abs(cos_i), 0.0, 1.0)
    s2 = 1.0 - c * c
    root = np.sqrt(n_c * n_c - s2 + 0j)
    rs = (c - root) / (c + root)
    rp = (n_c * n_c * c - root) / (n_c * n_c * c + root)
    return 0.5 * (np.abs(rs) ** 2 + np.abs(rp) ** 2)


def _R0(n_c):
    return float(fresnel_R(1.0, n_c))


def index_for_R(R0: float) -> complex:
    """Complex index with normal reflectance R0, on the Cu -> Ni -> Fe line (piecewise linear in n and k)."""
    path = [NK_CU, NK_NI, NK_FE]
    # extend past Cu for R0 above 0.973 and past Fe for R0 below 0.630
    lo, hi = 0.0, 2.0
    if R0 >= _R0(NK_CU):
        return NK_CU
    if R0 <= _R0(NK_FE):
        # scale Fe's k down until R0 is met (more absorbing metal)
        a, b = 0.2, 1.0
        for _ in range(60):
            m = 0.5 * (a + b)
            if _R0(NK_FE.real + 1j * NK_FE.imag * m) > R0:
                b = m
            else:
                a = m
        return NK_FE.real + 1j * NK_FE.imag * 0.5 * (a + b)

    def at(t):
        i = min(int(t), 1)
        u = t - i
        return path[i] * (1 - u) + path[i + 1] * u

    for _ in range(80):
        m = 0.5 * (lo + hi)
        if _R0(at(m)) > R0:
            lo = m
        else:
            hi = m
    return at(0.5 * (lo + hi))


# Absorptances at 1,070-1,080 nm, as in custom-ded/sim/meltpool/materials.py (IR row):
#   start = (polished, oxidized) solid at room temperature; pool = (low, base, high) liquid.
ABSORPTANCE = {
    "Cu": {"start": (0.03, 0.10), "pool": (0.10, 0.15, 0.30)},
    "CuNi90": {"start": (0.06, 0.15), "pool": (0.12, 0.20, 0.35)},
    "CuNi70": {"start": (0.085, 0.20), "pool": (0.15, 0.22, 0.38)},
    "NAB": {"start": (0.05, 0.15), "pool": (0.12, 0.18, 0.33)},
}
LABEL = {"Cu": "Cu", "CuNi90": "CuNi 90/10", "CuNi70": "CuNi 70/30", "NAB": "NAB"}

# Hot solid (near the solidus) at 1,080 nm: copper about 5 % (Helm et al. 2020, https://doi.org/10.1007/s40194-020-00849-8,
# abstract, via survey/physics.md); for the alloys the polished value plus the same 2 points (estimate).
HOT_SOLID_ABS = {"Cu": 0.05, "CuNi90": 0.08, "CuNi70": 0.105, "NAB": 0.07}

# Mild-steel start pad. Polished: Fe optical constants (R0 0.63). Mill-scale or oxidized: absorptance about 0.6-0.7
# (estimate), liquid steel about 0.35 (estimate).
STEEL = {"polished": 1 - 0.63, "oxidized": 0.65, "liquid": 0.35}


class Material:
    """A surface state with its normal reflectance and complex index."""

    def __init__(self, name: str, R0: float):
        self.name = name
        self.R0 = float(R0)
        self.n = index_for_R(R0)

    def R(self, cos_i):
        return fresnel_R(cos_i, self.n)

    def __repr__(self):
        return f"Material({self.name}, R0={self.R0:.3f}, n={self.n.real:.2f}+{self.n.imag:.2f}i)"


def states(alloy: str) -> dict[str, Material]:
    """The surface states of one alloy used by the study."""
    a = ABSORPTANCE[alloy]
    out = {
        "polished": Material(f"{alloy} polished", 1 - a["start"][0]),
        "oxidized": Material(f"{alloy} oxidized", 1 - a["start"][1]),
        "hot": Material(f"{alloy} hot solid", 1 - HOT_SOLID_ABS[alloy]),
        "liquid_hi": Material(f"{alloy} liquid (low absorptance)", 1 - a["pool"][0]),
        "liquid": Material(f"{alloy} liquid (base)", 1 - a["pool"][1]),
        "liquid_lo": Material(f"{alloy} liquid (high absorptance)", 1 - a["pool"][2]),
    }
    if alloy == "Cu":
        out["polished"] = Material("Cu polished (J&C)", _R0(NK_CU))
        out["polished"].n = NK_CU
    return out


def steel_states() -> dict[str, Material]:
    return {
        "polished": Material("steel polished (Fe J&C)", 1 - STEEL["polished"]),
        "oxidized": Material("steel oxidized", 1 - STEEL["oxidized"]),
        "liquid": Material("steel liquid", 1 - STEEL["liquid"]),
    }


ALLOYS = ["Cu", "NAB", "CuNi90", "CuNi70"]

if __name__ == "__main__":
    for al in ALLOYS:
        for k, m in states(al).items():
            th = np.radians([0, 30, 60, 80])
            print(f"{al:7s} {k:10s} {m}  R(0,30,60,80 deg) = {np.round(m.R(np.cos(th)), 3)}")
    for k, m in steel_states().items():
        print("steel", k, m)
