"""Does induction preheat hold a small aluminum plate at temperature under the 200 W laser? (issue 450)

A 3D transient conduction model of a 50 mm x 6 mm 6061 disc on three alumina pins, 3 mm above a flat (pancake) coil
in argon, heated by induction with the radial power pattern from induction_em.py (6061 at 400 C, 45 kHz), held at a
set point by a PI loop on a thermocouple, while the laser runs a test plan on its top face.

Grid 1 mm x 1 mm x 0.5 mm, backward Euler with dt = 0.05 s (matrix factorized once); radiation is taken explicitly.
The laser is a plate-scale heat source: each step deposits the energy of the lines scanned in that step into the top
cells they cross. The melt pool itself is meltpool_200w.py's job.

Cases
  A  continuous PI control, 0 to 2.4 kW into the plate (the 6 kW generator's limit at 41 % coil efficiency)
  B  the generator cannot run below a floor (taken as 5 % of 6 kW, 120 W in the plate), so the loop is time-proportioned
     at that floor with a 1 s period (an estimate of how a large generator holds a small load)
Test plan (both cases), after a heat-up to 400 C and a 60 s hold:
  25 single tracks of 10 mm at 0.5 m/s, 1 s apart; 9 pads of 10 x 10 mm (100 lines of 10 mm at 1 m/s, 1.3 s with jumps)
  5 s apart; then 10 passes over one pad 10 s apart. Absorbed laser power 80 W (A = 0.4 of 200 W: the repo's upper
  range for heat balances, process/README.md 2.1), so the laser's heat is overstated for bare-plate remelting.

Run: /tmp/venv/bin/python desktop-lpbf/200w-induction/models/plate_thermal.py
Writes desktop-lpbf/200w-induction/out/plate_thermal.json and plate_thermal_traces.npz
"""
from __future__ import annotations

import json
import math
import pathlib
import time

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "out"
SIG = 5.670374e-8

# plate and environment
R_PLATE, T_PLATE = 25e-3, 6e-3
DX, DZ = 1e-3, 0.5e-3
K_AL, RHO_AL, CP_AL = 175.0, 2700.0, 1050.0      # 6061 near 300-400 C (handbook-level; estimate)
EPS_TOP, EPS_BOT, EPS_EDGE = 0.25, 0.10, 0.10    # bead-blasted top; machined bottom and edge (estimates)
H_AR = 8.0                                       # W/m2 K, natural convection in argon (estimate)
H_GAP = 10.0                                     # W/m2 K, 3 mm argon gap to the water-cooled coil (k_Ar ~ 0.03)
T_AMB, T_COIL = 30.0, 30.0
PIN_G = 3 * 0.007                                # W/K, three alumina pins 3 mm x 10 mm (k ~ 10 W/m K)
PIN_R = 18e-3
P_PLATE_MAX = 2400.0                             # W into the plate at the 6 kW limit (induction_em.py, 400 C)
P_FLOOR = 0.05 * 6000.0 * 0.41                   # W, case B
A_LASER, P_LASER = 0.40, 200.0
DT = 0.05
T_SET = 400.0
TC_POS = (0.0, 10e-3, 3e-3)                      # thermocouple: 10 mm off center, mid-thickness
TC_TAU = 1.0                                     # s, sensor lag


