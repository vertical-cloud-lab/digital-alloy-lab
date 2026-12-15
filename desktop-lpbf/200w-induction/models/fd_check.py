"""Steady 3D moving-source check of the melt-pool rules in ../README.md section 3.4 (issue 450).

The Eagar-Tsai model in meltpool_200w.py has constant properties and no latent heat, so in it a hotter plate is
exactly equivalent to more absorbed power, and a bare surface at T0* = (T_liq + 200)/2 makes exactly the pool of a
powder layer on a 200 C plate. This script tests both rules with temperature-dependent conductivity and heat
capacity and with latent heat.

Method: steady conduction in the frame of a beam moving at v, finite volumes on a graded grid over the half space
y >= 0 (symmetry), upwind enthalpy advection, a Gaussian flux A*P*2/(pi w^2) exp(-2 r^2/w^2) on the top face,
T0 on the inlet, side and bottom faces, zero gradient at the outlet. The advection uses the secant heat capacity
(H_E - H_P)/(T_E - T_P) from the previous iterate, which keeps the matrix an M-matrix and is exact at convergence;
conductivity is lagged one iterate (Picard). No Marangoni flow, evaporation or keyhole.

Property curves are estimates built from handbook-type values (stated in PROPS), not fitted data.

Run: python models/fd_check.py [quick]   (writes out/fd_check.json)
     python models/fd_check.py sections  (writes out/fd_sections.npz for the figure in plots.py)
"""
import json
import os
import sys
import time

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from scipy.special import erf

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out", "fd_check.json")

SPOT_UM = 76.2
V = 0.5
P = 200.0

# Temperature-dependent property curves (estimates). (T C, value) points, linear between them, constant beyond.
PROPS = {
    "6061": dict(
        rho=2700.0, T_sol=582.0, T_liq=652.0, Lf=397e3,
        k=[(25, 167.0), (200, 178.0), (400, 187.0), (582, 190.0), (652, 95.0), (1500, 105.0)],
        cp=[(25, 896.0), (200, 960.0), (400, 1030.0), (582, 1080.0), (652, 1170.0)],
        const=dict(k=150.0, cp=1000.0),  # meltpool_200w.py's effective values
        note="k: 6061-T6 167 W/m K at 25 C rising to about 190 near the solidus, liquid about 95 (estimate); "
             "cp 896 J/kg K at 25 C rising to about 1080 at the solidus, liquid 1170 (estimate); "
             "latent heat 397 kJ/kg, pure Al's (10.71 kJ/mol), used for 6061 (estimate)",
    ),
    "1100": dict(
        rho=2710.0, T_sol=643.0, T_liq=657.0, Lf=397e3,
        k=[(25, 222.0), (200, 220.0), (400, 215.0), (643, 210.0), (657, 95.0), (1500, 105.0)],
        cp=[(25, 904.0), (200, 970.0), (400, 1040.0), (643, 1150.0), (657, 1180.0)],
        const=dict(k=200.0, cp=1050.0),
        note="k: 1100-O 222 W/m K at 25 C falling to about 210 near the melt, liquid about 95 (estimate); "
             "cp 904 rising to about 1150 at the solidus, liquid 1180 (estimate); latent heat 397 kJ/kg",
    ),
}


class Material:
    def __init__(self, name, mode):
        p = PROPS[name]
        self.name, self.mode = name, mode
        self.rho, self.T_sol, self.T_liq = p["rho"], p["T_sol"], p["T_liq"]
        self.Tt = np.arange(-50.0, 3500.0, 0.25)
        if mode == "const":
            k = np.full_like(self.Tt, p["const"]["k"])
            cp = np.full_like(self.Tt, p["const"]["cp"])
            Lf = 0.0
        else:
            kT, kv = zip(*p["k"])
            cT, cv = zip(*p["cp"])
            k = np.interp(self.Tt, kT, kv)
            cp = np.interp(self.Tt, cT, cv)
            Lf = p["Lf"] if mode == "tdep+latent" else 0.0
        fl = np.clip((self.Tt - self.T_sol) / (self.T_liq - self.T_sol), 0.0, 1.0)
        hs = np.concatenate([[0.0], np.cumsum(0.5 * (cp[1:] + cp[:-1]) * np.diff(self.Tt))])
        self.Ht = hs + Lf * fl
        self.kt = k
        self.capp = np.gradient(self.Ht, self.Tt)

    def H(self, T):
        return np.interp(T, self.Tt, self.Ht)

    def k(self, T):
        return np.interp(T, self.Tt, self.kt)

    def c_app(self, T):
        return np.interp(T, self.Tt, self.capp)


