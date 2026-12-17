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
H = 0.125e-3          # grid step (m): 4 cells across a 24 AWG conductor
HT = 40e-3            # domain height (m); the bottom edge is the grounded frame, the other edges are grounded walls
MARGIN = 25e-3        # frame-to-wall clearance beside the cables (m)

ER_PE, ER_PVC = 2.3, 3.5


def build_geometry(gap_mm, shielded, lift_mm=0.0):
    """Cross-section: the victim (left) and the aggressor (right) side by side, `gap_mm` apart, their bottoms
    `lift_mm` above the grounded frame (0: lying on it, as when tied along the frame)."""
    W = 2 * MARGIN + 8.5e-3 + 7.5e-3 + gap_mm * 1e-3
    lift = lift_mm * 1e-3
    nx, ny = int(round(W / H)), int(round((HT + lift) / H))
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
    cv = (MARGIN + rv, H + lift + rv)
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
    ca = (MARGIN + 2 * rv + gap_mm * 1e-3 + ra, H + lift + ra)
    da = np.hypot(X - ca[0], Y - ca[1])
    er[da < ra] = ER_PVC
    for j, off in enumerate((-1.1e-3, 1.1e-3)):     # live toward the victim (-x side), return away from it
        d = np.hypot(X - (ca[0] + off), Y - ca[1])
        cond[d < 0.7e-3] = k
        names[k] = "aggressor live" if j == 0 else "aggressor return"
        k += 1
    return cond, er, names


def pair_slices(dx, dy, nx, ny):
    """(src, dst) index slices: every cell and its neighbor at (+dx, +dy)."""
    xs = slice(max(0, -dx), nx - max(0, dx))
    xd = slice(max(0, dx), nx - max(0, -dx))
    ys = slice(max(0, -dy), ny - max(0, dy))
    yd = slice(max(0, dy), ny - max(0, -dy))
    return (xs, ys), (xd, yd)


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
        src, dst = pair_slices(dx, dy, nx, ny)
        a_idx = idx[src]
        b_idx = idx[dst]
        e = 0.5 * (er[src] + er[dst])        # permittivity on the edge (arithmetic mean)
        a_free = a_idx >= 0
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
            src, dst = pair_slices(dx, dy, nx, ny)
            cs, cd = cond[src], cond[dst]
            e = 0.5 * (er[src] + er[dst])
            m = (cs >= 0) & (cs != cd)
            np.add.at(C[i], cs[m], e[m] * (V[src][m] - V[dst][m]))
    return C * EPS0          # F/m; row i: charges with conductor i at 1 V


# Lumped circuit around the XY2-100 cable's common-mode node (spec.md section 7, estimates where stated)
C_BLEED = 4.7e-9      # GND_H to chassis beside the DB-25 (spec.md); holds the HEAD domain at the board end
C_ISO = 60e-12        # isolation barrier (B0505S + CA-IS372x), estimate
R_RX = 1.5e3          # 8 RS-422 inputs of ~12 kOhm at the head, to the head's ground (estimate)
R_T, M_T = 0.015, 1.0e-9   # braid: DC resistance (ohm/m) and transfer inductance (H/m), single braid (estimates)
L_PIG = 50e-9         # a 50 mm pigtail (~1 nH/mm), estimate
IMBALANCE = 0.02      # common- to differential-mode conversion of a twisted pair (estimate, 1-3 %)
RUN_M = 1.0           # length of the parallel run (m)
SCENARIOS = [
    ("eft", "EFT burst on a mains or relay line (IEC 61000-4-4 level 3: 2 kV, 5 ns)", 2000.0, 5e-9),
    ("contactor", "Unsuppressed contactor or relay contact arc (est. 500 V, 50 ns)", 500.0, 50e-9),
    ("motor", "Motor lead, PWM edge (48 V, 20 ns; only if routed alongside)", 48.0, 20e-9),
    ("ssr", "SSR switching the heater (24 V, ~10 us)", 24.0, 10e-6),
]


def scenario_table(C, names, shielded, L=RUN_M):
    """Common-mode transients on the XY2-100 conductors for an L-meter parallel run (model)."""
    inv = {v: k for k, v in names.items()}
    live = inv["aggressor live"]
    ret = inv["aggressor return"]
    vic = [k for k, v in names.items() if v.startswith("victim conductor")]
    shield = inv.get("victim shield")
    c_av = -sum(C[live, j] for j in vic)                   # aggressor's live conductor to the victim's CM node
    c_av2 = -sum(C[live, j] + C[ret, j] for j in vic)      # both aggressor conductors (a common-mode burst)
    c_cm = sum(C[i, j] for i in vic for j in vic)          # the common-mode node's total capacitance
    c_vg = c_cm - c_av                                     # to everything else (frame, shield, aggressor return)
    c_as = -C[live, shield] if shield else 0.0
    c_as2 = -(C[live, shield] + C[ret, shield]) if shield else 0.0
    rows = []
    for key, label, dv, tr in SCENARIOS:
        r = dict(key=key, scenario=label, dV_V=dv, rise_s=tr, aggressor=("both conductors (common-mode burst)"
                                                                       if key == "eft" else "live conductor only"))
        ca = c_av2 if key == "eft" else c_av
        cs = c_as2 if key == "eft" else c_as
        if not shielded:
            local = dv * ca / c_cm                         # upper bound: far from any termination
            cc = ca * L
            ctot = c_cm * L + C_BLEED + C_ISO
            tau = R_RX * ctot
            lumped = dv * cc / ctot * (tau / tr) * (1 - math.exp(-tr / tau))
            r.update(Vcm_unshielded_local_V=round(local, 3), Vcm_unshielded_lumped_V=round(lumped, 4),
                     Vdm_unshielded_local_V=round(IMBALANCE * local, 4))
        else:
            i_s = cs * L * dv / tr
            v360 = (R_T + M_T / tr) * L * i_s
            vpig = v360 + L_PIG * i_s / tr
            r.update(I_shield_A=round(i_s, 4), Vcm_360_V=round(v360, 4), Vcm_pigtail_V=round(vpig, 3),
                     Vdm_360_V=round(IMBALANCE * v360, 5), Vdm_pigtail_V=round(IMBALANCE * vpig, 4))
        rows.append(r)
    return dict(C_av_pF_per_m=round(c_av * 1e12, 3), C_av_both_pF_per_m=round(c_av2 * 1e12, 3),
                C_vg_pF_per_m=round(c_vg * 1e12, 2), C_as_pF_per_m=round(c_as * 1e12, 3),
                C_as_both_pF_per_m=round(c_as2 * 1e12, 3), local_divider=round(c_av / (c_av + c_vg), 5),
                scenarios=rows)


