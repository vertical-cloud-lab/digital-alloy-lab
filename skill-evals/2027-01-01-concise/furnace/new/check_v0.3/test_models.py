"""Checks of the heat-flow models against closed-form cases, before any design number is trusted.
Run: .venv/bin/python -I check_v0.3/test_models.py  (from the working folder)"""
import os
import sys
import numpy as np
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from thermal2d import FurnaceModel, F_dd, enclosure_vf, radiosity, h_nat_hcyl, h_rad, SIGMA, K0  # noqa: E402

ROOT = os.path.dirname(HERE)
p03 = yaml.safe_load(open(os.path.join(ROOT, 'furnace', 'furnace_params_v0.3.yaml')))
a = yaml.safe_load(open(os.path.join(HERE, 'assumptions.yaml')))
out = {}

# 1. disk-to-disk view factor, R = L: textbook value 0.382
v = F_dd(1.0, 1.0)
assert abs(v - 0.38197) < 1e-4, v
out['F_dd(R=L)'] = float(v)

# 2. enclosure: rows sum to 1, reciprocity
zf = np.linspace(-0.3, 0.3, 121)
F, A = enclosure_vf(zf, 0.035)
rs = F.sum(axis=1)
assert np.allclose(rs, 1, atol=1e-9), (rs.min(), rs.max())
assert np.allclose(A[:, None] * F, (A[:, None] * F).T, atol=1e-12)
out['vf_row_sum_max_err'] = float(np.abs(rs - 1).max())

# 3. radiosity conserves energy
T = np.linspace(1100, 100, len(A))
eps = np.full(len(A), 0.5)
G = radiosity(F, eps, T)
J = eps * SIGMA * (T + K0) ** 4 + (1 - eps) * G
net = (A * (J - G)).sum()
assert abs(net) < 1e-6 * (A * J).sum(), net
out['radiosity_net_W'] = float(net)

# 4. 2D model vs closed-form annulus at the mid-plane (constant k), and energy closure
m = FurnaceModel(p03, a, overrides={'k_board_const': 0.12})
r = m.solve(T_set=1100.0)
assert abs(r['energy_closure']) < 0.005, r['energy_closure']
T = m.T
j = 0
i_fo = m.i_fo
# the heater sits in the last former cell; take the first insulation cell's inner face temperature from the
# two cells either side (linear in ln r), then compare the radial flux out of the shell at the mid-plane
Gb, Rh, Ash, ij = m._bq['shell']
k_sh = list(zip(*ij)).index((m.rf.size - 2, j))
q_shell = Gb[k_sh] * (T[ij][k_sh] - m.Ta) / (2 * np.pi * m.r_out * m.dzz[j])    # W/m2 at mid-plane
T_ins_in = T[i_fo + 1, j]           # first insulation cell center
r_in_c = m.rc[i_fo + 1]
T_skin = T[ij][k_sh] - Gb[k_sh] * (T[ij][k_sh] - m.Ta) * Rh[k_sh]
q_1d = 0.12 * (T_ins_in - T_skin) / (m.r_out * np.log(m.r_out / r_in_c))
out['annulus_q_2d_W_m2'] = float(q_shell)
out['annulus_q_1d_W_m2'] = float(q_1d)
assert abs(q_shell / q_1d - 1) < 0.03, (q_shell, q_1d)
h = h_nat_hcyl(T_skin, m.Ta, 2 * m.r_out) + h_rad(T_skin, m.Ta, m.eps_shell)
assert abs(q_shell / (h * (T_skin - m.Ta)) - 1) < 0.02
out['energy_closure'] = r['energy_closure']

# 5. mesh refinement on the real design (k(T), radiation): halve both cell sizes
m1 = FurnaceModel(p03, a, dr=2.5e-3, dz=2.5e-3)
r1 = m1.solve(T_set=1100.0)
m2 = FurnaceModel(p03, a, dr=1.25e-3, dz=1.25e-3)
r2 = m2.solve(T_set=1100.0)
for key in ('heater_power_W', 'skin_shell_max_C', 'T_oring_C', 'T_heater_max_C'):
    out[f'mesh_{key}'] = (r1[key], r2[key])
assert abs(r1['heater_power_W'] / r2['heater_power_W'] - 1) < 0.02
assert abs(r1['T_oring_C'] - r2['T_oring_C']) < 5
out['cells'] = (r1['cells'], r2['cells'])
for k_, v_ in out.items():
    print(f'{k_}: {v_}')
print('ALL MODEL TESTS PASSED')