def faces_1d(f_lo, f_hi, h, lo, hi, ratio):
    n = max(1, int(round((f_hi - f_lo) / h)))
    core = np.linspace(f_lo, f_hi, n + 1)
    d0 = (f_hi - f_lo) / n
    up, d = [core[-1]], d0
    while up[-1] < hi - 1e-15:
        d *= ratio
        nxt = up[-1] + d
        if nxt > hi or hi - nxt < 0.5 * d:
            nxt = hi
        up.append(nxt)
    down, d = [core[0]], d0
    while down[-1] > lo + 1e-15:
        d *= ratio
        nxt = down[-1] - d
        if nxt < lo or nxt - lo < 0.5 * d:
            nxt = lo
        down.append(nxt)
    return np.concatenate([np.array(down[::-1]), core[1:-1], np.array(up)])


def build_grid(Lp, Wp, Dp, w, refine=1.0):
    """Graded grid sized to an expected pool (length Lp, width Wp, depth Dp, m) and beam radius w (m)."""
    half = max(0.5 * Wp, w)
    hx = max(min(Lp / 20.0, 10e-6), 2e-6) / refine
    hy = max(half / 12.0, 1.5e-6) / refine
    hz = max(Dp / 8.0, 1e-6) / refine
    xf = faces_1d(-1.3 * Lp - 0.5 * w, 1.25 * half, hx, -3e-3, 1.2e-3, 1.35)
    yf = faces_1d(0.0, 1.3 * half, hy, 0.0, 1.5e-3, 1.35)
    zf = faces_1d(0.0, 1.4 * Dp, hz, 0.0, 1.5e-3, 1.35)
    return xf, yf, zf


