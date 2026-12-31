#!/usr/bin/env python3
"""Design checks for the benchtop tube furnace, all in one run.

Design values come only from furnace/furnace_params_v*.yaml. Analysis inputs and pass criteria
come from checks/check_inputs.yaml, and design options from checks/variants.yaml (overrides on
v0.3). Every result file is stamped with the sha256 of the files it read.

    python checks/furnace_checks.py            # writes checks/results/*.json and checks/figures/*.png

Thermal routes (each number a decision rests on is computed two ways):
  route 1: hand formulas. 1D radial conduction (k at mean temperature) with the shell's natural
           convection and radiation, 1D end plugs, an analytic fin for the tube end with the flange
           as a lumped tip, and bore radiation bounded by the direct view and an adiabatic-wall
           (Clausing-type) transmission.
  route 2: 2D axisymmetric finite-volume conduction (k(T) local) of insulation, end plug and tube,
           the same surface correlations, a lumped flange, and gray-body radiation exchange in the
           bore (mouth of the hot zone, wall rings, end cap) solved with view factors.
Everything here is an estimate until checked on the built furnace.
"""
import copy
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
import yaml
from scipy.optimize import brentq, fsolve

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RES = HERE / "results"
FIG = HERE / "figures"
SIGMA = 5.670374e-8
GRAV = 9.81


# ----------------------------------------------------------------------------- utilities
def K(tc):
    return np.asarray(tc, float) + 273.15


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:12]


def load(path):
    return yaml.safe_load(Path(path).read_text())


def deep_update(d, u):
    for k, v in u.items():
        if isinstance(v, dict) and isinstance(d.get(k), dict):
            deep_update(d[k], v)
        else:
            d[k] = v
    return d


def _xy(tab):
    keys = sorted(tab, key=float)
    return np.array([float(k) for k in keys]), np.array([float(tab[k]) for k in keys])


def k_board(tab, T):
    """Fiber board conductivity: vendor table, linear in between, extended linearly past the ends."""
    xs, ys = _xy(tab)
    T = np.asarray(T, float)
    k = np.interp(T, xs, ys)
    k = np.where(T > xs[-1], ys[-1] + (ys[-1] - ys[-2]) / (xs[-1] - xs[-2]) * (T - xs[-1]), k)
    k = np.where(T < xs[0], np.maximum(ys[0] + (ys[1] - ys[0]) / (xs[1] - xs[0]) * (T - xs[0]), 0.5 * ys[0]), k)
    return k


def k_alumina(tab, T):
    """Tube conductivity: datasheet table, linear in between, flat outside."""
    xs, ys = _xy(tab)
    return np.interp(np.asarray(T, float), xs, ys)


def air(TfK):
    """Air k, kinematic viscosity, Pr (fits within ~3 % of tables, 300-800 K)."""
    return 0.0241 * (TfK / 273.15) ** 0.81, 1.33e-5 * (TfK / 273.15) ** 1.75, 0.70


def h_hcyl(Ts, Ta, D):
    """Natural convection, horizontal cylinder (Churchill-Chu)."""
    Ts = np.asarray(Ts, float)
    dT = np.maximum(Ts - Ta, 1e-6)
    Tf = K((Ts + Ta) / 2)
    k, nu, Pr = air(Tf)
    Ra = GRAV / Tf * dT * D ** 3 / (nu * nu / Pr)
    Nu = (0.60 + 0.387 * Ra ** (1 / 6) / (1 + (0.559 / Pr) ** (9 / 16)) ** (8 / 27)) ** 2
    return Nu * k / D


def h_vplate(Ts, Ta, L):
    """Natural convection, vertical plate of height L (Churchill-Chu)."""
    Ts = np.asarray(Ts, float)
    dT = np.maximum(Ts - Ta, 1e-6)
    Tf = K((Ts + Ta) / 2)
    k, nu, Pr = air(Tf)
    Ra = GRAV / Tf * dT * L ** 3 / (nu * nu / Pr)
    Nu = (0.825 + 0.387 * Ra ** (1 / 6) / (1 + (0.492 / Pr) ** (9 / 16)) ** (8 / 27)) ** 2
    return Nu * k / L


def h_rad(Ts, Ta, eps):
    T1, T2 = K(Ts), K(Ta)
    return eps * SIGMA * (T1 * T1 + T2 * T2) * (T1 + T2)


def F_disks(h, r):
    """View factor between equal coaxial disks of radius r a distance h apart (F(0) = 1)."""
    x = 2 + (np.asarray(h, float) / r) ** 2
    return 2 / (x + np.sqrt(x * x - 4))


# ----------------------------------------------------------------------------- design
def geometry(p, inp):
    t, hz, ins = p["tube"], p["heated_zone"], p["insulation"]
    g = dict(
        T_set=float(p["setpoint_max_C"]),
        r_b=t["id_mm"] / 2000, r_t=t["od_mm"] / 2000, L_tube=t["length_mm"] / 1000,
        od_mm=t["od_mm"], id_mm=t["id_mm"],
        H=hz["length_mm"] / 2000, r_f=hz["former_od_mm"] / 2000,
        t_ins=ins["radial_thickness_mm"] / 1000, P=ins["end_plug_thickness_mm"] / 1000,
        kb=ins["k_W_per_mK"],
        flange_dist=p["end_flanges"]["distance_from_heated_zone_mm"] / 1000,
        eps_shell=float(p["shell"]["emissivity"]),
        double_wall="double wall" in p["shell"]["construction"],
        eps_inner_shell=float(p["shell"].get("inner_shell_outer_emissivity",
                                             inp["double_wall_model"]["inner_shell_outer_emissivity"])),
        water_cooled="water-cooled" in p["end_flanges"]["type"],
        shields=bool(t.get("radiation_shields", False)),
        shield_offset=float(t.get("shield_offset_mm", 0)) / 1000,
    )
    g["r2"] = g["r_f"] + g["t_ins"]
    g["z_end"] = g["H"] + g["flange_dist"]
    g["L_exp"] = g["flange_dist"] - g["P"]
    fl = inp["flange"]
    g["A_f"] = fl["outside_area_m2_per_mm_tube_od"] * t["od_mm"]
    g["D_f"] = fl["diameter_over_tube_od"] * t["od_mm"] / 1000
    g["eps_f"] = float(fl["emissivity"])
    g["T_w"] = float(fl["water_collar_C"])
    g["eps_al"] = float(inp["alumina_tube"]["emissivity"])
    g["eps_end"] = float(inp["end_cover_emissivity"])
    g["k_al"] = inp["alumina_tube"]["k_W_mK"]
    g["gap"] = inp["double_wall_model"]["gap_mm"] / 1000
    g["shell_t"] = 0.0012
    g["body_od_mm"] = 2000 * (g["r2"] + g["shell_t"] + ((g["gap"] + g["shell_t"]) if g["double_wall"] else 0))
    g["body_len_mm"] = 2000 * (g["H"] + g["P"])
    return g


# ----------------------------------------------------------------------------- route 1
def double_wall_1d(g, inp, Th, Ta, Qcond):
    """Fan-ventilated double wall over the heated length: inner shell, gap air, outer shell."""
    dw = inp["double_wall_model"]
    r_i, r_o, L = g["r2"], g["r2"] + g["gap"], 2 * g["H"]
    A_i, A_o = 2 * math.pi * r_i * L, 2 * math.pi * r_o * L
    eps_eff = 1 / (1 / g["eps_inner_shell"] + (A_i / A_o) * (1 / dw["outer_shell_inner_emissivity"] - 1))
    Vdot = dw["fan_flow_L_s"] / 1000
    mdot = 101325 / (287.05 * float(K(Ta))) * Vdot
    A_gap, Dh, Lflow = math.pi * (r_o ** 2 - r_i ** 2), 2 * g["gap"], 2 * (g["H"] + g["P"])

    def hgap(Tm):
        k, nu, Pr = air(float(K(Tm)))
        u = Vdot * float(K(Tm) / K(Ta)) / A_gap
        Re = u * Dh / nu
        xs = Lflow / (Dh * Re * Pr)
        Nu = 7.55 + 0.024 * xs ** -1.14 / (1 + 0.0358 * Pr ** 0.17 * xs ** -0.64)  # developing laminar, plates
        if Re > 2300:
            f = (0.79 * math.log(Re) - 1.64) ** -2
            Nu = max(Nu, (f / 8) * (Re - 1000) * Pr / (1 + 12.7 * math.sqrt(f / 8) * (Pr ** (2 / 3) - 1)))
        return Nu * k / Dh, Re

    def eqs(x):
        Ti, To, Tm = x
        h, _ = hgap(Tm)
        Qr = SIGMA * eps_eff * A_i * (float(K(Ti)) ** 4 - float(K(To)) ** 4)
        e1 = Qcond(Ti) - (h * A_i * (Ti - Tm) + Qr)
        e2 = Qr + h * A_o * (Tm - To) - A_o * float(h_hcyl(To, Ta, 2 * r_o) + h_rad(To, Ta, g["eps_shell"])) * (To - Ta)
        e3 = mdot * 1007 * 2 * (Tm - Ta) - (h * A_i * (Ti - Tm) + h * A_o * (To - Tm))
        return [e1, e2, e3]

    sol, info, ier, msg = fsolve(eqs, [Ta + 200, Ta + 25, Ta + 10], full_output=True)
    Ti, To, Tm = (float(v) for v in sol)
    h, Re = hgap(Tm)
    return dict(ok=bool(ier == 1), T_inner=Ti, T_outer=To, T_air_mean=Tm, air_rise=2 * (Tm - Ta),
                h_gap=h, Re_gap=Re, eps_eff=eps_eff, Q=Qcond(Ti))


