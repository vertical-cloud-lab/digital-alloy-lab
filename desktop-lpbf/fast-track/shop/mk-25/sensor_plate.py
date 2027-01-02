"""MK-25's two thermocouples: what each reads, in the plate alone (Jan 1 2027; audit 4 H-1).

A plate-only finite-element model (scikit-fem, linear tetrahedra), written because the whole-bed model
(../../analysis/fea/ft_thermal.py, with extra probes) segfaulted inside gmsh's mesher on this runner (Jan 1). The
plate and its 6 mm substrate are one 6061 block, 112 x 51 x 30 mm (the grooves, socket and corner radii left out:
they are far from the probes or small), k = 167 W/m K, rho c = 2.70 g/cm3 x 896 J/kg K. The four cartridges are heat
sources in their Ø6 x 20 volumes from z 0.5. Probes sit 0.5 mm under the end of a 21 mm hole from below (z 20.5), as
the whole-bed model puts the first one.

  set point   the plate group at 30 W (thermal_t3.md, MK-27 as drawn: 24 to 31 W), losing it through the top to the
              box gas (h calibrated so the group's 30 W holds the substrate's top center at 200 °C), the sides to the
              well block at 200 °C across the 0.1 mm argon gap, and the underside to the well below;
  runaway     the loop's probe backed out of its hole, so the group runs at its full 200 W. The bed then heats
              at about 0.4 K/s, and the pattern of differences inside it settles to the quasi-steady one: the
              cartridges' 200 W against a uniform sink of 200 W (the plate's own heat capacity), adiabatic faces
              (the losses are a few tens of W against 200). It says how far each probe lags the hottest metal.

    python3 sensor_plate.py      -> sensor_plate.json
"""
import json
import math
import pathlib

import numpy as np
from skfem import Basis, BilinearForm, ElementTetP1, FacetBasis, LinearForm, MeshTet, asm, solve
from skfem.helpers import dot, grad

HERE = pathlib.Path(__file__).resolve().parent
K, RHOC = 167.0, 2700.0 * 896.0
LX, LY, HP, SUB = 0.112, 0.051, 0.024, 0.006
HEATERS = [(-0.036, -0.012), (0.036, -0.012), (-0.036, 0.013), (0.036, 0.013)]
R_H, Z0_H, Z1_H = 0.003, 0.0005, 0.0205
PROBES = {"loop_tc_0_13": (0.0, 0.013), "limit_tc_12_13": (0.012, 0.013), "alt_18_13": (0.018, 0.013),
          "alt_36_0p5": (0.036, 0.0005)}
Z_PROBE = 0.0205

xs = np.linspace(-LX / 2, LX / 2, 57)
ys = np.linspace(-LY / 2, LY / 2, 35)
zs = np.r_[np.linspace(0.0, HP, 17), np.linspace(HP, HP + SUB, 5)[1:]]
mesh = MeshTet.init_tensor(xs, ys, zs)
basis = Basis(mesh, ElementTetP1())
cen = mesh.p[:, mesh.t].mean(axis=1)
inside = np.zeros(mesh.t.shape[1], bool)
for hx, hy in HEATERS:
    inside |= (np.hypot(cen[0] - hx, cen[1] - hy) <= R_H) & (cen[2] >= Z0_H) & (cen[2] <= Z1_H)
vol_e = np.abs(np.linalg.det(np.stack([mesh.p[:, mesh.t[i]] - mesh.p[:, mesh.t[0]] for i in (1, 2, 3)], axis=1)
                             .transpose(2, 0, 1))) / 6.0
V_heat = vol_e[inside].sum()
V_all = vol_e.sum()
src_e = basis.zeros()


@BilinearForm
def lap(u, v, w):
    return K * dot(grad(u), grad(v))


@LinearForm
def unit(v, w):
    return 1.0 * v


def heat_vector(Q):
    """the cartridges' Q (W) as a load vector on the nodes, element by element"""
    f = np.zeros(mesh.p.shape[1])
    q = Q / V_heat
    for e in np.nonzero(inside)[0]:
        f[mesh.t[:, e]] += q * vol_e[e] / 4.0
    return f