def solve(mat, T0, A, Pw, grid, v=V, spot_um=SPOT_UM, tol=0.05, max_it=80, omega=0.85, verbose=False,
          return_field=False):
    xf, yf, zf = grid
    xc, yc, zc = 0.5 * (xf[1:] + xf[:-1]), 0.5 * (yf[1:] + yf[:-1]), 0.5 * (zf[1:] + zf[:-1])
    dx, dy, dz = np.diff(xf), np.diff(yf), np.diff(zf)
    nx, ny, nz = len(xc), len(yc), len(zc)
    N = nx * ny * nz
    idx = np.arange(N).reshape(nx, ny, nz)
    w = 0.5 * spot_um * 1e-6
    # absorbed power per top-face cell (half space y >= 0 carries A*P/2)
    ex = erf(np.sqrt(2) * xf / w)
    ey = erf(np.sqrt(2) * yf / w)
    Qtop = (A * Pw / 4.0) * np.outer(np.diff(ex), np.diff(ey))  # (nx, ny)
    Q = np.zeros((nx, ny, nz))
    Q[:, :, 0] = Qtop
    Ax = np.outer(dy, dz)[None, :, :] * np.ones((nx, 1, 1))  # x-face areas per cell
    rho = mat.rho
    T = np.full((nx, ny, nz), float(T0))
    H0 = mat.H(T0)
    t_start = time.time()
    it_used, dTmax = 0, None
    lu, lu_age = None, 0
    for it in range(max_it):
        kc = mat.k(T)
        Hc = mat.H(T)
        rows, cols, vals = [], [], []
        diag = np.zeros((nx, ny, nz))
        b = Q.copy()

        def couple(sl_p, sl_n, G):
            nonlocal diag
            p_ids, n_ids = idx[sl_p].ravel(), idx[sl_n].ravel()
            g = G.ravel()
            rows.extend([p_ids, n_ids])
            cols.extend([n_ids, p_ids])
            vals.extend([-g, -g])
            diag[sl_p] += G
            diag[sl_n] += G

        # x conduction (interior faces)
        kf = 2 * kc[1:] * kc[:-1] / (kc[1:] + kc[:-1])
        Gx = kf * Ax[1:] / (xc[1:] - xc[:-1])[:, None, None]
        couple((slice(0, nx - 1), slice(None), slice(None)), (slice(1, nx), slice(None), slice(None)), Gx)
        # y conduction
        kf = 2 * kc[:, 1:] * kc[:, :-1] / (kc[:, 1:] + kc[:, :-1])
        Ay = (dx[:, None] * np.ones((1, ny - 1)))[:, :, None] * dz[None, None, :]
        Gy = kf * Ay / (yc[1:] - yc[:-1])[None, :, None]
        couple((slice(None), slice(0, ny - 1), slice(None)), (slice(None), slice(1, ny), slice(None)), Gy)
        # z conduction
        kf = 2 * kc[:, :, 1:] * kc[:, :, :-1] / (kc[:, :, 1:] + kc[:, :, :-1])
        Az = (dx[:, None] * dy[None, :])[:, :, None] * np.ones((1, 1, nz - 1))
        Gz = kf * Az / (zc[1:] - zc[:-1])[None, None, :]
        couple((slice(None), slice(None), slice(0, nz - 1)), (slice(None), slice(None), slice(1, nz)), Gz)
        # Dirichlet T0 on the inlet (x max), side (y max) and bottom (z max) faces
        G = kc[-1] * Ax[-1] / (xf[-1] - xc[-1])
        diag[-1] += G
        b[-1] += G * T0
        G = kc[:, -1, :] * (dx[:, None] * dz[None, :]) / (yf[-1] - yc[-1])
        diag[:, -1, :] += G
        b[:, -1, :] += G * T0
        G = kc[:, :, -1] * (dx[:, None] * dy[None, :]) / (zf[-1] - zc[-1])
        diag[:, :, -1] += G
        b[:, :, -1] += G * T0
        # advection: material enters at x max and leaves at x min; secant capacity between E and P
        TE = np.concatenate([T[1:], np.full((1, ny, nz), float(T0))], axis=0)
        HE = np.concatenate([Hc[1:], np.full((1, ny, nz), H0)], axis=0)
        dT = TE - T
        csec = np.where(np.abs(dT) > 1e-6, (HE - Hc) / np.where(np.abs(dT) > 1e-6, dT, 1.0),
                        mat.c_app(0.5 * (TE + T)))
        F = rho * v * Ax * csec
        diag += F
        # east neighbor term for interior cells; for the inlet cell it is a known T0
        p_ids = idx[:-1].ravel()
        e_ids = idx[1:].ravel()
        rows.append(p_ids)
        cols.append(e_ids)
        vals.append(-F[:-1].ravel())
        b[-1] += F[-1] * T0
        rows.append(idx.ravel())
        cols.append(idx.ravel())
        vals.append(diag.ravel())
        M = sp.csc_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(N, N))
        bb = b.ravel()
        Tn = None
        if lu is not None and lu_age < 12:
            pre = spla.LinearOperator((N, N), matvec=lu.solve)
            sol, info = spla.gmres(M, bb, x0=T.ravel(), M=pre, rtol=1e-11, atol=0.0, restart=40, maxiter=4)
            if info == 0:
                Tn = sol.reshape(nx, ny, nz)
                lu_age += 1
        if Tn is None:
            lu = spla.splu(M, permc_spec="MMD_AT_PLUS_A")
            lu_age = 0
            Tn = lu.solve(bb).reshape(nx, ny, nz)
        dTmax = float(np.max(np.abs(Tn - T)))
        T = T + (omega if it > 0 else 1.0) * (Tn - T)
        it_used = it + 1
        if verbose:
            print(f"   it {it_used}: max dT {dTmax:.3f} K, Tmax {T.max():.0f} C", flush=True)
        if it > 0 and dTmax < tol:
            break
    # surface temperature by extrapolation from the top two cell centers
    Ts = T[:, :, 0] + (T[:, :, 0] - T[:, :, 1]) * (zc[0] / (zc[1] - zc[0]))
    Tl = mat.T_liq
    # depth: deepest liquidus crossing over all columns
    D = 0.0
    melted = T[:, :, 0] >= Tl
    for i, j in zip(*np.nonzero(melted)):
        col = T[i, j, :]
        kk = np.nonzero(col < Tl)[0]
        if len(kk) == 0:
            continue
        k1 = kk[0]
        z = zc[k1 - 1] + (col[k1 - 1] - Tl) / (col[k1 - 1] - col[k1]) * (zc[k1] - zc[k1 - 1])
        D = max(D, z)
    if not melted.any() and (Ts >= Tl).any():
        D = 0.0
    # width from the surface field
    W = 0.0
    for i in range(nx):
        row = Ts[i]
        if row[0] < Tl:
            continue
        jj = np.nonzero(row < Tl)[0]
        if len(jj) == 0:
            continue
        j1 = jj[0]
        y = yc[j1 - 1] + (row[j1 - 1] - Tl) / (row[j1 - 1] - row[j1]) * (yc[j1] - yc[j1 - 1]) if j1 > 0 else 0.0
        W = max(W, 2 * y)
    # length and trailing gradient on the centerline
    cl = Ts[:, 0]
    above = np.nonzero(cl >= Tl)[0]
    L, Tdot = 0.0, None
    if len(above):
        i0, i1 = above[0], above[-1]
        xt = xc[i0 - 1] + (Tl - cl[i0 - 1]) / (cl[i0] - cl[i0 - 1]) * (xc[i0] - xc[i0 - 1]) if i0 > 0 else xc[0]
        xl = xc[i1] + (cl[i1] - Tl) / (cl[i1] - cl[i1 + 1]) * (xc[i1 + 1] - xc[i1]) if i1 < nx - 1 else xc[-1]
        L = xl - xt
        if i0 > 0:
            G = (cl[i0] - cl[i0 - 1]) / (xc[i0] - xc[i0 - 1])
            Tdot = float(G * v)
    out = dict(W_um=W * 1e6, D_um=D * 1e6, L_um=L * 1e6, Tdot_K_s=Tdot, Tmax_C=float(T.max()),
               iterations=it_used, last_max_dT_K=dTmax, cells=N, seconds=round(time.time() - t_start, 1))
    if return_field:
        out["field"] = dict(xc=xc, yc=yc, zc=zc, T=T, Ts=Ts)
    return out


