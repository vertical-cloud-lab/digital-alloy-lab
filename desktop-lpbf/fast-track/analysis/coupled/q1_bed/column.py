"""Q1: the T3 bed over a build at 300 W. Plate and block temperatures, and how far the bed's top moves up against the
recoater between one recoat and the next.

Lumped model (the plate stack and the well block as two nodes, as control/ftctl's simulator, with the thermal FE's
T3 heat capacities and conductances from ftctl Thermal.for_bed("t3")), plus:
  - the rod (1/2 in. thin-wall 304 tube, 76.6 mm below the heater plate) as a transient 1D fin, its top at the plate's
    temperature and its foot on the X-VSR20A at 27 C;
  - the bars (three 104 x 13 mm blanks) growing 30 um a layer, born at the plate's temperature, and the powder between
    them, which slowly covers the plate's top from the cross-flow;
  - the heaters under PI control (ftctl's gains), each 4 x 50 W, clamped at 0 (they cannot cool);
  - the laser's absorbed power on while a layer scans (A x E_layer / t_scan), off while it recoats and dwells;
  - the cross-flow's share of the losses on its own conductance and gas temperature, so the gas side can be swapped:
    one-way, the thermal FE's laminar flat-plate value (17.9 W/m2K at a 45 C jet); two-way, the coupled CFD's.

Growth of the bed's top against the recoater (the X-LSM150B on the deck, on the box's studs, whose temperature moves
only with the box air over hours): plate stack above the rod's socket (22 mm 6061 + 8 mm of 304 in the socket),
the rod's visible length (its mean temperature from the fin), and the bars' height times their temperature change
since they were built. A layer's growth is the rise of that top between two recoats; the powder the recoater spreads
is thinner by that much.

  python column.py run              # the cases (A 0.3 / 0.45 / 0.6; no dwell, +10 K dwell, block 20 K under)
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
from dataclasses import dataclass, field, replace, asdict

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import params as P  # noqa: E402

OUT = HERE.parent / "out" / "q1"


@dataclass
class Gas:
    """Cross-flow over the bed's top: conductance per area and the gas temperature the top sees."""
    h_top: float = P.H_BED_FE           # W/m2K over the plate's top and the block's top under the jet
    T_gas_C: float = P.T_BED_GAS_C       # C, the jet's mean temperature over the bed
    label: str = "one-way (FE flat-plate correlation)"


@dataclass
class Case:
    alloy: str = "AlSi10Mg"
    A: float = 0.45
    dwell_band_K: float | None = None    # wait after the recoat until the plate is within setpoint + band
    block_offset_K: float = 0.0          # block set point = plate set point + offset; plate heater then off
    layers: int = P.LAYERS
    gas: Gas = field(default_factory=Gas)
    h_rod: float = 8.0                   # rod's side: natural convection + radiation, W/m2K (estimate)
    k_powder: float = 0.25               # AlSi10Mg powder in argon at ~200 C, W/m K (estimate, 0.15-0.4)
    dt: float = 0.25
    name: str = ""
    T_box_C: float | None = None         # the air around the block and rod; None = the FE's 35 C (losses are calibrated there)


def rod_profile_matrix(n, L, h, kA, perim, rho_c_A, dt):
    """Implicit (backward Euler) 1D fin: interior nodes 1..n-2; node 0 = plate (Dirichlet), n-1 = stage (Dirichlet)."""
    dx = L / (n - 1)
    a = kA / dx ** 2
    b = h * perim
    c = rho_c_A / dt
    main = np.full(n, c + 2 * a + b)
    off = np.full(n - 1, -a)
    M = np.diag(main) + np.diag(off, 1) + np.diag(off, -1)
    M[0, :] = 0.0
    M[0, 0] = 1.0
    M[-1, :] = 0.0
    M[-1, -1] = 1.0
    return np.linalg.inv(M), dx, b, c