def fin_route1(g, Th, Ta, water, Q_tip_in):
    """Tube from the hot-zone edge to the flange: plug section insulated, exposed section a fin,
    flange a lumped tip (or a water-cooled collar at fixed temperature). Q_tip_in is radiation
    absorbed by the end cap. Returns base heat, plug-face and tip temperatures and a profile."""
    A_w = math.pi * (g["r_t"] ** 2 - g["r_b"] ** 2)
    Pm = 2 * math.pi * g["r_t"]
    P, Le = g["P"], g["L_exp"]
    th_h = Th - Ta
    Tb, Ttip = Ta + 0.4 * th_h, Ta + 0.1 * th_h
    for _ in range(200):
        k1 = float(k_alumina(g["k_al"], (Th + Tb) / 2))
        k2 = float(k_alumina(g["k_al"], (Tb + Ttip) / 2))
        Tm = (Tb + Ttip) / 2
        h = float(h_hcyl(Tm, Ta, 2 * g["r_t"]) + h_rad(Tm, Ta, g["eps_al"]))
        m = math.sqrt(h * Pm / (k2 * A_w))
        kAm, c, s = k2 * A_w * m, math.cosh(m * Le), math.sinh(m * Le)
        G1 = k1 * A_w / P
        if water:
            th_w = g["T_w"] - Ta
            th_b = (G1 * th_h + kAm * th_w / s) / (G1 + kAm * c / s)
            C2 = (th_w - th_b * c) / s
            Q_tip = kAm * (th_b - th_w * c) / s + Q_tip_in
        else:
            Gf = g["A_f"] * float(h_hcyl(Ttip, Ta, g["D_f"]) + h_rad(Ttip, Ta, g["eps_f"]))
            D = kAm * c + Gf * s
            th_b = (G1 * th_h + kAm * Q_tip_in / D) / (G1 + kAm * (Gf * c + kAm * s) / D)
            C2 = -(th_b * (Gf * c + kAm * s) - Q_tip_in) / D
            Q_tip = Gf * (th_b * c + C2 * s)
        Tb_new, Ttip_new = Ta + th_b, Ta + th_b * c + C2 * s
        if abs(Tb_new - Tb) < 1e-4 and abs(Ttip_new - Ttip) < 1e-4:
            break
        Tb, Ttip = 0.5 * (Tb + Tb_new), 0.5 * (Ttip + Ttip_new)
    x = np.linspace(0, P + Le, 121)
    prof = np.where(x <= P, Th - (Th - Tb_new) * x / P,
                    Ta + th_b * np.cosh(m * (x - P)) + C2 * np.sinh(m * (x - P)))
    return dict(Q_base=G1 * (th_h - th_b), T_plug_face=Tb_new, T_tip=Ttip_new, Q_tip=Q_tip,
                x_mm=(x * 1000).tolist(), T_profile=prof.tolist())


def route1(g, inp, Th, Ta, kb_scale=1.0, shields=None, water=None, double_wall=None):
    shields = g["shields"] if shields is None else shields
    water = g["water_cooled"] if water is None else water
    double_wall = g["double_wall"] if double_wall is None else double_wall
    kb = {k: v * kb_scale for k, v in g["kb"].items()}
    r_f, r2, L = g["r_f"], g["r2"], 2 * g["H"]
    lnr = math.log(r2 / r_f)

    def Qcond(Ts):
        return 2 * math.pi * L * float(k_board(kb, (Th + Ts) / 2)) * (Th - Ts) / lnr

    out = {}
    A_sh = 2 * math.pi * (r2 + g["shell_t"]) * L
    Ts1 = brentq(lambda T: Qcond(T) - A_sh * float(h_hcyl(T, Ta, 2 * r2) + h_rad(T, Ta, g["eps_shell"])) * (T - Ta),
                 Ta + 1e-6, Th - 1e-6)
    out["single_wall_skin_C"] = Ts1
    if double_wall:
        dw = double_wall_1d(g, inp, Th, Ta, Qcond)
        out["double_wall"] = dw
        out["Q_radial"], out["skin_C"], out["inner_shell_C"] = dw["Q"], dw["T_outer"], dw["T_inner"]
    else:
        out["Q_radial"], out["skin_C"], out["inner_shell_C"] = Qcond(Ts1), Ts1, Ts1
    # end plugs (one end)
    A_p = math.pi * (r2 ** 2 - g["r_t"] ** 2)
    Tp = brentq(lambda T: float(k_board(kb, (Th + T) / 2)) * A_p * (Th - T) / g["P"]
                - A_p * float(h_vplate(T, Ta, 2 * r2) + h_rad(T, Ta, g["eps_end"])) * (T - Ta), Ta + 1e-6, Th - 1e-6)
    out["end_face_C"] = Tp
    out["Q_plug_each"] = float(k_board(kb, (Th + Tp) / 2)) * A_p * (Th - Tp) / g["P"]
    # bore radiation (one end)
    A_d, Lb = math.pi * g["r_b"] ** 2, g["flange_dist"]
    F_dir = float(F_disks(Lb, g["r_b"]))
    W = 1 / (1 + 3 * Lb / (8 * g["r_b"]))
    out["bore_view_factor_direct"], out["bore_transmission_adiabatic"] = F_dir, W
    if shields:
        q_dir = q_up = 0.0
    else:
        Eb = SIGMA * float(K(Th)) ** 4
        q_dir = g["eps_f"] * F_dir * A_d * Eb      # absorbed by the cap, direct view only (low bound)
        q_up = W * A_d * Eb                          # adiabatic walls, cap absorbs everything (high bound)
    out["Q_bore_cap_low"], out["Q_bore_cap_high"] = q_dir, q_up
    lo = fin_route1(g, Th, Ta, water, q_dir)
    hi = fin_route1(g, Th, Ta, water, q_up)
    out["tube_low"], out["tube_high"] = lo, hi
    out["flange_C_low"], out["flange_C_high"] = lo["T_tip"], hi["T_tip"]
    out["Q_tube_each"] = lo["Q_base"]
    out["Q_collar_each_low"] = lo["Q_tip"] if water else None
    out["Q_collar_each_high"] = hi["Q_tip"] if water else None
    # total: radial + two ends; bore loss taken at the high (adiabatic-wall) bound
    out["Q_total"] = out["Q_radial"] + 2 * (out["Q_plug_each"] + lo["Q_base"] + q_up)
    out["Q_total_bore_low"] = out["Q_radial"] + 2 * (out["Q_plug_each"] + lo["Q_base"] + q_dir)
    return out


def r1_skin_vs_thickness(g, inp, Th, Ta, t_mm):
    gg = dict(g)
    res = []
    for t in t_mm:
        gg["t_ins"] = t / 1000
        gg["r2"] = gg["r_f"] + gg["t_ins"]
        res.append(route1(gg, inp, Th, Ta, double_wall=False, shields=True, water=True)["single_wall_skin_C"])
    return res