A = asm(lap, basis)
P = basis.probes(np.array([[x, y, Z_PROBE] for x, y in PROBES.values()]).T)
top_c = basis.probes(np.array([[0.0], [0.0], [HP + SUB]]))


def robin(h, facets):
    fb = FacetBasis(mesh, ElementTetP1(), facets=facets)

    @BilinearForm
    def m(u, v, w):
        return h * u * v

    @LinearForm
    def l(v, w):
        return h * v

    return asm(m, fb), asm(l, fb)


f_top = mesh.facets_satisfying(lambda x: np.isclose(x[2], HP + SUB))
f_bot = mesh.facets_satisfying(lambda x: np.isclose(x[2], 0.0))
f_side = mesh.facets_satisfying(lambda x: np.isclose(np.abs(x[0]), LX / 2) | np.isclose(np.abs(x[1]), LY / 2))
k_ar = 0.030                                            # argon near 200 °C
h_side = k_ar / 0.1e-3 + 4 * 0.1 * 5.67e-8 * 473.0 ** 3  # the 0.1 mm gap to the block, plus radiation
h_bot, T_bot = 8.0, 150.0                               # the underside to the well below (estimate)
T_gas, T_block = 40.0, 200.0


def set_point(Q=30.0):
    # find the top's h so that Q holds the substrate top center at 200 °C
    lo, hi = 1.0, 400.0
    for _ in range(50):
        h_top = 0.5 * (lo + hi)
        Mt, lt = robin(h_top, f_top)
        Ms, ls = robin(h_side, f_side)
        Mb, lb = robin(h_bot, f_bot)
        T = solve(A + Mt + Ms + Mb, heat_vector(Q) + T_gas * lt + T_block * ls + T_bot * lb)
        if (top_c @ T)[0] > 200.0:
            lo = h_top
        else:
            hi = h_top
    return T, h_top


T_sp, h_top = set_point()
sp = {k: round(float(v), 2) for k, v in zip(PROBES, P @ T_sp)}
sp.update(sub_top_center=round(float((top_c @ T_sp)[0]), 2), plate_max=round(float(T_sp.max()), 2),
          plate_min=round(float(T_sp.min()), 2), h_top_W_m2K=round(h_top, 1))

# runaway: 200 W in, the same 200 W as a uniform sink (heat capacity), adiabatic; pin the mean to 0
Q = 200.0
f = heat_vector(Q) - Q / V_all * asm(unit, basis)
n = A.shape[0]
ones = asm(unit, basis)
# augment with the mean constraint (Lagrange multiplier)
import scipy.sparse as sp_  # noqa: E402
Aa = sp_.bmat([[A, ones[:, None]], [ones[None, :], None]]).tocsr()
sol = sp_.linalg.spsolve(Aa, np.r_[f, 0.0])
theta = sol[:n]
ra = {k: round(float(v), 2) for k, v in zip(PROBES, P @ theta)}
ra.update(hottest=round(float(theta.max()), 2), coolest=round(float(theta.min()), 2),
          sub_top_center=round(float((top_c @ theta)[0]), 2))
mass_J_K = RHOC * V_all
out = dict(model=__doc__.split("\n\n")[0], nodes=int(mesh.p.shape[1]), heater_volume_mm3=round(V_heat * 1e9, 0),
           heat_capacity_J_K=round(mass_J_K, 0),
           set_point_30W=sp,
           set_point_limit_minus_loop_K=round(sp["limit_tc_12_13"] - sp["loop_tc_0_13"], 2),
           runaway_200W_pattern_K_about_the_mean=ra,
           runaway_limit_minus_loop_K=round(ra["limit_tc_12_13"] - ra["loop_tc_0_13"], 2),
           runaway_hottest_over_limit_K=round(ra["hottest"] - ra["limit_tc_12_13"], 2),
           runaway_rate_K_s=round((Q - 40.0) / mass_J_K, 3),
           runaway_201_to_240_s=round(39.0 / ((Q - 40.0) / mass_J_K), 0))
(HERE / "sensor_plate.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
