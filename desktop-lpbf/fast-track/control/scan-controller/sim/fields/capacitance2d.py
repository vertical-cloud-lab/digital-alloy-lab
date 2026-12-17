"""Electric (capacitive) coupling into the XY2-100 cable from a neighbor cable, and what a shield does (issue 551).

A 2D finite-difference electrostatic solver (Laplace with piecewise permittivity, conductors as fixed potentials)
gives the per-meter Maxwell capacitance matrix of a cross-section: the XY2-100 cable (6 pairs, OD 8.5 mm, with or
without its braid) lying on a grounded frame beside an aggressor cable (one live conductor and its grounded
return in a jacket) at a given gap. From it, the common-mode voltage a transient puts on the XY2-100 conductors at
the scan head (lumped model): the aggressor's edge couples through C_c = C'_av L into the cable's common-mode node,
which sees C'_vg L to the frame, the isolation barrier (60 pF) and the head's RS-422 receivers (~1.5 kOhm to the
head's ground, 8 inputs of ~12 kOhm).

With the braid, the aggressor couples to the shield instead; the shield current I_s = C'_as L dV/dt returns to the
frame through the bonds, and the inner conductors see M_t L dI_s/dt through the braid's transfer inductance (360 deg
bond), plus L_pigtail dI_s/dt if the bond is a pigtail.

    python3 capacitance2d.py        # out/capacitance2d.json, img/capacitance_*.png (+ img/video/)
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
OUT = HERE / "out"
EPS0 = 8.8541878128e-12
H = 0.125e-3          # grid step (m)
W, HT = 80e-3, 36e-3  # domain (m); the bottom edge is the grounded frame, the other edges are grounded far walls

ER_PE, ER_PVC = 2.3, 3.5


def build_geometry(gap_mm, shielded, aggressor="heater"):
    nx, ny = int(round(W / H)), int(round(HT / H))
    x = (np.arange(nx) + 0.5) * H
    y = (np.arange(ny) + 0.5) * H
    X, Y = np.meshgrid(x, y, indexing="ij")
    er = np.ones((nx, ny))
    cond = -np.ones((nx, ny), int)          # -1: dielectric/air; k >= 0: conductor k; 0 is ground (frame/walls)
    cond[:, 0] = 0                          # the frame under both cables
    cond[0, :] = 0
    cond[-1, :] = 0
    cond[:, -1] = 0
    # victim: XY2-100 cable, OD 8.5 mm, lying on the frame
    rv = 4.25e-3
    cv = (W / 2 - rv - gap_mm * 1e-3 / 2, H + rv)
    dv = np.hypot(X - cv[0], Y - cv[1])
    er[dv < rv] = ER_PVC
    er[dv < 3.3e-3] = ER_PE
    names = {0: "frame"}
    k = 1
    # 12 conductors (6 pairs) on a ring of 2.4 mm: 24 AWG (0.51 mm) in 1.1 mm PE
    for i in range(12):
        a = 2 * math.pi * i / 12
        px, py = cv[0] + 2.4e-3 * math.cos(a), cv[1] + 2.4e-3 * math.sin(a)
        d = np.hypot(X - px, Y - py)
        cond[d < 0.26e-3] = k
        names[k] = f"victim conductor {i + 1}"
        k += 1
    if shielded:
        ring = (dv > 3.3e-3) & (dv < 3.55e-3)
        cond[ring] = k
        names[k] = "victim shield"
        k += 1
    # aggressor cable, OD 7.5 mm (heater/mains/motor lead: a live conductor and its return, 1.5 mm2), on the frame
    ra = 3.75e-3
    ca = (W / 2 + ra + gap_mm * 1e-3 / 2, H + ra)
    da = np.hypot(X - ca[0], Y - ca[1])
    er[da < ra] = ER_PVC
    for j, off in enumerate((-1.1e-3, 1.1e-3)):     # live toward the victim, return away from it
        d = np.hypot(X - (ca[0] - off), Y - ca[1])
        cond[d < 0.7e-3] = k
        names[k] = "aggressor live" if j == 0 else "aggressor return"
        k += 1
    return cond, er, names


def solve_capacitance(cond, er):
    nx, ny = cond.shape
    n_cond = cond.max() + 1
    free = cond < 0
    idx = -np.ones(cond.shape, int)
    idx[free] = np.arange(free.sum())
    N = int(free.sum())
    rows, cols, vals = [], [], []
    rhs_cols = {c: [] for c in range(n_cond)}     # (row, coeff) per conductor
    diag = np.zeros(N)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        src = np.s_[max(0, -dx):nx - max(0, dx), max(0, -dy):ny - max(0, dy)]
        dst = np.s_[max(0, dx):nx - max(0, -dx) if max(0, -dx) else nx, max(0, dy):ny - max(0, -dy) if max(0, -dy) else ny]
        a_idx = idx[src]
        b_idx = idx[dst]
        e = 0.5 * (er[src] + er[dst])        # permittivity on the edge (arithmetic mean)
        a_free = a_idx >= 0
        diag_add = np.zeros_like(e)
        diag_add[a_free] = e[a_free]
        np.add.at(diag, a_idx[a_free], e[a_free])
        both = a_free & (b_idx >= 0)
        rows.append(a_idx[both])
        cols.append(b_idx[both])
        vals.append(-e[both])
        bc = a_free & (b_idx < 0)
        cb = cond[dst][bc]
        for c in range(n_cond):
            m = cb == c
            if m.any():
                rhs_cols[c].append((a_idx[bc][m], e[bc][m]))
    A = sp.csr_matrix((np.concatenate(vals + [diag]),
                       (np.concatenate(rows + [np.arange(N)]), np.concatenate(cols + [np.arange(N)]))), shape=(N, N))
    lu = spla.splu(A.tocsc())
    C = np.zeros((n_cond, n_cond))
    for i in range(1, n_cond):
        b = np.zeros(N)
        for r, e in rhs_cols[i]:
            np.add.at(b, r, e)
        v = lu.solve(b)
        V = np.zeros(cond.shape)
        V[free] = v
        V[cond == i] = 1.0
        # charge on each conductor j: sum over its boundary edges of eps (V_j - V_neighbor)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            src = np.s_[max(0, -dx):nx - max(0, dx), max(0, -dy):ny - max(0, dy)]
            dst = np.s_[max(0, dx):nx - max(0, -dx) if max(0, -dx) else nx, max(0, dy):ny - max(0, -dy) if max(0, -dy) else ny]
            cs, cd = cond[src], cond[dst]
            e = 0.5 * (er[src] + er[dst])
            m = (cs >= 0) & (cs != cd)
            np.add.at(C[i], cs[m], e[m] * (V[src][m] - V[dst][m]))
    return C * EPS0          # F/m; row i: charges with conductor i at 1 V


def scenario_table(C, names, shielded, L=1.0):
    """Common-mode transients at the head for 1 m of parallel run (model)."""
    inv = {v: k for k, v in names.items()}
    live = inv["aggressor live"]
    vic = [k for k, v in names.items() if v.startswith("victim conductor")]
    shield = inv.get("victim shield")
    c_av = -sum(C[live, j] for j in vic)                   # aggressor to all victim conductors (common mode)
    c_vv_tot = sum(C[j, j] for j in vic) + sum(C[i, j] for i in vic for j in vic if i != j)   # CM self-capacitance
    c_vg = c_vv_tot - c_av                                 # CM to everything else (frame, shield, aggressor return)
    c_as = -C[live, shield] if shield else 0.0
    R_RX, C_ISO = 1.5e3, 60e-12
    M_T, L_PIG = 1.0e-9, 50e-9      # braid transfer inductance (H/m) and a 50 mm pigtail (H), estimates
    scen = [("EFT burst on a mains or 24 V line (IEC 61000-4-4, 2 kV, 5 ns)", 2000.0, 5e-9),
            ("Contactor coil turn-off with no suppressor (est. 500 V, 50 ns)", 500.0, 50e-9),
            ("Stepper/servo motor lead, PWM edge (48 V, 20 ns; if routed alongside)", 48.0, 20e-9),
            ("SSR switching a heater (24 V, ~10 us)", 24.0, 10e-6)]
    rows = []
    for label, dv, tr in scen:
        if not shielded:
            cc = c_av * L
            ctot = cc + c_vg * L + C_ISO
            tau = R_RX * ctot
            v = dv * cc / ctot * (tau / tr) * (1 - math.exp(-tr / tau))
            rows.append(dict(scenario=label, dV=dv, tr_s=tr, Vcm_peak_V=round(v, 3),
                             vs_cm_range=("exceeds -7..+12 V" if v > 7 else "inside -7..+12 V")))
        else:
            i_s = c_as * L * dv / tr
            v360 = M_T * L * i_s / tr
            vpig = v360 + L_PIG * i_s / tr
            rows.append(dict(scenario=label, dV=dv, tr_s=tr, I_shield_A=round(i_s, 3), Vcm_peak_360_V=round(v360, 4),
                             Vcm_peak_pigtail_V=round(vpig, 3),
                             vs_cm_range_360=("exceeds -7..+12 V" if v360 > 7 else "inside -7..+12 V"),
                             vs_cm_range_pigtail=("exceeds -7..+12 V" if vpig > 7 else "inside -7..+12 V")))
    return dict(C_av_pF_per_m=round(c_av * 1e12, 3), C_vg_pF_per_m=round(c_vg * 1e12, 2),
                C_as_pF_per_m=round(c_as * 1e12, 2), scenarios=rows)


def main():
    OUT.mkdir(exist_ok=True)
    res = dict(what="2D electrostatic coupling, XY2-100 cable beside an aggressor cable on a grounded frame (model)",
               assumptions=dict(grid_mm=H * 1e3, domain_mm=[W * 1e3, HT * 1e3], victim="6 pairs of 24 AWG in PE, PVC "
                                "jacket, OD 8.5 mm; braid at r 3.3-3.55 mm when shielded (solid in 2D: an ideal braid)",
                                aggressor="1.5 mm2 live + return in PVC, OD 7.5 mm",
                                lumped="1 m parallel run; head receivers 1.5 kOhm to the head's ground; isolation "
                                       "barrier 60 pF; braid M_t 1 nH/m; pigtail 50 nH (estimates)"),
               cases=[])
    for gap in (0.0, 20.0, 100.0 - 8.0):
        for shielded in (False, True):
            if gap > 50 and shielded:
                continue
            t0 = time.time()
            cond, er, names = build_geometry(gap, shielded)
            C = solve_capacitance(cond, er)
            tab = scenario_table(C, names, shielded)
            res["cases"].append(dict(gap_mm=gap, shielded=shielded, **tab))
            print(f"gap {gap:5.1f} mm shielded {shielded}: C_av {tab['C_av_pF_per_m']} pF/m, C_vg {tab['C_vg_pF_per_m']} "
                  f"pF/m, C_as {tab['C_as_pF_per_m']} pF/m ({time.time() - t0:.0f} s)", flush=True)
            for r in tab["scenarios"]:
                print("    ", r)
    (OUT / "capacitance2d.json").write_text(json.dumps(res, indent=1))
    print("wrote out/capacitance2d.json")


if __name__ == "__main__":
    main()