# ----------------------------------------------------------------------------- route 2
def bore_viewfactors(r_b, zf):
    """Surfaces: 0 = mouth of the hot zone (disk at zf[0]), 1..N = wall rings, N+1 = end cap at zf[-1]."""
    A_d = math.pi * r_b ** 2
    a, b = zf[:-1], zf[1:]
    N = len(a)
    Ar = 2 * math.pi * r_b * (b - a)
    AF = np.zeros((N + 2, N + 2))
    AF[0, 1:N + 1] = A_d * (F_disks(a - zf[0], r_b) - F_disks(b - zf[0], r_b))
    AF[0, N + 1] = A_d * F_disks(zf[-1] - zf[0], r_b)
    AF[1:N + 1, N + 1] = A_d * (F_disks(zf[-1] - b, r_b) - F_disks(zf[-1] - a, r_b))
    for i in range(N):
        j = np.arange(i + 1, N)
        AF[1 + i, 1 + j] = A_d * (F_disks(a[j] - b[i], r_b) - F_disks(a[j] - a[i], r_b)
                                  - F_disks(b[j] - b[i], r_b) + F_disks(b[j] - a[i], r_b))
        AF[1 + i, 1 + i] = Ar[i] - 2 * A_d * (1 - F_disks(b[i] - a[i], r_b))
    AF = np.triu(AF) + np.triu(AF, 1).T
    A = np.concatenate([[A_d], Ar, [A_d]])
    F = AF / A[:, None]
    return A, F