def build():
    xs = np.arange(-R_PLATE + DX / 2, R_PLATE, DX)
    nz = int(round(T_PLATE / DZ))
    zs = (np.arange(nz) + 0.5) * DZ
    X, Y = np.meshgrid(xs, xs, indexing="ij")
    inside2d = X ** 2 + Y ** 2 <= R_PLATE ** 2
    nx = len(xs)
    idx = -np.ones((nx, nx, nz), dtype=int)
    n = int(inside2d.sum()) * nz
    idx[np.repeat(inside2d[:, :, None], nz, axis=2)] = np.arange(n)
    V = DX * DX * DZ
    C = RHO_AL * CP_AL * V
    rows, cols, vals = [], [], []
    diag = np.zeros(n)
    hA = np.zeros(n)        # linear loss conductance (W/K) of each cell: convection + gap + pins
    epsA = np.zeros(n)      # emissivity x area (m2) for radiation
    T_sink = np.zeros(n)
    gx, gz = K_AL * DX * DZ / DX, K_AL * DX * DX / DZ
    for i in range(nx):
        for j in range(nx):
            if not inside2d[i, j]:
                continue
            for k in range(nz):
                p = idx[i, j, k]
                for di, dj, dk, g in ((1, 0, 0, gx), (-1, 0, 0, gx), (0, 1, 0, gx), (0, -1, 0, gx), (0, 0, 1, gz),
                                      (0, 0, -1, gz)):
                    ii, jj, kk = i + di, j + dj, k + dk
                    if 0 <= ii < nx and 0 <= jj < nx and 0 <= kk < nz and idx[ii, jj, kk] >= 0:
                        rows.append(p); cols.append(idx[ii, jj, kk]); vals.append(-g)
                        diag[p] += g
                    else:
                        if dk == 1:          # top face
                            hA[p] += H_AR * DX * DX; epsA[p] += EPS_TOP * DX * DX; T_sink[p] = T_AMB
                        elif dk == -1:       # bottom face, over the coil
                            hA[p] += H_GAP * DX * DX; epsA[p] += EPS_BOT * DX * DX; T_sink[p] = T_COIL
                        else:                # edge
                            hA[p] += H_AR * DX * DZ; epsA[p] += EPS_EDGE * DX * DZ; T_sink[p] = T_AMB
    # pins: three bottom cells at r = 18 mm, 120 deg apart
    pin_cells = []
    for ang in (90.0, 210.0, 330.0):
        x, y = PIN_R * math.cos(math.radians(ang)), PIN_R * math.sin(math.radians(ang))
        i, j = int(np.argmin(np.abs(xs - x))), int(np.argmin(np.abs(xs - y)))
        pin_cells.append(idx[i, j, 0])
        hA[idx[i, j, 0]] += PIN_G / 3
    K = sp.csr_matrix((vals, (rows, cols)), shape=(n, n)) + sp.diags(diag + hA)
    Amat = (sp.diags(np.full(n, C / DT)) + K).tocsc()
    lu = spla.splu(Amat)
    # induction pattern: per-area profile against radius from the EM run, deposited in the bottom 0.5 mm (+ next cell)
    prof = np.load(OUT / "induction_em_profiles.npz")
    rr, qq = prof["pancake 6061 at 400 C 45kHz r"], prof["pancake 6061 at 400 C 45kHz q"]
    R2 = np.sqrt(X ** 2 + Y ** 2)
    q2d = np.interp(R2, rr, qq, right=0.0) * inside2d
    w_ind = np.zeros(n)
    for i in range(nx):
        for j in range(nx):
            if inside2d[i, j]:
                w_ind[idx[i, j, 0]] += 0.75 * q2d[i, j]
                w_ind[idx[i, j, 1]] += 0.25 * q2d[i, j]
    w_ind /= w_ind.sum()
    return dict(xs=xs, zs=zs, nx=nx, nz=nz, idx=idx, n=n, C=C, lu=lu, hA=hA, epsA=epsA, T_sink=T_sink, w_ind=w_ind,
                inside2d=inside2d, pin_cells=pin_cells)