def simulate(cs: Case):
    pr = P.PROCESS[cs.alloy]
    t_cycle, t_rec, E = pr["t_cycle"], pr["t_recoat"], pr["E_layer"]
    t_scan = t_cycle - t_rec
    P_scan = cs.A * E / t_scan                       # absorbed while scanning, W
    sp = P.SETPOINT_C
    sp_b = sp + cs.block_offset_K
    sp_p = sp if cs.block_offset_K == 0 else sp - 5.0   # FE lever: lower the plate's own set point so its heater stays off
    Tcal, Tstage = P.BOX_AIR_C, P.STAGE_C
    Tbox = Tcal if cs.T_box_C is None else cs.T_box_C
    # loss split: cross-flow (h over the top) vs everything else, at the set point (thermal FE, MK-27 as drawn)
    A_pt, A_bt = P.A_PLATE_TOP, P.A_BLOCK_TOP_JET
    Gp_gas_fe = P.H_BED_FE * A_pt
    Gb_gas_fe = P.H_BED_FE * A_bt
    Gp_oth = (P.PLATE_LOSS_WK * 165.0 - Gp_gas_fe * (sp - P.T_BED_GAS_C)) / (sp - Tcal)
    Gb_oth = (P.BLOCK_LOSS_WK * 165.0 - Gb_gas_fe * (sp - P.T_BED_GAS_C)) / (sp - Tcal)
    # the rod's heat (~2 W at the set point) is inside the FE's plate loss: take the fin's share out of Gp_oth
    n = 31
    rod_A = math.pi / 4 * (P.ROD_OD ** 2 - (P.ROD_OD - 2 * P.ROD_WALL) ** 2)
    kA = P.SS304["k"] * rod_A
    perim = math.pi * P.ROD_OD
    Minv, dx, hb, cc = rod_profile_matrix(n, P.ROD_L, cs.h_rod, kA, perim, P.SS304["rho"] * P.SS304["cp"] * rod_A, cs.dt)
    # steady rod at the set point, for its heat flow and as the start
    Ms = np.zeros((n, n))
    a = kA / dx ** 2
    for i in range(1, n - 1):
        Ms[i, i - 1] = Ms[i, i + 1] = -a
        Ms[i, i] = 2 * a + hb
    Ms[0, 0] = Ms[-1, -1] = 1.0
    rhs = np.full(n, hb * Tcal)
    rhs[0], rhs[-1] = sp, Tstage
    Trod = np.linalg.solve(Ms, rhs)
    q_rod0 = kA * (Trod[0] - Trod[1]) / dx + 0.5 * hb * dx * (Trod[0] - Tcal)
    Gp_oth = Gp_oth - q_rod0 / (sp - Tcal)
    # heat capacities
    Cp0, Cb = P.PLATE_JK, P.BLOCK_JK
    blank_vol_per_m = P.A_BLANKS
    powder_A = P.PLATE_XY[0] * P.PLATE_XY[1] - P.A_BLANKS
    c_blank = P.ALSI10MG["rho"] * P.ALSI10MG["cp"]
    c_powder = P.ALSI10MG["rho"] * P.POWDER_PACK * P.ALSI10MG["cp"]
    # controllers (ftctl gains: fraction of full power per K, integral time s)
    (kpp, tip), (kpb, tib) = P.PID_PLATE, P.PID_BLOCK
    Ip = Ib = 0.0
    # state
    Tp, Tb = sp, sp_b
    t = 0.0
    dt = cs.dt
    rec = dict(layer=[], t_recoat_s=[], Tp_C=[], Tb_C=[], top_um=[], growth_um=[], qp_W=[], qb_W=[], dwell_s=[],
               plate_bore_closure_um=[], block_rise_um=[], Qgas_W=[])
    # growth bookkeeping: reference = the state at the first recoat (heaters at the set point, nothing built)
    alpha_al, alpha_ss, alpha_b = P.AL6061["alpha"], P.SS304["alpha"], P.ALSI10MG["alpha"]
    stack_coef = (P.SUB_T + P.HP_T - P.SOCKET) * alpha_al + P.SOCKET * alpha_ss    # m/K
    blank_strain = 0.0     # sum over built layers of alpha * dz * (T_now - T_born): kept as running integral
    built_h = 0.0
    Tp_ref = Tp
    rod_ref = np.trapezoid(Trod, dx=dx) * alpha_ss
    Tb_ref = Tb
    top_prev = 0.0
    qp_hist, qb_hist, Qgas_hist = [], [], []

    def heaters(Tp_, Tb_, Ip_, Ib_):
        ep = sp_p - Tp_
        eb = sp_b - Tb_
        up = kpp * ep + Ip_
        ub = kpb * eb + Ib_
        up_c = min(max(up, 0.0), 1.0)
        ub_c = min(max(ub, 0.0), 1.0)
        # integrate only when not saturated in the error's direction (anti-windup)
        if not ((up >= 1.0 and ep > 0) or (up <= 0.0 and ep < 0)):
            Ip_ += kpp * ep * dt / tip
        if not ((ub >= 1.0 and eb > 0) or (ub <= 0.0 and eb < 0)):
            Ib_ += kpb * eb * dt / tib
        if cs.block_offset_K != 0:
            up_c = 0.0
        return up_c * P.PLATE_HEATER_W, ub_c * P.BLOCK_HEATER_W, Ip_, Ib_

    # warm the integrators to the set-point powers so the build starts from the held state
    Ip = (P.PLATE_LOSS_WK * 165.0) / P.PLATE_HEATER_W
    Ib = (P.BLOCK_LOSS_WK * 165.0) / P.BLOCK_HEATER_W
    if cs.block_offset_K != 0:
        Tb = sp_b
        Ip = 0.0
    h_gas = cs.gas.h_top
    Tg = cs.gas.T_gas_C
    total_dwell = 0.0

    def step(Plaser, Tp_, Tb_, Trod_, Ip_, Ib_, built_h_):
        qp, qb, Ip_, Ib_ = heaters(Tp_, Tb_, Ip_, Ib_)
        # cross-flow over the plate: the bars' tops conduct (solid), the powder between them insulates
        Rp = built_h_ / cs.k_powder
        G_top = h_gas * (P.A_BLANKS * (1.0 if built_h_ > 0 else 1.0) + powder_A / (1.0 + h_gas * Rp))
        Gpg = G_top
        Gbg = h_gas * A_bt
        q_rod = kA * (Trod_[0] - Trod_[1]) / dx + 0.5 * hb * dx * (Trod_[0] - Tbox)
        Cp_ = Cp0 + c_blank * P.A_BLANKS * built_h_ + c_powder * powder_A * built_h_
        Qg = Gpg * (Tp_ - Tg) + Gbg * (Tb_ - Tg)
        dTp = (Plaser + qp - Gpg * (Tp_ - Tg) - Gp_oth * (Tp_ - Tbox) - q_rod - P.PLATE_BLOCK_WK * (Tp_ - Tb_)) / Cp_
        dTb = (qb - Gbg * (Tb_ - Tg) - Gb_oth * (Tb_ - Tbox) + P.PLATE_BLOCK_WK * (Tp_ - Tb_)) / Cb
        Tp_n = Tp_ + dt * dTp
        Tb_n = Tb_ + dt * dTb
        rhs_ = cc * Trod_ + hb * Tbox
        rhs_[0], rhs_[-1] = Tp_n, Tstage
        Trod_n = Minv @ rhs_
        return Tp_n, Tb_n, Trod_n, Ip_, Ib_, qp, qb, Qg

    for layer in range(1, cs.layers + 1):
        # scan
        for _ in range(int(round(t_scan / dt))):
            Tp_old = Tp
            Tp, Tb, Trod, Ip, Ib, qp, qb, Qg = step(P_scan, Tp, Tb, Trod, Ip, Ib, built_h)
            blank_strain += alpha_b * built_h * (Tp - Tp_old)
            qp_hist.append(qp); qb_hist.append(qb); Qgas_hist.append(Qg)
            t += dt
        built_h += P.LAYER_M
        # recoat
        for _ in range(int(round(t_rec / dt))):
            Tp_old = Tp
            Tp, Tb, Trod, Ip, Ib, qp, qb, Qg = step(0.0, Tp, Tb, Trod, Ip, Ib, built_h)
            blank_strain += alpha_b * built_h * (Tp - Tp_old)
            qp_hist.append(qp); qb_hist.append(qb); Qgas_hist.append(Qg)
            t += dt
        # dwell (the supervisor's rule: the next layer starts when the plate is within the band)
        dwell = 0.0
        if cs.dwell_band_K is not None:
            while Tp > sp + cs.dwell_band_K and dwell < 3600:
                Tp_old = Tp
                Tp, Tb, Trod, Ip, Ib, qp, qb, Qg = step(0.0, Tp, Tb, Trod, Ip, Ib, built_h)
                blank_strain += alpha_b * built_h * (Tp - Tp_old)
                qp_hist.append(qp); qb_hist.append(qb); Qgas_hist.append(Qg)
                t += dt
                dwell += dt
        total_dwell += dwell
        # top of the bed at this recoat, relative to the first recoat's state (um)
        rod_g = np.trapezoid(Trod, dx=dx) * alpha_ss
        top = (stack_coef * (Tp - Tp_ref) + (rod_g - rod_ref) + blank_strain) * 1e6
        if layer == 1:
            top_prev = 0.0
            first_top = top
        growth = top - top_prev
        top_prev = top
        rec["layer"].append(layer)
        rec["t_recoat_s"].append(round(t, 2))
        rec["Tp_C"].append(round(Tp, 3))
        rec["Tb_C"].append(round(Tb, 3))
        rec["top_um"].append(round(top, 3))
        rec["growth_um"].append(round(growth, 3))
        rec["qp_W"].append(round(float(np.mean(qp_hist[-int(t_cycle / dt):])), 2))
        rec["qb_W"].append(round(float(np.mean(qb_hist[-int(t_cycle / dt):])), 2))
        rec["Qgas_W"].append(round(float(np.mean(Qgas_hist[-int(t_cycle / dt):])), 2))
        rec["dwell_s"].append(round(dwell, 1))
        # plate-to-bore: the plate's length over the bore's at their temperatures (both 6061, fitted at 20 C)
        rec["plate_bore_closure_um"].append(round(alpha_al * P.PLATE_XY[0] * (Tp - Tb) * 1e6, 2))
        rec["block_rise_um"].append(round(alpha_al * P.WELL[2] * (Tb - sp_b) * 1e6, 2))
        qp_hist, qb_hist, Qgas_hist = qp_hist[-int(2 * t_cycle / dt):], qb_hist[-int(2 * t_cycle / dt):], Qgas_hist[-int(2 * t_cycle / dt):]
    g = np.array(rec["growth_um"])
    Tp_arr = np.array(rec["Tp_C"])
    summ = dict(
        name=cs.name, alloy=cs.alloy, A=cs.A, dwell_band_K=cs.dwell_band_K, block_offset_K=cs.block_offset_K,
        gas=asdict(cs.gas), h_rod=cs.h_rod, k_powder=cs.k_powder,
        P_scan_abs_W=round(P_scan, 1), P_mean_abs_nodwell_W=round(cs.A * E / t_cycle, 1),
        build_h=round(t / 3600, 2), dwell_total_h=round(total_dwell / 3600, 2),
        Tp_max_C=round(float(Tp_arr.max()), 2), Tp_rise_K=round(float(Tp_arr.max() - sp), 2),
        Tp_end_mean_C=round(float(Tp_arr[-20:].mean()), 2),
        Tb_max_C=round(float(max(rec["Tb_C"])), 2),
        growth_total_um=round(float(max(rec["top_um"])), 1),
        growth_max_layer_um=round(float(g.max()), 2), growth_max_at_layer=int(np.argmax(g)) + 1,
        layers_over_3um=int((g > 3.0).sum()), layers_over_1um=int((g > 1.0).sum()),
        thinnest_layer_um=round(P.LAYER_M * 1e6 - float(g.max()), 2),
        plate_bore_closure_max_um=round(float(max(rec["plate_bore_closure_um"])), 1),
        plate_bore_clearance_um=round((P.BORE_XY[0] - P.PLATE_XY[0]) * 1e6, 1),
        block_rise_max_um=round(float(max(rec["block_rise_um"])), 1),
        heater_plate_min_W=round(min(rec["qp_W"]), 1), heater_block_min_W=round(min(rec["qb_W"]), 1),
        Qgas_mean_W=round(float(np.mean(rec["Qgas_W"])), 1),
        coeffs_um_per_K=dict(stack=round(stack_coef * 1e6, 3), blanks_at_11mm=round(alpha_b * P.BLANK_H * 1e6, 3)),
        rod_q0_W=round(q_rod0, 2),
    )
    return summ, rec