def route2(g, inp, Th, Ta, dr=1e-3, dz=2.5e-3, kb_scale=1.0, shields=None, water=None, dw=None,
           mode="heater", max_iter=1500, tol=2e-3, relax=0.7):
    """2D axisymmetric model of one half of the furnace (symmetric about the center plane).

    mode "fixed":  everything inside the former OD over the heated length is held at Th, the
                   assumption route 1 makes, so the two can be compared number for number.
    mode "heater": tube, air gap and former are modeled; the winding is a uniform source on the
                   former OD whose power is adjusted until the tube outer wall at the center (the
                   control thermocouple) reads Th. Radiation is exchanged along the whole bore.
    """
    shields = g["shields"] if shields is None else shields
    water = g["water_cooled"] if water is None else water
    kb = {k: v * kb_scale for k, v in g["kb"].items()}
    r_b, r_t, r_f, r2, H, P, z_end = (g[k] for k in ("r_b", "r_t", "r_f", "r2", "H", "P", "z_end"))
    r_fi = r_t + inp["former"]["id_clearance_mm"] / 1000
    k_former = float(inp["former"]["k_W_mK"])
    Nr, Nz = int(round((r2 - r_b) / dr)), int(round(z_end / dz))
    rc, zc = r_b + (np.arange(Nr) + 0.5) * dr, (np.arange(Nz) + 0.5) * dz
    R, Z = np.meshgrid(rc, zc, indexing="ij")
    HOT, BOARD, TUBE, VOID, GAP, FORMER = 0, 1, 2, 3, 4, 5
    mat = np.full((Nr, Nz), VOID)
    if mode == "fixed":
        mat[(Z < H) & (R < r_f)] = HOT
        mat[(Z > H) & (R < r_t)] = TUBE
    else:
        mat[R < r_t] = TUBE
        mat[(Z < H) & (R > r_t) & (R < r_fi)] = GAP
        mat[(Z < H) & (R > r_fi) & (R < r_f)] = FORMER
    mat[(Z < H) & (R > r_f)] = BOARD
    mat[(Z > H) & (Z < H + P) & (R > r_t)] = BOARD
    unk = (mat != HOT) & (mat != VOID)
    n = int(unk.sum())
    idx = -np.ones((Nr, Nz), int)
    idx[unk] = np.arange(n)
    nf = n                                                   # flange node
    Arf = 2 * np.pi * (r_b + np.arange(Nr + 1) * dr) * dz    # radial face i at r_b + i*dr
    Azf = 2 * np.pi * rc * dr                                # axial face of column i
    jH = int(round(H / dz))
    i_tc = int(round((r_t - r_b) / dr)) - 1                  # tube cell at the outer wall
    i_src = int(round((r_f - r_b) / dr)) - 1                 # former cell at its OD (winding)
    gap_w = r_fi - r_t

    # radiation enclosure in the bore: surfaces [disk at zf[0], rings..., disk at zf[-1]]
    surf = None
    if mode == "fixed" and not shields:
        zf = np.concatenate([[H], (np.arange(jH, Nz) + 1) * dz])
        src = [("Th",)] + [("cell", j) for j in range(jH, Nz)] + [("cap",)]
        eps = [1.0] + [g["eps_al"]] * (Nz - jH) + [g["eps_f"]]
        surf = (zf, src, eps)
    elif mode == "heater":
        jmax = min(int(round((H + g["shield_offset"]) / dz)), Nz - 1) if shields else Nz
        edges = np.arange(jmax + 1) * dz
        zf = np.concatenate([-edges[::-1], edges[1:]])
        cells = [("cell", j) for j in range(jmax - 1, -1, -1)] + [("cell", j) for j in range(jmax)]
        end = ("rerad",) if shields else ("cap",)
        e_end = 0.0 if shields else g["eps_f"]
        src = [end] + cells + [end]
        eps = [e_end] + [g["eps_al"]] * (2 * jmax) + [e_end]
        surf = (zf, src, eps)
    if surf is not None:
        zf, src, eps_s = surf
        eps_s = np.array(eps_s)
        A_s, F_s = bore_viewfactors(r_b, zf)
        assert np.allclose(F_s.sum(axis=1), 1, atol=1e-6), "view factors do not sum to 1"
        M_rad = np.eye(len(A_s)) - (1 - eps_s)[:, None] * F_s
        cell_j = np.array([s[1] if s[0] == "cell" else -1 for s in src])
        plus = np.zeros(len(src), bool)                      # surfaces on the modeled (+z) side
        if mode == "fixed":
            plus[1:-1] = True
        else:
            plus[1 + len(cells) // 2: 1 + len(cells)] = True
        is_cap = np.array([s[0] == "cap" for s in src])
        is_rerad = np.array([s[0] == "rerad" for s in src])
        lin_coef = 4 * eps_s * SIGMA * A_s * (1 - np.diag(F_s) * (1 - eps_s))

    T = np.where(mat == HOT, Th, 0.5 * (Th + Ta))
    Tfl = g["T_w"] if water else Ta + 0.15 * (Th - Ta)
    P_half = 0.5 * route1(g, inp, Th, Ta, kb_scale=kb_scale, shields=shields, water=water)["Q_total"]

    def kfield(T):
        k = np.zeros((Nr, Nz))
        m = mat == BOARD
        k[m] = k_board(kb, T[m])
        m = mat == TUBE
        k[m] = k_alumina(g["k_al"], T[m])
        m = mat == GAP
        k[m] = air(K(T[m]))[0] + 4 * SIGMA * K(T[m]) ** 3 * gap_w / (2 / g["eps_al"] - 1)
        k[mat == FORMER] = k_former
        return k

    def faces(T, k):
        F = []
        ma, mb = mat[:-1, :], mat[1:, :]
        A = np.broadcast_to(Arf[1:Nr][:, None], (Nr - 1, Nz))
        ka, kbb = k[:-1, :], k[1:, :]
        ia, ib = idx[:-1, :], idx[1:, :]
        m = unk[:-1, :] & unk[1:, :]
        F.append(("cond", ia[m], ib[m], A[m] / (0.5 * dr / ka[m] + 0.5 * dr / kbb[m]), None))
        m = (ma == HOT) & unk[1:, :]
        F.append(("hot", ib[m], None, A[m] * kbb[m] / (0.5 * dr), Th))
        m = (ma == TUBE) & (mb == VOID)
        Ts = T[:-1, :][m]
        h = h_hcyl(Ts, Ta, 2 * r_t) + h_rad(Ts, Ta, g["eps_al"])
        F.append(("tube_surf", ia[m], None, 1 / (1 / (h * A[m]) + 0.5 * dr / (ka[m] * A[m])), Ta))
        ma, mb = mat[:, :-1], mat[:, 1:]
        A = np.broadcast_to(Azf[:, None], (Nr, Nz - 1))
        ka, kbb = k[:, :-1], k[:, 1:]
        ia, ib = idx[:, :-1], idx[:, 1:]
        m = unk[:, :-1] & unk[:, 1:]
        F.append(("cond", ia[m], ib[m], A[m] / (0.5 * dz / ka[m] + 0.5 * dz / kbb[m]), None))
        m = (ma == HOT) & unk[:, 1:]
        F.append(("hot", ib[m], None, A[m] * kbb[m] / (0.5 * dz), Th))
        m = (ma == BOARD) & (mb == VOID)
        Ts = T[:, :-1][m]
        h = h_vplate(Ts, Ta, 2 * r2) + h_rad(Ts, Ta, g["eps_end"])
        F.append(("plug_face", ia[m], None, 1 / (1 / (h * A[m]) + 0.5 * dz / (ka[m] * A[m])), Ta))
        m = mat[-1, :] == BOARD
        Ts, A, kk = T[-1, m], Arf[Nr] * np.ones(m.sum()), k[-1, m]
        if dw is None:
            h = h_hcyl(Ts, Ta, 2 * r2) + h_rad(Ts, Ta, g["eps_shell"])
            F.append(("shell", idx[-1, m], None, 1 / (1 / (h * A) + 0.5 * dr / (kk * A)), Ta))
        else:
            hr = dw["eps_eff"] * SIGMA * (K(Ts) ** 2 + K(dw["T_outer"]) ** 2) * (K(Ts) + K(dw["T_outer"]))
            F.append(("shell", idx[-1, m], None, 1 / (1 / (dw["h_gap"] * A) + 0.5 * dr / (kk * A)), dw["T_air_mean"]))
            F.append(("shell", idx[-1, m], None, 1 / (1 / (hr * A) + 0.5 * dr / (kk * A)), dw["T_outer"]))
        m = mat[:, -1] == TUBE
        F.append(("flange", idx[m, -1], nf, Azf[m] * k[m, -1] / (0.5 * dz), None))
        return F

    def rad(T, Tfl):
        """Absorbed radiation (W) for tube cells j on the modeled side, at the cap, and the mouth's net loss."""
        if surf is None:
            return {}, 0.0, 0.0, {}, 0.0
        Tsurf = np.empty(len(A_s))
        for s_i, s in enumerate(src):
            Tsurf[s_i] = Th if s[0] == "Th" else (T[0, s[1]] if s[0] == "cell" else (Tfl if s[0] == "cap" else Ta))
        J = np.linalg.solve(M_rad, eps_s * SIGMA * K(Tsurf) ** 4)
        Qout = A_s * (J - F_s @ J)
        lin = lin_coef * K(Tsurf) ** 3
        q_cells = {int(cell_j[s_i]): -Qout[s_i] for s_i in np.where(plus & (cell_j >= 0))[0]}
        lin_cells = {int(cell_j[s_i]): lin[s_i] for s_i in np.where(plus & (cell_j >= 0))[0]}
        q_cap = -Qout[-1] if is_cap[-1] else 0.0
        q_mouth = Qout[0] if src[0][0] == "Th" else 0.0
        return q_cells, q_cap, q_mouth, lin_cells, (lin[-1] if is_cap[-1] else 0.0)

    it, dT, P_err = 0, 1e9, 1e9
    src_cells = idx[i_src, :jH] if mode == "heater" else None
    for it in range(1, max_iter + 1):
        k = kfield(T)
        diag = np.zeros(n + 1)
        rhs = np.zeros(n + 1)
        rows, cols, vals = [], [], []
        for kind, a, b, G, Tsink in faces(T, k):
            if kind in ("cond", "flange"):
                b = np.broadcast_to(np.asarray(b), a.shape)
                rows += [a, b, a, b]
                cols += [a, b, b, a]
                vals += [G, G, -G, -G]
            else:
                np.add.at(diag, a, G)
                np.add.at(rhs, a, G * Tsink)
        q_cells, q_cap, q_mouth, lin_cells, lin_cap = rad(T, Tfl)
        for j, q in q_cells.items():
            c_ = idx[0, j]
            rhs[c_] += q + lin_cells[j] * T[0, j]
            diag[c_] += lin_cells[j]
        if water:
            diag[nf] += 1e6
            rhs[nf] += 1e6 * g["T_w"]
        else:
            Gf = g["A_f"] * float(h_hcyl(Tfl, Ta, g["D_f"]) + h_rad(Tfl, Ta, g["eps_f"]))
            diag[nf] += Gf + lin_cap
            rhs[nf] += Gf * Ta + q_cap + lin_cap * Tfl
        Amat = (sp.coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
                              shape=(n + 1, n + 1)).tocsr() + sp.diags(diag)).tocsc()
        if mode == "heater":   # the system is linear in the source: solve for a unit source and for the rest
            b_src = np.zeros(n + 1)
            b_src[src_cells] = dz / H
            lu = spla.splu(Amat)
            x0, x1 = lu.solve(rhs), lu.solve(b_src)
            c_tc = idx[i_tc, 0]
            P_target = (Th - x0[c_tc]) / x1[c_tc]
            P_err = abs(P_target - P_half) / P_target
            P_half = P_half + relax * (P_target - P_half)
            x = x0 + P_half * x1
        else:
            x = spla.spsolve(Amat, rhs)
            P_err = 0.0
        Tn = T.copy()
        Tn[unk] = x[:n]
        dT = max(np.max(np.abs(Tn[unk] - T[unk])), abs(x[nf] - Tfl))
        T[unk] = T[unk] + relax * (Tn[unk] - T[unk])
        Tfl = Tfl + relax * (x[nf] - Tfl)
        if dT < tol and P_err < 1e-5:
            break

    k = kfield(T)
    flows = dict(hot=0.0, shell=0.0, plug_face=0.0, tube_surf=0.0, flange_cond=0.0)
    Tflat = T[unk]
    for kind, a, b, G, Tsink in faces(T, k):
        if kind == "hot":
            flows["hot"] += float(np.sum(G * (Tsink - Tflat[a])))
        elif kind in ("shell", "plug_face", "tube_surf"):
            flows[kind] += float(np.sum(G * (Tflat[a] - Tsink)))
        elif kind == "flange":
            flows["flange_cond"] += float(np.sum(G * (Tflat[a] - Tfl)))
    q_cells, q_cap, q_mouth, _, _ = rad(T, Tfl)
    flows["heater"] = P_half if mode == "heater" else 0.0
    flows["mouth_rad"] = float(q_mouth)
    flows["cap_rad_absorbed"] = float(q_cap)
    flows["flange_out"] = flows["flange_cond"] + flows["cap_rad_absorbed"]
    q_in = flows["hot"] + flows["mouth_rad"] + flows["heater"]
    q_out = flows["shell"] + flows["plug_face"] + flows["tube_surf"] + flows["flange_out"]
    j0 = 0 if mode == "heater" else jH
    tube_T = np.array([T[mat[:, j] == TUBE, j].mean() for j in range(j0, Nz)])
    tube_z = (zc[j0:] - H) * 1000                      # measured from the end of the heated zone
    shell_T = T[-1, mat[-1, :] == BOARD]
    plug_rows = np.where((zc > H) & (zc < H + P))[0]
    plug_face_T = T[(mat[:, plug_rows[-1]] == BOARD), plug_rows[-1]]
    vol = 2 * np.pi * R * dr * dz
    rho_c = np.zeros_like(T)
    rho_c[mat == BOARD] = inp["fiber_board"]["density_kg_m3"] * inp["fiber_board"]["cp_J_gK"] * 1e3
    rho_c[mat == TUBE] = inp["alumina_tube"]["density_g_cm3"] * 1e6 * inp["alumina_tube"]["cp_J_gK"]
    rho_c[mat == FORMER] = inp["former"]["density_g_cm3"] * 1e6 * inp["former"]["cp_J_gK"]
    E = {name: 2 * float(np.sum((rho_c * vol * (T - Ta))[mat == code]))
         for name, code in (("board", BOARD), ("tube", TUBE), ("former", FORMER))}
    jp = int(round((H + P) / dz)) - 1                  # last tube row inside the end plug
    i_tube = mat[:, jp] == TUBE
    out = dict(
        mode=mode, converged=bool(dT < tol and P_err < 1e-4), iterations=it, grid=[Nr, Nz],
        dr_mm=dr * 1e3, dz_mm=dz * 1e3,
        Q_total=2 * q_out, balance_error=float((q_in - q_out) / max(q_in, 1e-9)),
        flows_one_end=flows,
        skin_max_C=float(shell_T.max()), skin_mean_C=float(shell_T.mean()),
        end_face_max_C=float(plug_face_T.max()), end_face_mean_C=float(np.average(
            plug_face_T, weights=rc[mat[:, plug_rows[-1]] == BOARD])),
        flange_C=float(Tfl), tube_at_plug_face_C=float(T[i_tube, jp].mean()),
        tube_max_gradient_K_per_mm=float(np.max(np.abs(np.diff(tube_T[tube_z > 0]))) / (dz * 1000)),
        tube_z_mm=tube_z.tolist(), tube_T=tube_T.tolist(), E_J=E,
    )
    if mode == "heater":
        Tw = T[i_src, :jH]
        Tc = tube_T[0]
        zz = zc[:jH] * 1000
        def zone(dTz):
            ok = tube_T[:jH] >= Tc - dTz
            return 2 * float(zz[np.argmin(ok)] if not ok.all() else zz[-1])
        out.update(heater_W=2 * P_half, winding_max_C=float(Tw.max()), winding_center_C=float(Tw[0]),
                   winding_end_C=float(Tw[-1]), tube_center_C=float(Tc), tube_at_zone_end_C=float(tube_T[jH - 1]),
                   uniform_zone_5K_mm=zone(5.0), uniform_zone_10K_mm=zone(10.0))
    return out