def laser_plan(t_start):
    """List of (t0, t1, cells-function args): segments of constant laser line coverage in plate coordinates (m)."""
    segs = []
    t = t_start
    # 25 single tracks, 10 mm at 0.5 m/s, in a 5 x 5 array, 1 s apart
    for a in range(5):
        for b in range(5):
            y = -12e-3 + 6e-3 * a
            x0 = -20e-3 + 0.0 * b
            segs.append(("line", t, t + 0.02, (x0 + 8e-3 * b - 4e-3, y, 10e-3)))
            t += 1.0
    t += 5.0
    # 9 pads of 10 x 10 mm, 100 lines at 1 m/s (+30 % jump/delay time), 5 s apart
    pads = [(-14e-3 + 14e-3 * a, -14e-3 + 14e-3 * b) for a in range(3) for b in range(3)]
    for (cx, cy) in pads:
        segs.append(("pad", t, t + 1.3, (cx, cy, 10e-3)))
        t += 1.3 + 5.0
    # 10 passes over the center pad, 10 s apart
    for k in range(10):
        segs.append(("pad", t, t + 1.3, (0.0, 0.0, 10e-3)))
        t += 1.3 + 10.0
    return segs, t


def laser_source(m, segs, t, dt):
    """Absorbed laser power deposited in each top cell during [t, t + dt)."""
    q = np.zeros(m["n"])
    xs, nx, nz, idx = m["xs"], m["nx"], m["nz"], m["idx"]
    Pabs = A_LASER * P_LASER
    for kind, t0, t1, (cx, cy, L) in segs:
        a, b = max(t, t0), min(t + dt, t1)
        if b <= a:
            continue
        E = Pabs * (b - a)
        if kind == "line":
            sel = [(i, int(np.argmin(np.abs(xs - cy)))) for i in range(nx) if cx <= xs[i] <= cx + L]
        else:
            # the raster moves through the pad in y; cells of the rows scanned in [a, b)
            f0, f1 = (a - t0) / (t1 - t0), (b - t0) / (t1 - t0)
            y0, y1 = cy - L / 2 + f0 * L, cy - L / 2 + f1 * L
            rows_ = [j for j in range(nx) if y0 - DX / 2 <= xs[j] <= y1 + DX / 2] or [int(np.argmin(np.abs(xs - y0)))]
            sel = [(i, j) for i in range(nx) if cx - L / 2 <= xs[i] <= cx + L / 2 for j in rows_]
        sel = [(i, j) for (i, j) in sel if idx[i, j, nz - 1] >= 0]
        for (i, j) in sel:
            q[idx[i, j, nz - 1]] += E / dt / len(sel)
    return q