def cases(gas: Gas | None = None):
    gas = gas or Gas()
    out = []
    for A in P.ABSORPTIVITY:
        out.append(Case(A=A, gas=gas, name=f"A{A:g}_nodwell"))
        out.append(Case(A=A, gas=gas, dwell_band_K=5.0, name=f"A{A:g}_dwell5"))   # ftctl's supervisor band
        out.append(Case(A=A, gas=gas, block_offset_K=-20.0, name=f"A{A:g}_block-20"))
    for A in (0.45, 0.6):
        out.append(Case(alloy="316L", A=A, gas=gas, name=f"316L_A{A:g}_nodwell"))
    return out


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("run", "one"))
    ap.add_argument("--A", type=float, default=0.6)
    ap.add_argument("--layers", type=int, default=P.LAYERS)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if a.what == "one":
        s, r = simulate(Case(A=a.A, layers=a.layers, name="one"))
        print(json.dumps(s, indent=1))
        print("first layers' growth (um):", r["growth_um"][:12])
    else:
        res = []
        for c in cases():
            s, r = simulate(c)
            res.append(s)
            (OUT / f"oneway_{c.name}.json").write_text(json.dumps(dict(summary=s, layers=r)))
            print(c.name, {k: s[k] for k in ("Tp_rise_K", "Tb_max_C", "growth_total_um", "growth_max_layer_um",
                                               "growth_max_at_layer", "layers_over_3um", "plate_bore_closure_max_um",
                                               "build_h")})
        (OUT / "oneway_summary.json").write_text(json.dumps(res, indent=1))