# ----------------------------------------------------------------------------- checks
def verdict(ok, marginal=False):
    return "PASS" if ok and not marginal else ("MARGINAL" if ok else "FAIL")


def electrical(p, inp):
    s, c, ka = inp["supply"], inp["criteria"], inp["kanthal_a1"]
    h = p["heater"]
    n = int(h.get("parallel_sections", 1))
    d, L = float(h["wire_diameter_mm"]), float(h["wire_length_m"])
    R_wire = ka["resistivity_ohm_mm2_per_m"] * L / (math.pi * d * d / 4)
    R_cold = R_wire / n ** 2
    R_hot = R_cold * ka["ct_at_1100C"]
    V = float(h["supply_V"])
    fuse_A = float(p["controls"].get("fuse_A", s["fuse_A"]))
    new_bench = V == s["nominal_V"]
    V_lo, V_hi = (s["low_V"], s["high_V"]) if new_bench else (0.9 * V, 1.05 * V)
    surf_cm2 = math.pi * (d / 10) * (L * 100)
    I_max = V_hi / R_cold
    out = dict(
        parallel_sections=n, wire_d_mm=d, wire_L_m=L, R_cold_ohm=R_cold, R_hot_ohm=R_hot,
        V_nom=V, V_low=V_lo, V_high=V_hi,
        P_hot_nom_W=V ** 2 / R_hot, P_hot_low_W=V_lo ** 2 / R_hot, P_hot_high_W=V_hi ** 2 / R_hot,
        P_cold_high_W=V_hi ** 2 / R_cold,
        I_hot_nom_A=V / R_hot, I_max_A=I_max,
        surface_load_nom_W_cm2=V ** 2 / R_hot / surf_cm2, surface_load_high_W_cm2=V_hi ** 2 / R_hot / surf_cm2,
        turns=L / (math.pi * p["heated_zone"]["former_od_mm"] / 1000),
    )
    out["pitch_mm"] = p["heated_zone"]["length_mm"] / out["turns"]
    out["pitch_over_d"] = out["pitch_mm"] / d
    out["surface_load_verdict"] = verdict(out["surface_load_high_W_cm2"] <= c["surface_load_max_W_cm2"])
    if new_bench:
        out["fuse_A"] = fuse_A
        out["fuse_limit_A"] = c["fuse_continuous_fraction"] * fuse_A
        out["fuse_verdict"] = verdict(I_max <= out["fuse_limit_A"])
        out["branch_limit_A"] = c["branch_continuous_fraction"] * s["branch_circuit_A"]
        out["branch_verdict"] = verdict(I_max <= out["branch_limit_A"])
        out["ssr_cord_verdict"] = verdict(I_max <= min(s["ssr_A"], s["cord_plug_A"]))
        out["max_heater_W_on_circuit"] = (out["branch_limit_A"] * s["high_V"]) * (V / s["high_V"]) ** 2 / ka["ct_at_1100C"]
    return out


def ramp_limit(inp, od_mm):
    for row in inp["alumina_tube"]["ramp_limit_C_per_min"]:
        if od_mm <= row["od_max_mm"]:
            return row["limit"]


def thermal_mass(g, inp, p, r2h, Ta):
    """Core = parts at the hot-zone temperature (tube over the heated length, former, wire); it sets the
    cooling rate in the first minutes. Full = stored heat of the whole 2D field (board, tube, former)
    plus the wire, per kelvin of setpoint rise; it sets the rate once the board follows."""
    at, fm, ka = inp["alumina_tube"], inp["former"], inp["kanthal_a1"]
    L = 2 * g["H"]
    tube = math.pi * (g["r_t"] ** 2 - g["r_b"] ** 2) * L * at["density_g_cm3"] * 1e6 * at["cp_J_gK"]
    r_fi = g["r_t"] + fm["id_clearance_mm"] / 1000
    former = math.pi * (g["r_f"] ** 2 - r_fi ** 2) * L * fm["density_g_cm3"] * 1e6 * fm["cp_J_gK"]
    h = p["heater"]
    wire = (math.pi * (h["wire_diameter_mm"] / 1000) ** 2 / 4 * h["wire_length_m"]
            * ka["density_g_cm3"] * 1e6 * ka["cp_J_gK"])
    core = tube + former + wire
    full = sum(r2h["E_J"].values()) / (g["T_set"] - Ta) + wire
    return dict(C_core_J_K=core, C_full_J_K=full, tube_J_K=tube, former_J_K=former, wire_J_K=wire)


