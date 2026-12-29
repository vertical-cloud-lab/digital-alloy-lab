"""Checks of my own model: (1) exact steady solution with linear surface loss (Hankel transform),
(2) exact transient solution without losses (Green's function), (3) mesh / time-step refinement,
(4) explicit Euler against LSODA and energy balance."""
import sys, time, json
import numpy as np
from scipy.special import j0
from multiprocessing import Pool
from lidmodel import *

W = 2.645e-3

def steady_exact(P, w, L, k, h, r, z):
    s = np.linspace(1e-3, 14.0 / w, 400001)
    qh = P / (2 * np.pi) * np.exp(-s**2 * w**2 / 8)
    C, S = np.cosh(s * L), np.sinh(s * L)
    a = qh * (k * s * C + h * S) / ((k * s)**2 * S + 2 * h * k * s * C + h**2 * S)
    b = (h * a - qh) / (k * s)
    th = a * np.cosh(s * z) + b * np.sinh(s * z)
    return np.trapezoid(th * j0(s * r) * s, s)

def transient_exact(P, w, L, k, rho, cp, z, t):
    al = k / (rho * cp)
    u = np.linspace(1e-9, np.sqrt(t), 200001)
    tt = u**2
    Gz = np.zeros_like(u)
    small = al * tt / L**2 < 0.4
    for mI in range(-6, 7):
        Gz[small] += np.exp(-(z - 2 * mI * L)**2 / (4 * al * tt[small])) / np.sqrt(np.pi * al * tt[small])
    big = ~small
    ser = np.ones(big.sum())
    for n in range(1, 60):
        ser += 2 * np.cos(n * np.pi * z / L) * np.exp(-al * n**2 * np.pi**2 * tt[big] / L**2)
    Gz[big] = ser / L
    f = 2 * u * Gz / (np.pi * (w**2 / 2 + 4 * al * tt))
    return P / (rho * cp) * np.trapezoid(f, u)

def check_steady():
    k, cp, rho, h, P, L = 25.0, 600.0, 7900.0, 60.0, 100.0, 1.52e-3
    out = []
    for (nz, npw, g) in [(6, 8, 1.1664), (12, 16, 1.08), (24, 32, 1.0392)]:
        mod = Model(const_material(k, cp, rho), L, W, P, h_f=h, h_b=h, nz=nz, n_per_w=npw, growth=g)
        r = mod.run_A(t_end=4000.0, rtol=1e-8, atol=1.0, stop_at_through=False)
        y = r["y_end"]
        T = mod.mat.T_of_H(y.reshape(mod.nr, mod.nz))
        row = {"nz": nz, "n_per_w": npw, "Tf_num": mod.T_front(y) - T_AMB, "Tb_num": mod.T_back(y) - T_AMB,
               "Tf_exact": steady_exact(P, W, L, k, h, 0.0, 0.0), "Tb_exact": steady_exact(P, W, L, k, h, 0.0, L)}
        for rr in (5e-3, 20e-3, 60e-3):
            i = int(np.argmin(abs(mod.rc - rr)))
            row["r%.0fmm_num" % (rr * 1e3)] = float(T[i, :].mean() - T_AMB)
            row["r%.0fmm_exact" % (rr * 1e3)] = float(np.mean([steady_exact(P, W, L, k, h, mod.rc[i], zz) for zz in mod.zc]))
        # thin-plate formula for comparison
        ell = np.sqrt(k * L / (2 * h))
        row["thin_plate_center"] = P / (2 * np.pi * k * L) * (np.log(2 * np.sqrt(2) * ell / W) - 0.5 * 0.5772156649)
        out.append(row)
    return out

def check_transient():
    k, cp, rho, P, L = 25.0, 600.0, 7900.0, 100.0, 1.52e-3
    out = []
    tl = [0.02, 0.1, 0.5, 2.0, 10.0, 40.0]
    for (nz, npw, g) in [(6, 8, 1.1664), (12, 16, 1.08), (24, 32, 1.0392)]:
        mod = Model(const_material(k, cp, rho), L, W, P, nz=nz, n_per_w=npw, growth=g)
        r = mod.run_A(t_end=tl[-1], rtol=1e-8, atol=1.0, t_eval=tl, stop_at_through=False)
        for t, Tf, Tb in zip(r["t_eval"], r["Tf_eval"], r["Tb_eval"]):
            out.append({"nz": nz, "n_per_w": npw, "t": float(t), "Tf_num": float(Tf - T_AMB), "Tb_num": float(Tb - T_AMB),
                        "Tf_exact": float(transient_exact(P, W, L, k, rho, cp, 0.0, t)),
                        "Tb_exact": float(transient_exact(P, W, L, k, rho, cp, L, t))})
    return out