def main():
    OUT.mkdir(exist_ok=True)
    res = dict(what="2D electrostatic coupling: the XY2-100 cable beside an aggressor cable on a grounded frame, "
                    "and the transient common-mode voltage it gets with and without its braid (model)",
               assumptions=dict(
                   grid_mm=H * 1e3, domain_height_mm=HT * 1e3, wall_clearance_mm=MARGIN * 1e3,
                   victim="6 pairs of 24 AWG on a 2.4 mm ring in PE (er 2.3), PVC jacket (er 3.5), OD 8.5 mm; braid "
                          "r 3.3-3.55 mm when shielded (solid in 2D: an ideal braid)",
                   aggressor="1.5 mm2 live and return, 2.2 mm apart, PVC jacket OD 7.5 mm; the live conductor faces "
                             "the victim",
                   lumped=f"{RUN_M} m parallel run; GND_H-chassis {C_BLEED * 1e9} nF (spec.md); barrier "
                          f"{C_ISO * 1e12:.0f} pF; head receivers {R_RX / 1e3} kOhm (estimate); braid R_t "
                          f"{R_T * 1e3:.0f} mOhm/m and M_t {M_T * 1e9:.0f} nH/m (estimate); pigtail "
                          f"{L_PIG * 1e9:.0f} nH (50 mm, estimate); twisted-pair imbalance {IMBALANCE * 100:.0f} % "
                          "(estimate)",
                   thresholds="RS-422 common-mode range -7..+12 V; receiver threshold +-200 mV (TIA/EIA-422)",
                   accuracy="staircase grid: a coax check gives C 4.6 % low (102.2 vs 107.2 pF/m analytic)"),
               cases=[])
    for lift, gap in ((0, 0.0), (0, 20.0), (0, 50.0), (0, 100.0), (40, 0.0), (40, 20.0), (40, 50.0), (40, 100.0)):
        for shielded in (False, True):
            t0 = time.time()
            cond, er, names = build_geometry(gap, shielded, lift)
            C = solve_capacitance(cond, er)
            tab = scenario_table(C, names, shielded)
            res["cases"].append(dict(gap_mm=gap, lift_mm=lift, shielded=shielded, grid=list(cond.shape), **tab))
            print(f"lift {lift} gap {gap:5.1f} mm shielded {shielded}: C_av {tab['C_av_pF_per_m']} pF/m, C_vg {tab['C_vg_pF_per_m']} "
                  f"pF/m, C_as {tab['C_as_pF_per_m']} pF/m, divider {tab['local_divider']} ({time.time() - t0:.0f} s)",
                  flush=True)
            for r in tab["scenarios"]:
                print("    ", {k: v for k, v in r.items() if k not in ("scenario",)})
    # coax check of the solver (analytic 2 pi eps0 er / ln(b/a))
    n = 160
    x = (np.arange(n) + 0.5) * H
    X, Y = np.meshgrid(x, x, indexing="ij")
    rr = np.hypot(X - n * H / 2, Y - n * H / 2)
    cond = -np.ones((n, n), int)
    cond[:, 0] = cond[:, -1] = cond[0, :] = cond[-1, :] = 0
    er = np.ones((n, n))
    er[rr < 3.3e-3] = 2.3
    cond[rr < 1.0e-3] = 1
    cond[(rr >= 3.3e-3) & (rr < 3.6e-3)] = 2
    Cc = solve_capacitance(cond, er)
    exact = 2 * math.pi * EPS0 * 2.3 / math.log(3.3)
    res["solver_check"] = dict(case="coax a = 1.0 mm, b = 3.3 mm, PE", simulated_pF_per_m=round(Cc[1, 1] * 1e12, 2),
                               analytic_pF_per_m=round(exact * 1e12, 2),
                               error_pct=round(100 * (Cc[1, 1] / exact - 1), 2))
    print("coax check", res["solver_check"])
    (OUT / "capacitance2d.json").write_text(json.dumps(res, indent=1))
    print("wrote out/capacitance2d.json")


if __name__ == "__main__":
    main()