def run_case(name, p, inp, src, Ta=None, fine=True):
    c = inp["criteria"]
    Ta = inp["ambient_C"] if Ta is None else Ta
    g = geometry(p, inp)
    Th = g["T_set"] + inp["hot_face_offset_K"]
    res = dict(case=name, stamp=src, geometry={k: v for k, v in g.items() if not isinstance(v, dict)},
               ambient_C=Ta, hot_face_C=Th, checks={})
    chk = res["checks"]
    el = electrical(p, inp)
    res["electrical"] = el
    r1 = route1(g, inp, Th, Ta)
    dwres = r1.get("double_wall")
    r2x = route2(g, inp, Th, Ta, dw=dwres, mode="fixed")                     # same assumptions as route 1
    r2c = route2(g, inp, Th, Ta, dw=dwres, mode="heater")                    # coarse mesh
    r2 = route2(g, inp, Th, Ta, dr=0.5e-3, dz=1.25e-3, dw=dwres, mode="heater") if fine else r2c
    res["route1"], res["route2_fixed"], res["route2"], res["route2_coarse"] = r1, r2x, r2, r2c
    losses = dict(route1=r1["Q_total"], route1_direct_bore=r1["Q_total_bore_low"],
                  route2_fixed=r2x["Q_total"], route2_heater=r2["Q_total"], route2_heater_coarse=r2c["Q_total"])
    res["losses_W"] = losses
    loss_cons = max(r1["Q_total"], r2x["Q_total"], r2["Q_total"])

    # 1. heater power against heat loss, at the supply you have
    m_cons, m_best = el["P_hot_nom_W"] / loss_cons, el["P_hot_nom_W"] / r2["Q_total"]
    chk["power_margin"] = dict(criterion=f">= {c['power_margin_min']} x loss at {g['T_set']:.0f} C",
                               P_hot_nom_W=el["P_hot_nom_W"], P_hot_low_W=el["P_hot_low_W"],
                               loss_best_W=r2["Q_total"], loss_conservative_W=loss_cons,
                               margin_best=m_best, margin_conservative=m_cons,
                               verdict=verdict(m_cons >= c["power_margin_min"]))

    def loss_r1(T):
        return route1(g, inp, T + inp["hot_face_offset_K"], Ta)["Q_total"]

    def loss_r2(T):
        return route2(g, inp, T, Ta, dw=route1(g, inp, T, Ta).get("double_wall"), mode="heater")["Q_total"]

    if el["P_hot_nom_W"] < r2["Q_total"]:
        ct = lambda T: float(np.interp(T, *_xy(inp["kanthal_a1"]["ct_table"])))
        P_at = lambda T: el["P_hot_nom_W"] * inp["kanthal_a1"]["ct_at_1100C"] / ct(T)
        chk["power_margin"]["stall_C_route1"] = brentq(lambda T: loss_r1(T) - P_at(T), Ta + 20, g["T_set"])
        chk["power_margin"]["stall_C_route2"] = brentq(lambda T: loss_r2(T) - P_at(T), Ta + 20, g["T_set"], xtol=1)
    if el["P_hot_high_W"] > r2["Q_total"]:
        try:   # stuck-on SSR at high line: where the furnace would settle (route 1, k extrapolated)
            chk["power_margin"]["runaway_C_route1"] = brentq(lambda T: loss_r1(T) - el["P_hot_high_W"], g["T_set"], 1800)
        except ValueError:
            chk["power_margin"]["runaway_C_route1"] = ">1800"
    # 2. element surface load and temperature
    chk["surface_load"] = dict(criterion=f"<= {c['surface_load_max_W_cm2']} W/cm2 at {el['V_high']:.0f} V",
                               result=el["surface_load_high_W_cm2"], verdict=el["surface_load_verdict"],
                               winding_max_C_route2=r2.get("winding_max_C"))
    # 3. currents
    if "fuse_verdict" in el:
        chk["fuse"] = dict(criterion=f"I_max <= {el['fuse_limit_A']:.1f} A (80 % of {el['fuse_A']:.0f} A fuse)",
                           result=el["I_max_A"], verdict=el["fuse_verdict"])
        chk["branch_circuit"] = dict(criterion=f"I_max <= {el['branch_limit_A']:.1f} A (80 % of 15 A circuit)",
                                     result=el["I_max_A"], verdict=el["branch_verdict"])
        chk["ssr_cord"] = dict(criterion="I_max <= 15 A cord/plug and 25 A SSR", result=el["I_max_A"],
                               verdict=el["ssr_cord_verdict"])
    # 4. outer skin
    if g["double_wall"]:
        s1 = s2 = r1["skin_C"]
        how = "double wall: route 1 gap model only (fan not specified)"
    else:
        s1, s2 = r1["skin_C"], r2["skin_max_C"]
        how = "single wall: route 1 (1D) and route 2 (2D, maximum along the shell)"
    chk["skin"] = dict(criterion=f"<= {c['skin_max_C']} C", route1_C=s1, route2_C=s2, method=how,
                       verdict=verdict(max(s1, s2) <= c["skin_max_C"]))
    chk["end_faces"] = dict(criterion=f"<= {c['other_hot_parts_max_C']} C or guarded",
                            route1_C=r1["end_face_C"], route2_mean_C=r2["end_face_mean_C"],
                            route2_max_next_to_tube_C=r2["end_face_max_C"],
                            verdict=verdict(max(r1["end_face_C"], r2["end_face_mean_C"]) <= c["other_hot_parts_max_C"]))
    # 5. O-ring
    if g["water_cooled"]:
        chk["oring"] = dict(criterion=f"<= {c['oring_max_C']} C",
                            result="set by the collar design, which is not in the parameter file",
                            heat_into_each_collar_route1_W=[r1["Q_collar_each_low"], r1["Q_collar_each_high"]],
                            heat_into_each_collar_route2_W=r2["flows_one_end"]["flange_out"],
                            verdict="NOT RECOMPUTED")
    else:
        lo, hi = r1["flange_C_low"], r1["flange_C_high"]
        worst2 = max(r2["flange_C"], r2x["flange_C"])
        chk["oring"] = dict(criterion=f"<= {c['oring_max_C']} C",
                            route1_bounds_C=[lo, hi], route2_C=r2["flange_C"], route2_fixed_C=r2x["flange_C"],
                            verdict=verdict(worst2 <= c["oring_max_C"], marginal=hi > c["oring_max_C"]))
    chk["tube_ends"] = dict(criterion=f"<= {c['other_hot_parts_max_C']} C or guarded",
                            tube_at_plug_face_C=r2["tube_at_plug_face_C"],
                            flange_C=(g["T_w"] if g["water_cooled"] else r2["flange_C"]),
                            verdict=verdict(r2["tube_at_plug_face_C"] <= c["other_hot_parts_max_C"]))
    # 6. ramp, natural cooling, heat-up
    lim = ramp_limit(inp, g["od_mm"])
    chk["ramp"] = dict(criterion=f"<= {lim} C/min (datasheet, OD {g['od_mm']} mm)",
                       result=p["ramp_rate_C_per_min"], verdict=verdict(p["ramp_rate_C_per_min"] <= lim))
    tm = thermal_mass(g, inp, p, r2, Ta)
    rate_core = r2["Q_total"] / tm["C_core_J_K"] * 60
    rate_full = r2["Q_total"] / tm["C_full_J_K"] * 60
    chk["natural_cooling"] = dict(criterion=f"<= {lim} C/min at the start of an uncontrolled cool-down from {g['T_set']:.0f} C",
                                  first_minutes_C_per_min=rate_core, once_board_follows_C_per_min=rate_full,
                                  thermal_mass=tm, verdict=verdict(rate_full <= lim, marginal=rate_core > lim))
    ramp = min(p["ramp_rate_C_per_min"], lim)
    Ts_ = np.linspace(Ta + 25, g["T_set"], 44)
    need = np.array([loss_r1(T) for T in Ts_]) + tm["C_full_J_K"] * ramp / 60
    held = need <= el["P_hot_nom_W"]
    Tg = np.linspace(Ta + 1, g["T_set"] - 2, 120)
    Lg = np.array([loss_r1(T) for T in Tg])
    hours = {}
    for lab, C in (("core_only", tm["C_core_J_K"]), ("full", tm["C_full_J_K"])):
        rate = np.minimum(ramp / 60, (el["P_hot_nom_W"] - Lg) / C)          # K/s
        hours[lab] = (float(np.sum(np.diff(Tg) / rate[:-1]) / 3600) if np.all(rate > 0) else None)
    chk["heat_up"] = dict(ramp_C_per_min=ramp, power_needed_at_setpoint_W=float(need[-1]),
                          ramp_held_up_to_C=(float(Ts_[held][-1]) if held.any() else None),
                          hours_to_setpoint=hours,
                          note="route 1 loss (conservative); thermal mass between the core alone and the full 2D field")
    # 7. over-temperature protection
    ctl = p["controls"]["overtemp_protection"]
    independent = ("software" not in ctl) and ("contactor" in ctl)
    chk["overtemp"] = dict(criterion=c["overtemp"], design=ctl,
                           note="an SSR usually fails shorted; an alarm on the same controller and thermocouple cannot remove power",
                           verdict=verdict(independent))
    # 8. purge
    V_tube = math.pi * g["r_b"] ** 2 * g["L_tube"] * 1000
    flow = inp["argon"]["purge_flow_L_min"]
    chk["purge"] = dict(criterion=f">= {c['purge_volumes_min']} tube volumes before heating",
                        tube_volume_L=V_tube, minutes_for_5_volumes=c["purge_volumes_min"] * V_tube / flow,
                        residual_O2_ppm_if_well_mixed=20.9e4 * math.exp(-c["purge_volumes_min"]),
                        verdict="PASS if the procedure waits this long")
    # 9. wafer
    w = inp["wafer"]
    half = w["diameter_mm"] / 2 + w["side_clearance_mm"]
    rb = g["id_mm"] / 2
    if half < rb:
        y = rb - math.sqrt(rb ** 2 - half ** 2)
        chk["wafer"] = dict(criterion=f"{w['diameter_mm']} mm wafer flat with {w['side_clearance_mm']} mm each side",
                            wafer_height_above_tube_bottom_mm=[y, g["id_mm"] - y],
                            uniform_zone_5K_mm=r2["uniform_zone_5K_mm"], uniform_zone_10K_mm=r2["uniform_zone_10K_mm"],
                            verdict="PASS")
    else:
        chk["wafer"] = dict(criterion="wafer fits", verdict="FAIL")
    # 10. control thermocouple
    tc = inp["control_thermocouple"]
    sheath = float(p["controls"].get("thermocouple_sheath_mm", tc["bom_sheath_mm"]))
    lim_tc = tc["sheath_limits_C"][sheath]
    chk["thermocouple"] = dict(criterion=f"suggested upper limit >= {g['T_set']:.0f} C",
                               sheath_mm=sheath, limit_C=lim_tc, verdict=verdict(lim_tc >= g["T_set"]))
    # 11. tube rating and axial gradient
    chk["tube_rating"] = dict(criterion=f"max use >= {g['T_set']:.0f} C", result=inp["alumina_tube"]["max_use_C"],
                              verdict=verdict(inp["alumina_tube"]["max_use_C"] >= g["T_set"]))
    r_m, t_w = (g["r_b"] + g["r_t"]) / 2, g["r_t"] - g["r_b"]
    lb = math.sqrt(r_m * t_w) / 1.285 * 1000          # shell bending length 1/beta (mm), nu = 0.22
    chk["tube_gradient"] = dict(criterion="datasheet: 'changing gradually' (no number); compared with v0.2",
                                max_K_per_mm=r2["tube_max_gradient_K_per_mm"], bending_length_mm=lb,
                                drop_over_bending_length_K=r2["tube_max_gradient_K_per_mm"] * lb, verdict="COMPARE")
    return res, g