def run(case, m, t_end_extra=20.0):
    n = m["n"]
    T = np.full(n, 25.0)
    xs, zs, idx = m["xs"], m["zs"], m["idx"]
    tc_cell = idx[int(np.argmin(np.abs(xs - TC_POS[0]))), int(np.argmin(np.abs(xs - TC_POS[1]))),
                  int(np.argmin(np.abs(zs - TC_POS[2])))]
    top = idx[:, :, m["nz"] - 1]
    top_cells = top[top >= 0]
    center_top = idx[int(np.argmin(np.abs(xs))), int(np.argmin(np.abs(xs))), m["nz"] - 1]
    t_heat = 60.0
    segs, t_plan_end = laser_plan(t_heat + 60.0)
    t_end = t_plan_end + t_end_extra
    Kp, Ki = 40.0, 4.0           # W/K and W/(K s), tuned by hand on this model
    integ, T_tc = 0.0, 25.0
    hist = {k: [] for k in ("t", "T_tc", "T_top_max", "T_top_min", "T_center_top", "P_ind", "P_laser")}
    ramp_cap = 600.0             # W into the plate during heat-up (keeps the overshoot small)
    phase_clock = 0.0
    nsteps = int(round(t_end / DT))
    for s in range(nsteps):
        t = s * DT
        err = T_SET - T_tc
        if t < 1e-9:
            integ = 0.0
        u = Kp * err + Ki * integ
        cap = ramp_cap if t < t_heat else P_PLATE_MAX
        u_sat = min(max(u, 0.0), cap)
        if u == u_sat:            # anti-windup: integrate only when not saturated
            integ += err * DT
        if case == "B":
            # time-proportioning at the floor power: duty = u / P_floor over a 1 s period, or continuous above it
            if u_sat >= P_FLOOR:
                P_ind = u_sat
            else:
                duty = u_sat / P_FLOOR
                phase_clock = (phase_clock + DT) % 1.0
                P_ind = P_FLOOR if phase_clock < duty else 0.0
        else:
            P_ind = u_sat
        q_las = laser_source(m, segs, t, DT)
        Tk = T + 273.15
        q_rad = m["epsA"] * SIG * (Tk ** 4 - (m["T_sink"] + 273.15) ** 4)
        rhs = m["C"] / DT * T + P_ind * m["w_ind"] + q_las - q_rad + m["hA"] * m["T_sink"]
        T = m["lu"].solve(rhs)
        T_tc += (T[tc_cell] - T_tc) * DT / TC_TAU
        if s % 4 == 0:
            hist["t"].append(t); hist["T_tc"].append(T_tc)
            hist["T_top_max"].append(float(T[top_cells].max())); hist["T_top_min"].append(float(T[top_cells].min()))
            hist["T_center_top"].append(float(T[center_top])); hist["P_ind"].append(P_ind)
            hist["P_laser"].append(float(q_las.sum()))
    H = {k: np.array(v) for k, v in hist.items()}
    hold = (H["t"] > t_heat + 30) & (H["t"] < t_heat + 60)
    plan = (H["t"] >= t_heat + 60) & (H["t"] <= t_plan_end)
    res = dict(case=case, t_reach_395C_s=float(H["t"][np.argmax(H["T_tc"] >= 395.0)]) if (H["T_tc"] >= 395).any() else None,
               overshoot_C=float(H["T_tc"].max() - T_SET),
               hold_P_ind_W=float(H["P_ind"][hold].mean()),
               hold_top_spread_C=float((H["T_top_max"] - H["T_top_min"])[hold].mean()),
               hold_top_min_C=float(H["T_top_min"][hold].mean()), hold_top_max_C=float(H["T_top_max"][hold].mean()),
               plan_T_tc_min_C=float(H["T_tc"][plan].min()), plan_T_tc_max_C=float(H["T_tc"][plan].max()),
               plan_center_top_max_C=float(H["T_center_top"][plan].max()),
               plan_center_top_min_C=float(H["T_center_top"][plan].min()),
               plan_top_max_C=float(H["T_top_max"][plan].max()),
               plan_P_ind_mean_W=float(H["P_ind"][plan].mean()),
               plan_duration_s=float(t_plan_end - t_heat - 60), laser_energy_J=float(H["P_laser"].sum() * DT * 4))
    return res, H


if __name__ == "__main__":
    t0 = time.time()
    m = build()
    print(f"grid: {m['n']} cells, built in {time.time()-t0:.1f} s", flush=True)
    out = dict(source="desktop-lpbf/200w-induction/models/plate_thermal.py",
               inputs=dict(plate="6061 disc 50 mm x 6 mm on three alumina pins, 3 mm over a flat coil, argon",
                           k=K_AL, rho=RHO_AL, cp=CP_AL, eps_top=EPS_TOP, eps_bottom=EPS_BOT, h_argon=H_AR,
                           h_gap=H_GAP, P_plate_max_W=P_PLATE_MAX, P_floor_W=P_FLOOR, A_laser=A_LASER,
                           P_laser_W=P_LASER, T_set_C=T_SET, dt_s=DT, grid_mm=[DX * 1e3, DX * 1e3, DZ * 1e3],
                           tc_position_mm=[p * 1e3 for p in TC_POS], tc_lag_s=TC_TAU))
    traces = {}
    for case in ("A", "B"):
        r, H = run(case, m)
        out[f"case_{case}"] = r
        for k, v in H.items():
            traces[f"{case}_{k}"] = v
        print(case, json.dumps({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()}), flush=True)
    # grid check: the same hold with dt halved (A only, shortened plan)
    out["runtime_s"] = time.time() - t0
    (OUT / "plate_thermal.json").write_text(json.dumps(out, indent=1))
    np.savez_compressed(OUT / "plate_thermal_traces.npz", **traces)
    print("done", time.time() - t0)
