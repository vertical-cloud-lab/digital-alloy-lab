"""Checks of the beam code against closed-form results, and a mesh check of the frame model.
Usage: python verify_model.py -> results_verify.json"""
import json, math
import numpy as np
import scipy.linalg as sla
import frame_beam_model as F

SEC = F.sections()
out = {}
# 1. cantilever 30-3030, 500 mm: first bending frequency and tip deflection under 10 N
m = F.Model()
nd = m.member((0, 0, 0), (500.0, 0, 0), "30", hmax=25.0)
for d in range(6):
    m.fix.add((nd["a"], d))
K, M, T = m.assemble(SEC)
Kr, Mr = T.T @ K @ T, T.T @ M @ T
w2 = sla.eigh(Kr, Mr, eigvals_only=True, subset_by_index=[0, 3])
s = SEC["30"]
f_euler = 3.5160 / (2 * math.pi) * math.sqrt(s["E"] * s["Iy"] / (s["m"] * 500.0 ** 4))
Ff = np.zeros(K.shape[0]); Ff[6 * nd["b"] + 2] = 10.0
u = T @ np.linalg.solve(Kr, T.T @ Ff)
d_euler = 10.0 * 500.0 ** 3 / (3 * s["E"] * s["Iy"])
d_shear = 10.0 * 500.0 / (F.KAPPA * s["G"] * s["A"])
out["cantilever"] = dict(f1_model=round(float(math.sqrt(w2[0]) / 2 / math.pi), 2), f1_euler=round(f_euler, 2),
                         tip_model_mm=round(float(u[6 * nd["b"] + 2]), 5), tip_euler_plus_shear_mm=round(d_euler + d_shear, 5))
# 2. torsion of the same bar: twist under 1 N m
Ff = np.zeros(K.shape[0]); Ff[6 * nd["b"] + 3] = 1000.0
u = T @ np.linalg.solve(Kr, T.T @ Ff)
out["torsion"] = dict(twist_model_rad=float(u[6 * nd["b"] + 3]), twist_formula_rad=1000.0 * 500.0 / (s["G"] * s["J"]))
# 3. rigid offset: a 10 N load on a slave node 100 mm off the tip must give the same tip deflection plus a twist
m2 = F.Model()
nd2 = m2.member((0, 0, 0), (500.0, 0, 0), "30", hmax=25.0)
for d in range(6):
    m2.fix.add((nd2["a"], d))
sl = m2.node((500.0, 100.0, 0.0)); m2.rigid(sl, nd2["b"])
K, M, T = m2.assemble(SEC)
Kr = T.T @ K @ T
Ff = np.zeros(K.shape[0]); Ff[6 * sl + 2] = 10.0
u = T @ np.linalg.solve(Kr, T.T @ Ff)
out["offset"] = dict(tip_mm=round(float(u[6 * nd2["b"] + 2]), 5), twist_rad=float(u[6 * nd2["b"] + 3]),
                     twist_formula=10.0 * 100.0 * 500.0 / (s["G"] * s["J"]),
                     slave_mm=round(float(u[6 * sl + 2]), 5))
# 4. mesh check of the frame: element length 45 mm (default) against 15 mm
import inspect
src = inspect.getsource(F.Model.member)
for h in (45.0, 15.0):
    F.Model.member.__defaults__ = (None, h, None)
    mm, N = F.build(case="spring")
    f, U, st = F.solve(mm, N, SEC, 6)
    out[f"frame_h{h:g}"] = dict(nodes=len(mm.X), f=[round(float(x), 2) for x in f])
# 5. total mass of the model (kg)
F.Model.member.__defaults__ = (None, 45.0, None)
mm, N = F.build(case="spring")
K, M, T = mm.assemble(SEC)
r = np.zeros(K.shape[0]); r[0::6] = 1.0
out["mass_kg"] = dict(total=round(float(r @ M @ r) * 1e3, 2))
mm, N = F.build(case="spring", box=False)
K, M, T = mm.assemble(SEC)
r = np.zeros(K.shape[0]); r[0::6] = 1.0
out["mass_kg"]["frame_head_plates_without_box"] = round(float(r @ M @ r) * 1e3, 2)
print(json.dumps(out, indent=1))
json.dump(out, open("results_verify.json", "w"), indent=1)