def sensitivity(p, inp):
    """One-at-a-time changes to uncertain inputs (route 1, and route 2 heater mode on the coarse mesh)."""
    out = {}
    cases = {
        "base": {},
        "board k x1.3 (joints, aging)": {"kb_scale": 1.3},
        "hot face / setpoint +50 K": {"Th_add": 50},
        "ambient 35 C": {"Ta": 35},
        "tube emissivity 0.4": {"inp": ("alumina_tube", "emissivity", 0.4)},
        "tube emissivity 0.8": {"inp": ("alumina_tube", "emissivity", 0.8)},
        "flange emissivity 0.2": {"inp": ("flange", "emissivity", 0.2)},
        "flange emissivity 0.7": {"inp": ("flange", "emissivity", 0.7)},
        "flange area x0.5": {"inp": ("flange", "outside_area_m2_per_mm_tube_od", 0.00028)},
        "flange area x2": {"inp": ("flange", "outside_area_m2_per_mm_tube_od", 0.00112)},
        "former k 1.0": {"inp": ("former", "k_W_mK", 1.0)},
        "former k 4.0": {"inp": ("former", "k_W_mK", 4.0)},
    }
    for label, cs in cases.items():
        ii = copy.deepcopy(inp)
        if "inp" in cs:
            a, b, v = cs["inp"]
            ii[a][b] = v
        g = geometry(p, ii)
        Ta = cs.get("Ta", ii["ambient_C"])
        Th = g["T_set"] + ii["hot_face_offset_K"] + cs.get("Th_add", 0)
        kbs = cs.get("kb_scale", 1.0)
        r1 = route1(g, ii, Th, Ta, kb_scale=kbs)
        r2 = route2(g, ii, Th, Ta, kb_scale=kbs, dw=r1.get("double_wall"), mode="heater")
        out[label] = dict(loss_route1_W=r1["Q_total"], loss_route2_W=r2["Q_total"],
                          skin_route1_C=r1["skin_C"],
                          **({"inner_shell_route2_C": r2["skin_max_C"]} if g["double_wall"] else {"skin_route2_C": r2["skin_max_C"]}),
                          flange_route1_C=[r1["flange_C_low"], r1["flange_C_high"]], flange_route2_C=r2["flange_C"],
                          winding_max_C=r2["winding_max_C"])
    return out


def double_wall_sweep(p, inp):
    """Outer skin of a fan-ventilated double wall against fan flow and inner-shell finish (route 1 only)."""
    out = []
    for eps_i in (0.15, 0.9):
        for flow in (5, 10, 20):
            for Ta in (25, 35):
                ii = copy.deepcopy(inp)
                ii["double_wall_model"]["fan_flow_L_s"] = flow
                pp = copy.deepcopy(p)
                pp["shell"]["inner_shell_outer_emissivity"] = eps_i
                g = geometry(pp, ii)
                r1 = route1(g, ii, g["T_set"], Ta)
                dw = r1["double_wall"]
                out.append(dict(inner_shell_emissivity=eps_i, fan_L_s=flow, ambient_C=Ta, skin_C=dw["T_outer"],
                                inner_shell_C=dw["T_inner"], air_rise_K=dw["air_rise"], solved=dw["ok"]))
    return out