def refine_one(args):
    P, A, L, nz, npw, g, rtol, tag = args
    mod = Model(ss304(), L, W, P * A, eps_f=A, eps_b=A, h_f=10, h_b=10, nz=nz, n_per_w=npw, growth=g)
    t0 = time.time()
    r = mod.run_A(t_end=300.0, rtol=rtol, atol=1e2 * rtol / 1e-6, t_eval=[10, 30, 100, 300])
    d = {"case": tag, "P": P, "A": A, "L_mm": L * 1e3, "nz": nz, "n_per_w": npw, "nr": mod.nr, "rtol": rtol, "wall_s": time.time() - t0}
    for kk in ("t_front_sol", "t_front_liq", "t_back_sol", "t_back_liq"):
        d[kk] = r[kk]
    d["t_eval"] = list(map(float, r["t_eval"])); d["Tf"] = list(map(float, r["Tf_eval"])); d["Tb"] = list(map(float, r["Tb_eval"]))
    return d

def explicit_one(args):
    P, A, L, nz, npw, g, dtfac, t_end, tag = args
    mod = Model(ss304(), L, W, P * A, eps_f=A, eps_b=A, h_f=10, h_b=10, nz=nz, n_per_w=npw, growth=g)
    t0 = time.time()
    dt = mod.dt_stable() * dtfac
    r = mod.run_explicit(t_end, dt=dt, record_every=None)
    y = r["H"].ravel()
    d = {"case": tag, "P": P, "A": A, "L_mm": L * 1e3, "nz": nz, "n_per_w": npw, "dt_ms": dt * 1e3, "nstep": r["nstep"], "wall_s": time.time() - t0,
         "t_end": r["t_end"], "Tf_end": float(mod.T_front(y)), "Tb_end": float(mod.T_back(y)),
         "E_in": r["E_in"], "E_loss": r["E_loss"], "E_store": r["E_store"], "balance_rel": (r["E_in"] - r["E_loss"] - r["E_store"]) / r["E_in"]}
    for kk in ("t_front_sol", "t_front_liq", "t_back_sol", "t_back_liq"):
        d[kk] = r[kk]
    return d

if __name__ == "__main__":
    res = {}
    res["steady"] = check_steady()
    for r in res["steady"]:
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()})
    res["transient"] = check_transient()
    for r in res["transient"]:
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()})
    jobs = []
    for (P, A, L, tag) in [(360, 0.60, 1.52e-3, "through"), (225, 0.35, 1.52e-3, "hold"), (360, 0.35, 1.90e-3, "marginal")]:
        for (nz, npw, g) in [(6, 8, 1.1664), (12, 16, 1.08), (24, 32, 1.0392)]:
            jobs.append((P, A, L, nz, npw, g, 1e-6, tag))
        jobs.append((P, A, L, 12, 16, 1.08, 1e-8, tag))
        jobs.append((P, A, L, 12, 16, 1.08, 1e-4, tag))
    ejobs = [(360, 0.60, 1.52e-3, 12, 16, 1.08, 1.0, 300.0, "through"), (360, 0.60, 1.52e-3, 12, 16, 1.08, 0.5, 300.0, "through"),
             (225, 0.35, 1.52e-3, 12, 16, 1.08, 1.0, 100.0, "hold")]
    with Pool(4) as p:
        a = p.map_async(refine_one, jobs, chunksize=1)
        b = p.map_async(explicit_one, ejobs, chunksize=1)
        res["refine"] = a.get(); res["explicit"] = b.get()
    for r in res["refine"]:
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
    for r in res["explicit"]:
        print({k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()})
    json.dump(res, open("checks_out.json", "w"), indent=1)
