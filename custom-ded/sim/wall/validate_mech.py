"""Checks of the plane-stress thermo-elastic-plastic FE (mech.py) against closed-form cases (issue 469).

1. Bimetal strip (Timoshenko 1925, J. Opt. Soc. Am. 11:233, doi:10.1364/JOSA.11.000233): a wall as long as the
   plate with a uniform shrinkage strain, elastic. FE curvature at mid-span vs the two-layer beam formula
   kappa = de * d / ((E1 I1 + E2 I2) (1/(E1 A1) + 1/(E2 A2)) + d^2). Run with and without the shear B-bar to
   show the bending (shear-locking) error of plain bilinear quads.
2. Fully constrained bar heated to 600 C and cooled (perfect plasticity): the residual stress must equal the
   room-temperature yield strength (textbook result for a restrained bar, e.g. Masubuchi 1980).
3. Stoney/beam bound for the design wall: the bow if the whole 60 x 40 x 2 mm wall sat at its room-temperature
   yield strength in tension (an upper bound on the tendon force), from beam theory, for comparison with the FE.
Writes out/validate_mech.json.
"""
from __future__ import annotations

import json
import os

import numpy as np

import props
from mech import WallMech, WallMesh

HERE = os.path.dirname(os.path.abspath(__file__))


def bimetal(shear_bbar=True, H=20e-3, de=1e-3):
    xf = np.linspace(-75e-3, 75e-3, 151)
    zp = np.array([-10.0, -7.2192, -4.9772, -3.3164, -2.0863, -1.175, -0.5, 0.0]) * 1e-3
    nl = int(round(H / 0.5e-3))
    mesh = WallMesh(xf, zp, nl, 0.5e-3, 150e-3, 2e-3, 150e-3, shear_bbar=shear_bbar)
    mm = WallMech(mesh, "NAB", sy_scale=1e6)
    mm.active[:] = True
    mm.eig = np.where(mesh.layer >= 0, -de, 0.0)
    mm.solve_increment(np.full(mesh.Ne, 20.0))
    x, d, bow = mm.bow()
    mid = np.abs(x) < 37.5e-3
    a = np.polyfit(x[mid], d[mid], 2)[0]
    kfe = -2 * a  # concave up (ends up) -> positive curvature with the sign convention below
    E = props.MATS["NAB"].E0
    A1, I1 = 150e-3 * 10e-3, 150e-3 * 10e-3 ** 3 / 12
    A2, I2 = 2e-3 * H, 2e-3 * H ** 3 / 12
    dd = (10e-3 + H) / 2
    kan = de * dd / ((E * I1 + E * I2) * (1 / (E * A1) + 1 / (E * A2)) + dd ** 2)
    return dict(shear_bbar=shear_bbar, wall_height_mm=H * 1e3, kappa_fe=abs(kfe), kappa_beam=kan,
                err_pct=100 * (abs(kfe) - kan) / kan, bow_fe_mm=bow * 1e3, bow_beam_mm=kan * 0.15 ** 2 / 8 * 1e3)


def constrained_bar(Tmax=600.0, n=20):
    m = props.MATS["NAB"]
    hf = m.H_frac
    m.H_frac = 0.0
    xf = np.array([-1e-3, 0.0, 1e-3])
    zp = np.array([-1e-3, 0.0])
    mesh = WallMesh(xf, zp, 1, 0.5e-3, 0.0, 2e-3, 2e-3)
    mm = WallMech(mesh, "NAB")
    X = mesh.X
    nodes = np.arange(6)  # the six plate nodes
    fix = list(2 * nodes)  # all x fixed -> total longitudinal strain zero
    fix.append(2 * nodes[0] + 1)
    mm.fix = np.array(sorted(fix))
    path = np.concatenate([np.linspace(20, Tmax, n), np.linspace(Tmax, 20, n)[1:]])
    hist = []
    for T in path:
        mm.solve_increment(np.full(mesh.Ne, T))
        hist.append(float(mm.sig[0, :, 0].mean()))
    m.H_frac = hf
    return dict(T_max_C=Tmax, sxx_residual_MPa=hist[-1] / 1e6, sy_20C_MPa=float(m.sy(20.0)) / 1e6,
                sxx_min_MPa=min(hist) / 1e6, sy_Tmax_MPa=float(m.sy(Tmax)) / 1e6,
                err_pct=100 * (hist[-1] - float(m.sy(20.0))) / float(m.sy(20.0)))


def yield_bound(mat="NAB", Lw=60e-3, Hw=40e-3, tw=2e-3):
    """Bow if the wall carried sy0 in tension over its full section (beam theory, wall over the middle 60 mm)."""
    m = props.MATS[mat]
    E = m.E0
    A1, I1 = 150e-3 * 10e-3, 150e-3 * 10e-3 ** 3 / 12
    A2, I2 = tw * Hw, tw * Hw ** 3 / 12
    yc = (A1 * (-5e-3) + A2 * (Hw / 2)) / (A1 + A2)
    EI = E * (I1 + A1 * (-5e-3 - yc) ** 2 + I2 + A2 * (Hw / 2 - yc) ** 2)
    F = m.sy0 * A2
    e = Hw / 2 - yc
    M = F * e
    kappa = M / EI
    # moment acts over the wall length only: deflection of a simply supported 150 mm beam
    L, a = 0.15, Lw
    b = (L - a) / 2
    bow = kappa * (a ** 2 / 8 + a * b / 2)  # midspan deflection with a constant-curvature middle segment
    return dict(mat=mat, tendon_force_kN=F / 1e3, kappa_per_m=kappa, bow_mm=bow * 1e3)


if __name__ == "__main__":
    out = dict(bimetal=[bimetal(True), bimetal(False), bimetal(True, H=5e-3)],
               constrained_bar=constrained_bar(),
               yield_bound=[yield_bound(k) for k in props.ORDER])
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    with open(os.path.join(HERE, "out", "validate_mech.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))