# ----------------------------------------------------------------------------- figures
def figures(cases, inp, extra):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    FIG.mkdir(exist_ok=True)
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
    ink, muted = "#222222", "#777777"
    blue, orange, green, red, gray = "#2b6cb0", "#c05621", "#2f855a", "#c53030", "#8a8a8a"

    # 1. heat balance --------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7.4, 5.4), dpi=150)
    for key, col, lab in (("v0.3", red, "v0.3 as drawn"), ("fix_slim", blue, "option A (50 mm board, fixed)"),
                          ("fix_thick", green, "option B (100 mm board, fixed)")):
        cv, pts = extra["loss_curves"][key], extra["loss_points"][key]
        ax.plot(cv["T"], cv["Q"], color=col, lw=1.8, label=f"loss, {lab}: route 1")
        ax.plot(pts["T"], pts["Q"], "o", color=col, ms=4.5, mfc="white", mew=1.3, label=f"loss, {lab}: route 2 (2D)")
    el3, elf = cases["v0.3"]["electrical"], cases["fix_slim"]["electrical"]
    lines = [(el3["P_hot_nom_W"], red, f"v0.3 heater, 25 m of 1.0 mm wire at 120 V: {el3['P_hot_nom_W']:.0f} W"),
             (elf["P_hot_nom_W"], blue, f"16 m of 1.6 mm wire at 120 V: {elf['P_hot_nom_W']:.0f} W"),
             (elf["P_hot_low_W"], blue, f"same wire at 108 V (low line): {elf['P_hot_low_W']:.0f} W"),
             (elf["max_heater_W_on_circuit"], gray, f"most a 15 A, 120 V circuit can feed (12 A at 126 V): "
                                                     f"{elf['max_heater_W_on_circuit']:.0f} W")]
    for i, (y, col, txt) in enumerate(lines):
        ax.axhline(y, color=col, ls="--", lw=0.9)
        ax.text(*((640, y - 45) if i == 0 else (160, y + 14)), txt, color=col, fontsize=7.5)
    ax.axvline(1100, color=muted, lw=0.8)
    ax.text(1108, 60, "1100 C", color=muted, rotation=90, va="bottom")
    pm = cases["v0.3"]["checks"]["power_margin"]
    if pm.get("stall_C_route2"):
        ax.annotate(f"v0.3 stops heating at {pm['stall_C_route1']:.0f}-{pm['stall_C_route2']:.0f} C",
                    xy=(pm["stall_C_route2"], el3["P_hot_nom_W"]), xytext=(170, 25),
                    arrowprops=dict(arrowstyle="->", color=red), color=red, fontsize=8)
    ax.set_xlim(150, 1300)
    ax.set_ylim(0, 1700)
    ax.set_xlabel("hot-zone temperature (C)")
    ax.set_ylabel("power (W)")
    ax.set_title("Heater power against heat loss. Design estimates; nothing built or measured",
                 loc="left", fontsize=9.5)
    ax.legend(fontsize=7, frameon=False, loc="upper center", ncol=2, bbox_to_anchor=(0.5, -0.13))
    fig.tight_layout()
    fig.savefig(FIG / "heat_balance.png")
    plt.close(fig)

    # 2. tube temperature, center to flange, and the uniform zone --------------------------------
    fig, (axl, axr) = plt.subplots(1, 2, figsize=(9.6, 4.2), dpi=150, gridspec_kw=dict(width_ratios=[1, 1.7]))
    series = (("v0.2", gray, "v0.2: 50 mm tube, 75 mm plugs, water-cooled collars"),
              ("v0.3", red, "v0.3 as drawn: no collars, no shields"),
              ("v0.3_shields", orange, "v0.3 + radiation shields in the bore"),
              ("fix_slim", blue, "option A: shields + collars"))
    for key, col, lab in series:
        r2 = cases[key]["route2"]
        z = np.array(r2["tube_z_mm"]) + cases[key]["geometry"]["H"] * 1000
        T = np.array(r2["tube_T"])
        axr.plot(z, T, color=col, lw=1.6, label=lab)
        if not cases[key]["geometry"]["water_cooled"]:
            axr.plot([z[-1] + 2], [r2["flange_C"]], "s", color=col, ms=6)
        m = z <= 80
        axl.plot(z[m], T[m] - T[0], color=col, lw=1.6)
    axr.axhline(200, color=ink, lw=1, ls="--")
    axr.text(155, 215, "Viton O-ring limit, 200 C", color=ink, fontsize=8)
    axr.axvspan(150, 200, color="#e8edf3", zorder=0)
    axr.text(175, 1130, "v0.3\nend plug", ha="center", va="top", color=muted, fontsize=7.5)
    axr.text(300, 1130, "flange", ha="right", va="top", color=muted, fontsize=7.5)
    axr.axvline(150, color=muted, lw=0.6)
    axr.text(75, 1130, "heated zone", ha="center", va="top", color=muted, fontsize=7.5)
    axr.set_xlim(0, 305)
    axr.set_ylim(0, 1150)
    axr.set_xlabel("distance from the furnace center along the tube (mm)")
    axr.set_ylabel("tube wall temperature (C)")
    axr.legend(fontsize=7, frameon=False, loc="center left", bbox_to_anchor=(0.0, 0.42))
    axr.set_title("Tube at 1100 C (squares: flange, no water cooling)", loc="left", fontsize=9)
    axl.axhspan(-5, 5, color="#e8edf3", zorder=0)
    axl.axvline(25.4, color=ink, lw=0.9, ls=":")
    axl.text(26.5, -27, "edge of a\n2-inch wafer", fontsize=7.5, color=ink)
    axl.text(2, 1.2, "within 5 K", fontsize=7.5, color=muted)
    axl.set_xlim(0, 80)
    axl.set_ylim(-40, 3)
    axl.set_xlabel("distance from center (mm)")
    axl.set_ylabel("tube wall minus center (K)")
    axl.set_title("Uniform zone, empty tube", loc="left", fontsize=9)
    fig.suptitle("2D model, heater adjusted to hold the center thermocouple at 1100 C. Estimates, not measured",
                 x=0.01, ha="left", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(FIG / "tube_temperature.png")
    plt.close(fig)

    # 3. single-wall skin against board thickness ------------------------------------------------
    fig, ax = plt.subplots(figsize=(7.4, 4.1), dpi=150)
    sk = extra["skin_curve"]
    ax.plot(sk["t_mm"], sk["skin_C"], color=red, lw=1.8, label="single painted steel wall, route 1 (1D)")
    ax.axhline(inp["criteria"]["skin_max_C"], color=ink, lw=1, ls="--")
    ax.text(27, inp["criteria"]["skin_max_C"] + 3, "60 C touch limit", color=ink)
    v3 = cases["v0.3"]["checks"]["skin"]
    ax.plot([50], [v3["route2_C"]], "o", color=red, ms=6, mfc="white", mew=1.3, label="v0.3, route 2 (2D, hottest point)")
    ax.annotate(f"v0.3: {v3['route1_C']:.0f}-{v3['route2_C']:.0f} C", xy=(50, v3["route2_C"]),
                xytext=(60, v3["route2_C"] + 10), color=red)
    for key, col, lab, dx, dy in (("fix_slim", blue, "A", -22, -32), ("fix_thick", green, "B", 30, -30)):
        s = cases[key]["checks"]["skin"]["route1_C"]
        t = cases[key]["geometry"]["t_ins"] * 1000
        ax.plot([t], [s], "D", color=col, ms=6)
        ax.annotate(f"option {lab}: fan-cooled double wall,\n{cases[key]['geometry']['body_od_mm']:.0f} mm OD: "
                    f"{s:.0f} C (rough)", xy=(t, s), xytext=(t + dx, s + dy), color=col, fontsize=7.5,
                    arrowprops=dict(arrowstyle="-", color=col, lw=0.6))
    if sk.get("t_needed_mm"):
        ax.axvline(sk["t_needed_mm"], color=muted, lw=0.8)
        ax.text(sk["t_needed_mm"] + 3, 118, f"single wall needs about\n{sk['t_needed_mm']:.0f} mm of board "
                f"for 60 C\n({sk['od_needed_mm']:.0f} mm OD)", color=muted, fontsize=7.5)
    ax.set_xlim(25, 230)
    ax.set_ylim(0, 200)
    ax.set_xlabel("fiber board thickness around the 100 mm former (mm)")
    ax.set_ylabel("outer skin at 1100 C in a 25 C room (C)")
    ax.set_title("Outer skin temperature. Design estimates; nothing built or measured", loc="left", fontsize=9.5)
    ax.legend(fontsize=7.5, frameon=False, loc="upper right")
    fig.tight_layout()
    fig.savefig(FIG / "skin_vs_insulation.png")
    plt.close(fig)


# ----------------------------------------------------------------------------- main
def main():
    inp_path, var_path = HERE / "check_inputs.yaml", HERE / "variants.yaml"
    inp, variants = load(inp_path), load(var_path)
    RES.mkdir(exist_ok=True)
    stamp_common = dict(inputs_sha=sha(inp_path), variants_sha=sha(var_path), script_sha=sha(__file__))
    designs = {}
    for v in ("0.2", "0.3"):
        path = ROOT / "furnace" / f"furnace_params_v{v}.yaml"
        designs[f"v{v}"] = (load(path), dict(params=path.name, params_sha=sha(path), **stamp_common))
    base3 = designs["v0.3"]
    for name, spec in variants.items():
        designs[name] = (deep_update(copy.deepcopy(base3[0]), spec["overrides"]),
                         dict(params=base3[1]["params"] + " + variants.yaml:" + name,
                              params_sha=base3[1]["params_sha"], note=spec["note"], **stamp_common))

    fine = "--quick" not in sys.argv
    cases = {}
    for name, (p, src) in designs.items():
        res, g = run_case(name, p, inp, src, fine=fine)
        cases[name] = res
        (RES / f"{name}.json").write_text(json.dumps(res, indent=1, default=float))
        ck, L = res["checks"], res["losses_W"]
        print(f"[{name}] loss W: r1 {L['route1']:.0f} (direct-bore {L['route1_direct_bore']:.0f}), "
              f"2D fixed {L['route2_fixed']:.0f}, 2D heater {L['route2_heater']:.0f} (coarse {L['route2_heater_coarse']:.0f}); "
              f"heater {res['electrical']['P_hot_nom_W']:.0f} W; skin {ck['skin']['route1_C']:.0f}/{ck['skin']['route2_C']:.0f} C",
              flush=True)

    extra = {"loss_curves": {}, "loss_points": {}}
    Ta = inp["ambient_C"]
    for key in ("v0.3", "fix_slim", "fix_thick"):
        g = geometry(designs[key][0], inp)
        T = np.arange(150, 1301, 25)
        extra["loss_curves"][key] = dict(T=T.tolist(), Q=[route1(g, inp, t, Ta)["Q_total"] for t in T])
        Tp = [400, 600, 800, 1000, 1100, 1200]
        extra["loss_points"][key] = dict(T=Tp, Q=[route2(g, inp, t, Ta, dw=route1(g, inp, t, Ta).get("double_wall"),
                                                         mode="heater")["Q_total"] for t in Tp])
    g3 = geometry(designs["v0.3"][0], inp)
    t_mm = np.arange(25, 231, 5)
    sk = r1_skin_vs_thickness(g3, inp, g3["T_set"], Ta, t_mm)
    extra["skin_curve"] = dict(t_mm=t_mm.tolist(), skin_C=sk)
    if min(sk) < inp["criteria"]["skin_max_C"]:
        tn = float(np.interp(-inp["criteria"]["skin_max_C"], -np.array(sk), t_mm))
        extra["skin_curve"]["t_needed_mm"] = tn
        extra["skin_curve"]["od_needed_mm"] = 2 * (g3["r_f"] * 1000 + tn + 1.2)
    extra["sensitivity_v0.3"] = sensitivity(designs["v0.3"][0], inp)
    extra["sensitivity_v0.3_shields"] = sensitivity(designs["v0.3_shields"][0], inp)
    sweep = []
    for key in ("v0.3_shields", "fix_slim"):
        for off in (0, 25, 50, 75, 100):
            pp = copy.deepcopy(designs[key][0])
            pp["tube"]["shield_offset_mm"] = off
            g = geometry(pp, inp)
            r1 = route1(g, inp, g["T_set"], Ta)
            r2 = route2(g, inp, g["T_set"], Ta, dw=r1.get("double_wall"), mode="heater")
            sweep.append(dict(case=key, shield_offset_mm=off, loss_W=r2["Q_total"], flange_C=r2["flange_C"],
                              collar_W_each=r2["flows_one_end"]["flange_out"],
                              max_gradient_K_per_mm=r2["tube_max_gradient_K_per_mm"],
                              tube_at_plug_face_C=r2["tube_at_plug_face_C"],
                              uniform_zone_5K_mm=r2["uniform_zone_5K_mm"], uniform_zone_10K_mm=r2["uniform_zone_10K_mm"]))
            print("shield sweep", sweep[-1], flush=True)
    extra["shield_position_sweep"] = sweep
    extra["sensitivity_fix_slim"] = sensitivity(designs["fix_slim"][0], inp)
    extra["double_wall_sweep_fix_slim"] = double_wall_sweep(designs["fix_slim"][0], inp)
    extra["stamp"] = stamp_common
    (RES / "extra.json").write_text(json.dumps(extra, indent=1, default=float))
    figures(cases, inp, extra)

    verdicts = {name: {k: v.get("verdict") for k, v in res["checks"].items()} for name, res in cases.items()}
    (RES / "verdicts.json").write_text(json.dumps(verdicts, indent=1))
    print(json.dumps(verdicts, indent=1))


if __name__ == "__main__":
    main()