def sections():
    """Sections through three 6061 pools (temperature-dependent properties and latent heat) for the README figure:
    the LPBF reference (powder layer, A 0.20, 200 C plate), a bare surface (A 0.10) on a 200 C plate, and a bare
    surface at the pool-matching preheat T0*. All at 200 W on one grid. Writes out/fd_sections.npz."""
    import pandas as pd
    name = "6061"
    Tl = PROPS[name]["T_liq"]
    Tstar = 0.5 * (Tl + 200.0)
    tracks = pd.read_csv(os.path.join(HERE, "..", "out", "tracks_200w.csv"))
    r = tracks[(tracks.alloy == "6061") & (abs(tracks.spot_um - SPOT_UM) < 0.5) & (abs(tracks.v_m_s - V) < 1e-9)
               & (abs(tracks.T0_C - 200.0) < 1e-6) & (abs(tracks.A - 0.20) < 1e-9)].iloc[0]
    w = 0.5 * SPOT_UM * 1e-6
    # one grid for all three, sized on the reference pool with room for a longer tail at T0*
    grid = build_grid(2.0 * r.L_um * 1e-6, r.W_um * 1e-6, r.D_um * 1e-6, w)
    cases = [("ref", "powder layer (A 0.20), 200 °C plate", 200.0, 0.20),
             ("bare200", "bead-blasted (A 0.10), 200 °C plate", 200.0, 0.10),
             ("tstar", f"bead-blasted (A 0.10), {Tstar:.0f} °C plate", Tstar, 0.10)]
    store = {}
    meta = []
    for key, label, T0, A in cases:
        res = solve(Material(name, "tdep+latent"), T0, A, P, grid, return_field=True)
        f = res.pop("field")
        T = f["T"]
        # transverse section at the x where the liquidus is deepest on the symmetry plane (interpolated depth)
        liquid_cols = (T >= Tl).sum(axis=(1, 2))
        zc_ = f["zc"]
        depth_i = np.zeros(T.shape[0])
        for i in range(T.shape[0]):
            col = T[i, 0, :]
            if col[0] < Tl:
                continue
            kk = np.nonzero(col < Tl)[0]
            if len(kk):
                k1 = kk[0]
                depth_i[i] = zc_[k1 - 1] + (col[k1 - 1] - Tl) / (col[k1 - 1] - col[k1]) * (zc_[k1] - zc_[k1 - 1])
        i_deep = int(np.argmax(depth_i))
        store[f"{key}_T_yz"] = T[i_deep, :, :]
        store[f"{key}_T_xz"] = T[:, 0, :]
        store[f"{key}_Ts_xy"] = f["Ts"]
        store[f"{key}_x_section_um"] = np.array(f["xc"][i_deep] * 1e6)
        meta.append(dict(key=key, label=label, T0_C=T0, A=A, **{k: v for k, v in res.items()}))
        print(f"{key:8s} W {res['W_um']:.1f} D {res['D_um']:.1f} L {res['L_um']:.1f} Tdot {res['Tdot_K_s']:.2e} "
              f"it {res['iterations']} {res['seconds']} s (liquid cells {int(liquid_cols.sum())})", flush=True)
    store["xc_um"], store["yc_um"], store["zc_um"] = f["xc"] * 1e6, f["yc"] * 1e6, f["zc"] * 1e6
    store["T_liq_C"] = np.array(Tl)
    store["meta_json"] = np.array(json.dumps(meta))
    np.savez_compressed(os.path.join(HERE, "..", "out", "fd_sections.npz"), **store)


def et_reference(name, T0, A, Pw):
    """The repo's Eagar-Tsai pool (constant properties) for sizing the grid and for comparison."""
    sys.path.insert(0, HERE)
    import alloys as AL
    import process_model as M  # noqa: F401  (alloys.py puts its folder on sys.path)
    key = {"6061": "6061", "1100": "1100 (pure Al)"}[name]
    m = AL.ALLOYS[key]
    W, D, L = M.dims(m, SPOT_UM * 0.5e-6, V, Pw, A, T0) if hasattr(M, "dims") else (None, None, None)
    return W, D, L


def main():
    quick = len(sys.argv) > 1 and sys.argv[1] == "quick"
    os.environ.setdefault("CFG_PROCESS_CACHE", "/tmp/cfg-process/cache-200w")
    import pandas as pd
    tracks = pd.read_csv(os.path.join(HERE, "..", "out", "tracks_200w.csv"))
    w = 0.5 * SPOT_UM * 1e-6

    def size_from_table(alloy_key, T0, A):
        r = tracks[(tracks.alloy == alloy_key) & (abs(tracks.spot_um - SPOT_UM) < 0.5) & (abs(tracks.v_m_s - V) < 1e-9)
                   & (abs(tracks.T0_C - T0) < 1e-6) & (abs(tracks.A - A) < 1e-9)]
        r = r.iloc[0]
        return r.L_um * 1e-6, r.W_um * 1e-6, r.D_um * 1e-6, (r.W_um, r.D_um, r.L_um)

    cases = []
    for name, key in (("6061", "6061"), ("1100", "1100 (pure Al)")):
        Tl = PROPS[name]["T_liq"]
        Tstar = 0.5 * (Tl + 200.0)
        Peq = P * (Tl - 200.0) / (Tl - 400.0)
        # (label, T0, A, P, grid sized from the table row (T0, A), mode)
        cases += [
            (name, "LPBF reference: powder layer A 0.20 on a 200 C plate", 200.0, 0.20, P, (200.0, 0.20)),
            (name, "bare A 0.10 at 25 C", 25.0, 0.10, P, (25.0, 0.10)),
            (name, "bare A 0.10 at 200 C", 200.0, 0.10, P, (200.0, 0.10)),
            (name, "bare A 0.10 at 400 C", 400.0, 0.10, P, (400.0, 0.10)),
            (name, f"bare A 0.10 at 200 C with P_equiv {Peq:.0f} W (rule: same pool as 400 C at 200 W)", 200.0, 0.10, Peq, (400.0, 0.10)),
            (name, f"pool match: bare A 0.10 at T0* {Tstar:.0f} C (rule: same pool as the LPBF reference)", Tstar, 0.10, P, (400.0, 0.10)),
        ]
    if quick:
        cases = cases[:2]
    results = []
    for name, label, T0, A, Pw, sz in cases:
        key = {"6061": "6061", "1100": "1100 (pure Al)"}[name]
        Lp, Wp, Dp, et = size_from_table(key, sz[0], sz[1])
        # grid sized on the larger of the table pool and a minimum, so paired cases share a grid
        grid = build_grid(max(Lp, 60e-6), max(Wp, 60e-6), max(Dp, 15e-6), w)
        row = dict(alloy=name, case=label, T0_C=T0, A=A, P_W=round(Pw, 1))
        for mode in ("const", "tdep+latent"):
            mat = Material(name, mode)
            r = solve(mat, T0, A, Pw, grid)
            row[mode] = r
            print(f"{name:5s} {mode:12s} {label[:70]:70s} W {r['W_um']:6.1f} D {r['D_um']:6.1f} L {r['L_um']:6.1f} "
                  f"Tdot {0 if r['Tdot_K_s'] is None else r['Tdot_K_s']:.2e} it {r['iterations']} cells {r['cells']} "
                  f"{r['seconds']} s", flush=True)
        if abs(sz[0] - T0) < 1e-6 and abs(sz[1] - A) < 1e-9 and abs(Pw - P) < 1e-9:
            row["eagar_tsai_table"] = dict(W_um=et[0], D_um=et[1], L_um=et[2])
        results.append(row)
        json.dump(dict(method=__doc__.split("\n\n")[1], spot_um=SPOT_UM, v_m_s=V, props={k: v["note"] for k, v in PROPS.items()},
                       results=results), open(OUT, "w"), indent=1)
    # grid check on one case
    if not quick:
        name, label, T0, A, Pw, sz = cases[0]
        Lp, Wp, Dp, et = size_from_table("6061", sz[0], sz[1])
        for ref in (1.5,):
            grid = build_grid(max(Lp, 60e-6), max(Wp, 60e-6), max(Dp, 15e-6), w, refine=ref)
            r = solve(Material(name, "tdep+latent"), T0, A, Pw, grid)
            print(f"grid x{ref}: {label}: W {r['W_um']:.1f} D {r['D_um']:.1f} L {r['L_um']:.1f} cells {r['cells']} {r['seconds']} s", flush=True)
            results.append(dict(alloy=name, case=f"grid check x{ref}: {label}", T0_C=T0, A=A, P_W=Pw, **{"tdep+latent": r}))
        json.dump(dict(method=__doc__.split("\n\n")[1], spot_um=SPOT_UM, v_m_s=V, props={k: v["note"] for k, v in PROPS.items()},
                       results=results), open(OUT, "w"), indent=1)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "sections":
        sections()
    else:
        main()
