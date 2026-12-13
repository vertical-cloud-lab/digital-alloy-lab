"""FT-1's argon recirculating loop, sized (issue 426, step 2).

FT-1 runs its cross-flow once-through from the cylinder: about 15 std m3 a three-bar (T3) build at 86 L/min
(fast_track.py argon_t3()), and more at the gas Pareto study's 100-110 L/min (PR 397). Commercial machines purge, then
recirculate through a filter and add a few L/min of make-up. This script sizes that loop for FT-1's T3 and Ø40 beds:

    box -> collector -> settling trap -> HEPA (two isolation valves) -> tee: vent check valve to the hood
        -> cooler (a coil of 3/4 in. tube under a fan) -> sealed blower -> check valve -> dryer (3A molecular sieve)
        -> guard filter -> 3/4 in. line -> nozzle -> box
    make-up: a fixed argon bleed into the blower's inlet (needle valve), plus the purge flow (G1b) on O2

and answers:
1. the pressure each element drops at the T3's 100-120 L/min and the Ø40's 43-47 L/min, what the blower has to
   deliver, and where the box and the blower's inlet sit against the room (the vent after the HEPA sets them);
2. the cooler: the gas leaves the collector at 63 °C (97 °C with bare joints; analysis/out/fea/thermal_t3.md);
3. the make-up flow that holds 10-500 ppm O2 against the box's leaks (analysis/cfd/o2_budget.py), with and without
   the blower's own in-leak, and the water that builds up instead of being flushed out, which the dryer takes out
   (added after Edison's review, desktop-lpbf/edison/ft-argon-loop-review/);
4. the argon a build uses with the loop, against once-through;
5. what fails safe: the blower stopping, a hose coming off, a blocked line, a failed valve.

    /tmp/venv/bin/python desktop-lpbf/fast-track/analysis/argon/loop.py     # < 5 s; writes analysis/out/argon/loop.*

Every input is a named constant with its source or the word "estimate". Nothing here is measured.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FT = HERE.parents[1]                                   # desktop-lpbf/fast-track
sys.path[:0] = [str(FT), str(FT / "analysis" / "cfd")]
import fast_track as ft                                # noqa: E402  (the exhaust model, the purge, the std factor)
import o2_budget as ob                                 # noqa: E402  (the box's leaks and permeation)

OUT = FT / "analysis" / "out" / "argon"

# --------------------------------------------------------------------------------------------------
# Flows: the gas Pareto study's recipes (PR 397, desktop-lpbf/pareto/gas-cfd/README.md): the T3's 128 x 5 slot at
# 100 L/min and 10 % over (110), the Ø40's 55 x 5 slot at 43 and 47.3 L/min. 120 L/min is the blower's margin.
# --------------------------------------------------------------------------------------------------
FLOWS = {"T3": (100.0, 110.0, 120.0), "D40": (43.0, 47.3)}
RUN = {"T3": 110.0, "D40": 47.3}                       # what PR 397 says to run (10 % over the design flow)
# The nozzle's own drop (plenum, distributor, perforated face, cloth, exit) over the box: PR 397's options.csv
# supply_pressure_kPa for the laser-cut stacks (GAS-T3-OPT-PERF-LASER(-110), GAS-D40-OPT-OSHCUT(-47)), which carry a
# 1.5 kPa "feed and plenum" estimate. Their feed has to be 1/2 in. or larger: the T3 nozzle's present Ø7 feed would
# add about 5 kPa at 110 L/min (see feed_d7()).
NOZZLE_KPA = {("T3", 100.0): 1.68, ("T3", 110.0): 1.71, ("D40", 43.0): 1.68, ("D40", 47.3): 1.71}

# The return side: FT-1T3's exhaust as fast_track.py models it, with its 'bigger bores' (EXH_BIG: Ø10.9 branches,
# Ø16.6 main, Ø25.4 from the bulkhead to the HEPA, a housing with 3/4 NPT ports). The check valve and the exit into
# the hood leave the loop's path: the vent takes only the make-up's excess.
EXH_LOOP = dict(exh=ft.EXH_BIG, check=(10.0, 0.0), check_name="(not in the loop's path)")
HEPA_ELEMENTS = (1, 2)                                 # one 9179K14 element, or two housings in parallel
TRAP_K = 1.5                                           # settling pot in the 1 in. line: expansion in 1.0 + contraction out 0.5
                                                       # (Idelchik 4-1, 3-7), on the tube's velocity
D_LOOP = 16.6                                          # mm, 3/4 in. x 0.049 in. tube (fast_track.EXH_BIG_TEXT, Speedy Metals)
COOLER = dict(L_m=1.5, bends=4, d_mm=25.4, d_out_mm=31.75, fan_v_m_s=3.0)   # 1.5 m of 1-1/4 in. x 0.065 in. tube (the
                                                       # return line's 1 in. bore) coiled under a 120 mm fan (ebm-papst
                                                       # 4414 F class, as E7); air speed over the coil: estimate
SUPPLY = dict(L_m=1.5, bends=3, k_bulkhead=0.5)        # blower to the box's bulkhead and on to the nozzle's feed: estimate
CHECK_SUPPLY = (10.0, 2.0)                             # Cv, cracking mbar: a 3/4 in. light-spring or swing check (~0.03
                                                       # psi), as fast_track's 'low-crack check valve' (not chosen)
VENT_CRACK_MBAR = (2.0, 5.0, 7.0)                      # the vent after the HEPA: the same low-crack valve (~0.03 psi), a
                                                       # 0.07 psi spring, or the CB75 (G3b, 6.9 mbar, "0.1 psi") that
                                                       # FT-1T3 already has on its exhaust
DESIGN = dict(bed="T3", q=110.0, hepas=2, vent=5.0)    # the design point: PR 397's run flow, two HEPA housings in parallel
BOX_MAX_LASING_MBAR = ft.RELIEF_MAX_MBAR - ft.RELIEF_MARGIN_MBAR   # 18 mbar: the box's ceiling under the relief
LOOP_EXTRA_L = dict(tubes=3.5 * math.pi / 4 * 2.54 ** 2 * 0.1, hepa=0.6, trap=0.5, cooler=0.45, blower=0.3)  # L, estimate

# Gas properties (fast_track's argon at 25 C, ~1020 mbar, which over-states Provo's density by about a fifth, so every
# turbulent drop below is an upper estimate), and for heat transfer
RHO, MU = ft.RHO_AR, ft.MU_AR
RHO_PROVO = (ft.P_PROVO_KPA + 1.0) * 1000 * 0.039948 / (8.314 * 298.15)   # 1.40 kg/m3
CP_AR, K_AR, PR_AR = 520.0, 0.0177, 0.67               # J/kg K, W/m K: argon near 25-60 C (NIST webbook values)
K_AIR, NU_AIR, PR_AIR = 0.0262, 1.6e-5, 0.71           # room air
T_ROOM = 25.0
T_COLLECTOR = (63.0, 97.0)                             # gas out of the collector's ports: MK-27 as drawn / bare joints
                                                       # (analysis/out/fea/thermal_t3.md), at 86 L/min
H_LINE_OUT = 7.0                                       # W/m2 K, still air outside a bare tube at 40-60 C (estimate)
RETURN_LINE = dict(L_m=1.5 + 0.5, d_out_mm=28.6)       # 1 in. line bulkhead -> trap -> HEPA, + the housing (estimate)
BLOWER_EFF = (0.15, 0.40)                              # small blower, fluid to electrical: estimate (side-channel 0.2-0.4,
                                                       # a small centrifugal 0.15-0.3)

# --------------------------------------------------------------------------------------------------
# O2 and water. Sources from o2_budget.py (the box at +5 mbar), plus the blower's own in-leak and the loop's joints.
# --------------------------------------------------------------------------------------------------
X_AIR = ob.X_AIR
AR_O2, AR_H2O = ob.ARGON["5.0"]["O2"], ob.ARGON["5.0"]["H2O"]   # ppm: argon 5.0, supplier maxima
MBAR_L_S_TO_ML_MIN = 1e-3 / 1.01325 * 1000 * 60        # 1 mbar L/s = 59.2 std mL/min
TARGETS_PPM = (10, 20, 50, 100, 500)
LOOP_ORINGS = 12                                       # KF-25 class O-ring joints on the loop: trap, HEPA (2), valves (2),
                                                       # cooler (2), blower can (3), check valve (2); estimate
# Blower classes: helium leak rate at 1 bar across (a spec value; the loop puts only a few mbar across it, so the
# viscous air in-leak is about (dp / 1 bar) of this, and nothing at all if the blower sits above the room's pressure)
BLOWER_LEAK = {
    "hermetic (canned, magnetic drive, or a blower sealed in a can)": 1e-6,
    "gas-tight side-channel (helium leak rate 1e-3 mbar L/s)": 1e-3,
    "'sealed' (1e-1 mbar L/s)": 1e-1,
}
SHAFT_GAP = dict(circ_m=0.05, h_um=(20.0, 100.0), L_mm=3.0)   # an unsealed shaft: a labyrinth or a worn lip as a slit
                                                       # around a Ø16 shaft (estimate)
# Water: sources other than the argon, mL/min of vapor at 25 C (estimates unless marked)
POWDER_G, POWDER_PPM_MASS = 150.0, (50.0, 150.0, 300.0)   # 150 g in the box (vacuum-and-purge.md); dried / as received /
                                                       # humid (Lubkowitz et al. 2024 via Edison: new AlSi10Mg ~150 ppm)
H2O_OTHER_ML_MIN = dict(gasket=(0.0109, 0.0545),       # silicone gasket at 50 % RH, dense / sponge x5 (o2_budget)
                        walls_and_hepa=(0.005, 0.05))  # unbaked steel after a door opening, and the polyester and
                                                       # fibreglass 9179K14 (vacuum-and-purge.md: not a water source)
H2O_REF_PPM = 5.0                                      # Al LPBF has been run at <= 5 ppm H2O (Cauwenbergh et al. 2019;
                                                       # US20230356330A1: 0.1-5 ppm), via Edison's review of this loop
                                                       # (desktop-lpbf/edison/ft-argon-loop-review/answer.md §2)
# The dryer that review asks for: a column of 3A molecular sieve (it takes water; argon and O2 are too big for its
# pores) on the blower's outlet, after the check valve, then a guard filter so no sieve dust reaches the bed. On the
# pressure side, so its drop adds to the blower's lift and leaves the box's and the blower inlet's pressures as they
# are. Sizes and capacities are estimates; the outlet is the review's glovebox numbers (Pack 1969: under 0.1 ppm at
# best, 1-2 ppm in service).
DRYER_COLUMNS = {"DN100 (4 in.), 300 mm bed": (97.0, 300.0), "DN160 (6 in.), 200 mm bed": (150.0, 200.0)}  # bore, bed mm
DRYER_PICK = "DN160 (6 in.), 200 mm bed"
SIEVE = dict(bead_mm=(2.0, 3.2), void=0.38, bulk_kg_L=0.70, work_cap=0.05)   # 8x12 / 4x8 mesh beads; random packing;
                                                       # bulk density and a working capacity of 5 % by mass (3A holds
                                                       # 10-20 % at these water pressures at 25 C): estimates
DRYER_OUT_PPM = (0.1, 1.0, 2.0)
GUARD_KPA = (0.2, 0.5)                                 # the guard filter's drop at 110-120 L/min (estimate)
ROOM_AIR = dict(rh=0.5, t_C=22.0)                      # the air the purge displaces (estimate)
DRYER_END_MM = 60.0                                    # free bore past the bed's two screens, together (estimate)
BEAD_PORE = 0.3                                        # the beads' own macropores, a share of their volume (estimate)


def dryer_gas_L(name=DRYER_PICK):
    """Gas the column holds: the voids between the beads, the beads' macropores, and the free ends."""
    bore, bed = DRYER_COLUMNS[name]
    v_bed = math.pi / 4 * (bore / 100) ** 2 * bed / 100               # L
    return v_bed * (SIEVE["void"] + (1 - SIEVE["void"]) * BEAD_PORE) + math.pi / 4 * (bore / 100) ** 2 * DRYER_END_MM / 100


LOOP_EXTRA_L["dryer"] = round(dryer_gas_L(), 2)          # the dryer is part of the loop from here on (issue 426, Edison)


# --------------------------------------------------------------------------------------------------
def _area(d_mm):
    return math.pi / 4 * (d_mm / 1000) ** 2


def _tube(q_lpm, d_mm, L_m, k_sum=0.0, rho=RHO):
    """Friction and fittings in a tube (Pa): Darcy-Weisbach, Haaland (fast_track._fd), velocity heads k_sum."""
    v = q_lpm / 60000 / _area(d_mm)
    re = rho * v * d_mm / 1000 / MU
    return (ft._fd(re) * L_m / (d_mm / 1000) + k_sum) * 0.5 * rho * v * v, v, re


def return_side(q, n_hepa=1):
    """Box to the HEPA's outlet: fast_track's exhaust rows with EXH_BIG, less the check valve and the hood (Pa), the
    HEPA element split over n_hepa housings in parallel (the housing's port losses too)."""
    rows = ft.exhaust_budget(EXH_LOOP, q)
    keep = []
    for r in rows:
        if r["element"].startswith("check valve") or r["element"].startswith("exit into the hood"):
            continue
        r = dict(r)
        if r["element"].startswith("HEPA"):
            r["dp_Pa"] = r["dp_Pa"] / n_hepa ** (2 if "ports" in r["element"] else 1)
            if n_hepa > 1:
                r["basis"] += f"; split over {n_hepa} housings in parallel"
        keep.append(r)
    return keep


def budget(bed, q, n_hepa=1, hepa_loaded=False):
    """Every element of the loop at q L/min (in the box), Pa, in flow order from the box round to the box."""
    rows = [dict(r, side="return") for r in return_side(q, n_hepa)]
    if hepa_loaded:
        for r in rows:
            if r["element"].startswith("HEPA element"):
                r["dp_Pa"] *= ft.HEPA_LOADED
                r["element"] += f" (loaded, x{ft.HEPA_LOADED:g})"
    dp_trap, v1, _ = _tube(q, 25.4, 0.0, TRAP_K)
    rows.insert(len(rows) - 2, dict(element="settling trap", dp_Pa=round(dp_trap, 1), side="return",
                                    basis=f"a pot in the 1 in. line, {v1:.1f} m/s: K {TRAP_K} (Idelchik 4-1, 3-7)"))
    rows.append(dict(element="tee to the vent", dp_Pa=0.0, side="vent point",
                     basis="the vent's check valve to the hood sets the pressure here"))
    dp_c, vc, rec = _tube(q, COOLER["d_mm"], COOLER["L_m"], COOLER["bends"] * 0.4)
    rows.append(dict(element="cooler", dp_Pa=round(dp_c, 1), side="cooler",
                     basis=f"{COOLER['L_m']:g} m of 1 in. bore tube (Ø{COOLER['d_mm']:g}), {vc:.1f} m/s, Re {rec:,.0f}, "
                           f"{COOLER['bends']} bends K 0.4 (Crane)"))
    rows.append(dict(element="blower", dp_Pa=None, side="blower", basis="(the rise: the sum of the rest)"))
    cv, crack = CHECK_SUPPLY
    slpm = q * ft.t3_std_factor()
    dp_cv = ft._cv_drop(cv, (ft.P_PROVO_KPA + 2.0) / 100, slpm) * 1e5
    rows.append(dict(element="check valve after the blower", dp_Pa=round(crack * 100 + dp_cv, 1), side="supply",
                     basis=f"{crack:g} mbar cracking + Cv {cv:g} at {slpm:.0f} std L/min (Swagelok MS-06-84)"))
    dp_s, vs, res = _tube(q, D_LOOP, SUPPLY["L_m"], SUPPLY["bends"] * 0.4 + SUPPLY["k_bulkhead"])
    rows.append(dict(element="supply line to the nozzle", dp_Pa=round(dp_s, 1), side="supply",
                     basis=f"{SUPPLY['L_m']:g} m of 3/4 in. tube, {vs:.1f} m/s, Re {res:,.0f}; {SUPPLY['bends']} bends, "
                           "a bulkhead union (K 0.5, estimate)"))
    nk = NOZZLE_KPA.get((bed, q))
    if nk is None:                                       # 120 L/min: scale the 110 L/min figure (turbulent, q^2)
        q0 = max(k[1] for k in NOZZLE_KPA if k[0] == bed)
        nk = NOZZLE_KPA[(bed, q0)] * (q / q0) ** 2
        why = f"PR 397's {NOZZLE_KPA[(bed, q0)]} kPa at {q0:g} L/min, scaled by flow squared"
    else:
        why = "PR 397 options.csv supply_pressure_kPa (laser-cut stack, perforated face + cloth + 1.5 kPa feed and plenum)"
    rows.append(dict(element="nozzle (feed, plenum, face, exit)", dp_Pa=round(nk * 1000, 1), side="supply", basis=why))
    rise = sum(r["dp_Pa"] for r in rows if r["dp_Pa"] is not None)
    for r in rows:
        if r["element"] == "blower":
            r["dp_Pa"] = round(rise, 1)
    return rows


def pressures(rows, vent_crack_mbar):
    """Gauge pressures (mbar over the room) round the loop, with the vent's tee at vent_crack_mbar (the vent passes
    only the make-up's excess, a few L/min, so its own flow drop is left out)."""
    i_tee = next(i for i, r in enumerate(rows) if r["element"] == "tee to the vent")
    ret = sum(r["dp_Pa"] for r in rows[:i_tee]) / 100
    box = vent_crack_mbar + ret
    p = dict(box=box, hepa_out=vent_crack_mbar)
    cool = next(r["dp_Pa"] for r in rows if r["element"] == "cooler") / 100
    p["blower_in"] = vent_crack_mbar - cool
    p["blower_out"] = p["blower_in"] + next(r["dp_Pa"] for r in rows if r["element"] == "blower") / 100
    p["return_drop"] = ret
    return {k: round(v, 2) for k, v in p.items()}


def feed_d7(q):
    """The T3 nozzle's present feed (0.3 m of the Ø7 bore inside the box, two bends, the exit into the plenum) at q."""
    dp, v, re = _tube(q, ft.FEED_ID_MM, 0.3, 2 * 0.4 + 1.0)
    return dict(dp_kPa=round(dp / 1000, 1), v=round(v, 1), Re=round(re))


# --------------------------------------------------------------------------------------------------
def coil(q, t_in):
    """Gas out of a G11e coil (1-1/4 in. tube, fan air across it) at q from t_in: Dittus-Boelter inside, Hilpert
    outside (Incropera, 7.4). Returns the outlet temperature, UA and mcp (W/K), and h inside and out."""
    mcp = q / 60000 * RHO_PROVO * CP_AR
    d_i, d_o = COOLER["d_mm"] / 1000, COOLER["d_out_mm"] / 1000
    v = q / 60000 / _area(COOLER["d_mm"])
    re = RHO_PROVO * v * d_i / MU
    nu = 0.023 * re ** 0.8 * PR_AR ** 0.3                                              # cooling: n = 0.3
    h_i = nu * K_AR / d_i
    re_o = COOLER["fan_v_m_s"] * d_o / NU_AIR
    c, mm = (0.683, 0.466) if re_o < 4000 else (0.193, 0.618)
    h_o = c * re_o ** mm * PR_AIR ** (1 / 3) * K_AIR / d_o
    u_i = 1 / (1 / h_i + d_i / (d_o * h_o))
    ua = u_i * math.pi * d_i * COOLER["L_m"]
    return T_ROOM + (t_in - T_ROOM) * math.exp(-ua / mcp), ua, mcp, h_i, h_o


def cooler(q, t_in):
    """Gas temperatures: the bare return line (1 in., still air) from the collector to the HEPA's outlet, then the
    cooler (coil())."""
    m = q / 60000 * RHO_PROVO
    mcp = m * CP_AR
    # return line: outside natural convection limits
    a_line = math.pi * RETURN_LINE["d_out_mm"] / 1000 * RETURN_LINE["L_m"] + 0.06      # + the HEPA housing and the trap
    ntu_line = H_LINE_OUT * a_line / mcp
    t_hepa = T_ROOM + (t_in - T_ROOM) * math.exp(-ntu_line)
    t_out, ua, _, h_i, h_o = coil(q, t_hepa)
    return dict(m_g_s=round(m * 1000, 2), t_hepa=round(t_hepa, 1), t_blower_in=round(t_out, 1),
                heat_line_W=round(mcp * (t_in - t_hepa), 1), heat_cooler_W=round(mcp * (t_hepa - t_out), 1),
                h_in=round(h_i, 1), h_out=round(h_o, 1), UA=round(ua, 2), mcp=round(mcp, 2))


# --------------------------------------------------------------------------------------------------
def shaft_gap_o2(dp_pa, h_um):
    """O2 (mL/min) through an unsealed shaft gap at dp over the room (dp < 0: air drawn in; dp > 0: argon out, O2
    back-diffusing against it, as o2_budget.slit)."""
    w, L = SHAFT_GAP["circ_m"], SHAFT_GAP["L_mm"]
    if dp_pa >= 0:
        q, pe, o2 = ob.slit(h_um, w, dp_pa, L_mm=L)
        return o2 * 6e7, q * 6e7
    h, Lm = h_um * 1e-6, L * 1e-3
    q = w * h ** 3 * -dp_pa / (12 * ob.MU_AR * Lm)
    pe = q / (w * h) * Lm / ob.D_O2
    return X_AIR * q / -math.expm1(-pe) * 6e7, -q * 6e7


def o2_sources():
    b = ob.box_budget()
    g = {(r["h_um"], r["where"], r["dp_mbar"]): r for r in b["gaps"]}
    P = b["permeation_mL_min"]
    base = P["gasket_O2_sponge_x5"] + P["fkm_orings_O2"]
    box = {
        "tight: sponge gasket and FKM permeation": base,
        "1 µm gap along the whole seam, +5 mbar": base + g[(1.0, "whole seam", 5.0)]["O2_in_mL_min"],
        "3 µm gap along the whole seam, +5 mbar (the worst size)": base + g[(3.0, "whole seam", 5.0)]["O2_in_mL_min"],
        "the stage's body, 40 cm3, tau 60 min, at 1 h": base + b["stage_O2_mL_min"]["40cm3_tau60min"]["60min"],
    }
    loop_joints = LOOP_ORINGS * ob.parker(ob.PERM["fkm_O2_F"], 25.0, X_AIR * 1.01325) * 60
    return box, loop_joints, b


def makeup_for(o2_in_ml_min, target_ppm, background_ppm=AR_O2):
    """Make-up (L/min) that holds target_ppm against o2_in_ml_min, well mixed: everything that comes in leaves in the
    vented make-up, so x = x_argon + O2_in / Q."""
    if target_ppm <= background_ppm:
        return math.inf
    return o2_in_ml_min / ((target_ppm - background_ppm) * 1e-6) / 1000


def water(q_mu_lpm, build_h):
    """Mean H2O (ppm) over a build if the powder's water comes off evenly over it, plus the other sources."""
    out = {}
    other = [sum(v[i] for v in H2O_OTHER_ML_MIN.values()) for i in (0, 1)]
    for ppm_m in POWDER_PPM_MASS:
        ml = POWDER_G * ppm_m * 1e-6 / 18.015 * 24.47 * 1000                       # mL of vapor at 25 C, 1 atm
        src = [ml / (build_h * 60) + o for o in other]
        out[ppm_m] = [AR_H2O + s / (q_mu_lpm * 1000) * 1e6 for s in src]
    return out


def h2o_source_ml_min(build_h):
    """{powder ppm by mass: (low, high)} mL/min of water vapor at 25 C from the powder and the other sources."""
    other = [sum(v[i] for v in H2O_OTHER_ML_MIN.values()) for i in (0, 1)]
    out = {}
    for ppm_m in POWDER_PPM_MASS:
        ml = POWDER_G * ppm_m * 1e-6 / 18.015 * 24.47 * 1000
        out[ppm_m] = [ml / (build_h * 60) + o for o in other]
    return out


def h2o_dried(q_bleed, q_dry, x_out_ppm, src_ml_min, full_flow=True):
    """Steady H2O (ppm) in the box with a dryer passing q_dry L/min at x_out_ppm.
    full_flow: the dryer takes the loop's whole flow after the bleed has joined it, so everything the nozzle blows in
    is at x_out and the box holds x_out + S / Qd. Otherwise a side stream in parallel with the bleed, taking the box's
    gas and returning it dried: (S + Qb x_ar + Qd x_out) / (Qb + Qd)."""
    if full_flow:
        return x_out_ppm + src_ml_min / 1000 / q_dry * 1e6
    return (src_ml_min / 1000 + q_bleed * AR_H2O * 1e-6 + q_dry * x_out_ppm * 1e-6) / (q_bleed + q_dry) * 1e6


def ergun_pa(q_lpm, bore_mm, bed_mm, bead_mm, void=SIEVE["void"], rho=RHO, mu=MU):
    """A packed bed's drop (Ergun) and the superficial speed."""
    v = q_lpm / 60000 / _area(bore_mm)
    d = bead_mm / 1000
    per_m = (150 * mu * (1 - void) ** 2 / (void ** 3 * d ** 2) * v + 1.75 * rho * (1 - void) / (void ** 3 * d) * v ** 2)
    return per_m * bed_mm / 1000, v


def purge_water_g(gas_L):
    """Water in the room air the purge displaces from the box and the loop (g): an upper bound on what a dryer
    in the loop takes during the purge."""
    t = ROOM_AIR["t_C"]
    p_sat_kpa = 0.61094 * math.exp(17.625 * t / (t + 243.04))      # Magnus (Alduchov & Eskridge 1996)
    n = ft.P_PROVO_KPA * 1000 * gas_L / 1000 / (8.314 * (t + 273.15))
    return n * ROOM_AIR["rh"] * p_sat_kpa / ft.P_PROVO_KPA * 18.015


def frost_point_C(ppm, p_kpa=ft.P_PROVO_KPA + 1.0):
    """Frost point of ppm(v) water at p (Murphy & Koop 2005 ice line, inverted by bisection)."""
    pw = ppm * 1e-6 * p_kpa * 1000
    lo, hi = -100.0, 0.0
    for _ in range(60):
        mid = (lo + hi) / 2
        t = mid + 273.15
        p_ice = math.exp(9.550426 - 5723.265 / t + 3.53068 * math.log(t) - 0.00728332 * t)
        lo, hi = (mid, hi) if p_ice < pw else (lo, mid)
    return round(hi, 1)


# --------------------------------------------------------------------------------------------------
def argon_per_build(q_mu_lpm, gas_L, build_h, cool_h=ft.COOL_H, boost_share=0.0, boost_lpm=ft.PURGE_LPM):
    """Box m3 a build with the loop: the once-through purge of box + loop to 100 ppm (purge(), its mixing penalty),
    then the make-up through the build and the cool-down: the bleed all the time, and the boost at the purge flow on
    top of it for boost_share of the time, when O2 runs high (as ftctl runs them)."""
    n = math.log(ft.AIR_O2_PPM / 100)
    purge = [n * gas_L * k / 1000 for k in ft.MIXING_PENALTY]
    build = build_h * 60 * (q_mu_lpm + boost_lpm * boost_share) / 1000
    cool = cool_h * 60 * (q_mu_lpm + boost_lpm * boost_share) / 1000
    return dict(purge=purge, build=build, cool=cool, total=[p + build + cool for p in purge])


def once_through_per_build(q_lpm, build_h=ft.T3_BUILD_H, lasing=ft.T3_LASING, dwell_lpm=ft.T3_DWELL_LPM,
                           gas_L=ft.GAS_L):
    """As fast_track.argon_t3(), at another lasing flow: box m3."""
    n = math.log(ft.AIR_O2_PPM / 100)
    purge = [n * gas_L * k / 1000 for k in ft.MIXING_PENALTY]
    t = build_h * 60
    build = t * (lasing * q_lpm + (1 - lasing) * dwell_lpm) / 1000
    cool = ft.COOL_H * 60 * ft.COOL_LPM / 1000
    return dict(purge=purge, build=build, cool=cool, total=[p + build + cool for p in purge])


# --------------------------------------------------------------------------------------------------
FAILURES = [
    ("The blower stops (power, its own thermal cut-out, a fault)",
     "The sheet over the bed stops within a second; the box holds its pressure on the bleed; nothing vents into the room",
     "a differential-pressure switch across the nozzle (LOOP_FLOW_OK) -> GAS_FLOW_LOST: the scan stops at once (in "
     "the purge too: the blower feeds the trace O2 sample, so the purge can't end without it); the window's 55/65 °C "
     "software limits and its 75 °C switches stay the backstop for a fouled window",
     "laser off, blower off, the boost shut and the bleed on, the box static at the vent's pressure"),
    ("A hose comes off on the supply side (blower to nozzle)",
     "The blower blows the loop's gas into the room until it stops: the loop holds about {inv:.0f} L, and the bleed is "
     "2 L/min (once-through sends 110 L/min into the hood all build); the box falls to the room's pressure and air "
     "diffuses in",
     "LOOP_FLOW_OK drops, and BOX_P_OK opens as the box falls under +2 mbar, which also stops the blower in "
     "hardware (it is in the blower relay's coil) -> GAS_FLOW_LOST; O2_HIGH if O2 rises first",
     "as above; the room O2 monitor (S4) and K4 stay as they are"),
    ("A hose comes off on the return side (box to blower)",
     "The blower draws room air into the nozzle: O2 climbs at the box's turnover, {inv:.0f} L at 110 L/min, about "
     "{turn:.0f} s",
     "before the HEPA, the box falls under +2 mbar and BOX_P_OK stops the blower in hardware. Between the HEPA and "
     "the blower, the box stays at about +{ret} mbar (§1's return drop) and the nozzle's flow holds, so neither "
     "switch sees it: the trace O2 cell does (O2_HIGH over 1500 ppm with the blower on after the purge, scanning or "
     "not; ftctl)",
     "laser off and the blower off; the HEPA's two valves closed by hand before anyone opens the loop (its condensate "
     "meets air only through the loose end)"),
    ("The supply is blocked (a valve shut, the nozzle's face clogged)",
     "The blower pulls the box down through the return: a hinged lid can't hold a vacuum, so air comes in at the gasket",
     "a box pressure switch (BOX_P_OK, opens below +2 mbar) in series with the blower's relay, so it stops even if "
     "the software hangs; GAS_FLOW_LOST",
     "blower off by hardware; the bleed refills the box"),
    ("The return is blocked (the HEPA clogs, a valve shut)",
     "The flow over the bed stops; the blower pulls its inlet below the room's pressure and pumps the bleed into the "
     "box, which can no longer vent (the vent is past the blockage): the box rises at the bleed's rate",
     "LOOP_FLOW_OK; a gauge across the HEPA housings (G11m, read by eye) shows the loading: change the element at "
     "twice its clean drop",
     "the relief (E6) passes anything over +20 mbar, as now"),
    ("The make-up valve fails open",
     "Argon at the bleed's needle valve, or at the purge flow if the boost sticks, leaves through the vent's check valve "
     "into the hood",
     "the vent's own flow (a rotameter on it) or the cylinder's pressure",
     "harmless: the box stays at the vent's pressure; the relief takes a blocked vent"),
    ("The make-up valve fails shut, or the cylinder runs out",
     "The box loses pressure slowly to its leaks, and O2 and water climb at the leak rate (hours at a tight box)",
     "O2_HIGH; the cylinder's pressure",
     "as the once-through design today"),
    ("The dryer is spent, or the column is left out",
     "Water climbs over hours toward the 32-117 ppm of a loop without one (§4); nothing unsafe, but AlSi10Mg's "
     "hydrogen porosity can rise",
     "the dew-point transmitter on the sample line: a warning, not an interlock, until A/B builds set the limit",
     "the build goes on; the next one waits for a fresh or baked column"),
    ("The vent sticks shut",
     "The bleed raises the box about 1.4 mbar/s at 2 L/min... (see blocked_rate)",
     "the box gauge (G11m), by eye: FT-1 has no box pressure transmitter, so nothing trips",
     "the passive relief (E6) opens below +20 mbar; it is sized for 120 L/min, far over any bleed"),
]


def blocked_rate(q_lpm, gas_L):
    return ft.P_PROVO_KPA * 10 * (q_lpm / 60) / gas_L


# --------------------------------------------------------------------------------------------------
def md_table(rows, cols):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        out.append("| " + " | ".join(str(r.get(c, "")) for c in cols) + " |")
    return "\n".join(out)


def dryer_section(res, run_c, run_l, spec, top):
    """The dryer: water with it, the side stream it would take instead, the columns, its load, the blower."""
    src = h2o_source_ml_min(ft.T3_BUILD_H)
    rows = []
    for bed in ("T3", "D40"):
        q = RUN[bed]
        for ppm_m, (s_lo, s_hi) in src.items():
            x = [h2o_dried(2.0, q, xo, s) for xo in DRYER_OUT_PPM for s in (s_lo, s_hi)]
            rows.append(dict(bed=bed, dryer_Lpm=q, powder_ppm_by_mass=ppm_m,
                             **{f"H2O_ppm_dryer_out_{xo:g}": f"{h2o_dried(2.0, q, xo, s_lo):.1f}-"
                                                             f"{h2o_dried(2.0, q, xo, s_hi):.1f}" for xo in DRYER_OUT_PPM},
                             frost_point_C=f"{frost_point_C(min(x))} to {frost_point_C(max(x))}"))
    s_worst = max(max(v) for v in src.values()) / 1000                 # L/min of vapor
    s_dry = min(min(v) for v in src.values()) / 1000
    xo = 1.0
    side = [(s + 2.0 * (AR_H2O - H2O_REF_PPM) * 1e-6) / ((H2O_REF_PPM - xo) * 1e-6) for s in (s_dry, s_worst)]
    # (the side stream's flow from h2o_dried(..., full_flow=False) set equal to H2O_REF_PPM)
    cols = []
    for name, (bore, bed_mm) in DRYER_COLUMNS.items():
        kg = math.pi / 4 * (bore / 100) ** 2 * bed_mm / 100 * SIEVE["bulk_kg_L"]
        for bead in SIEVE["bead_mm"]:
            dp110, v110 = ergun_pa(110.0, bore, bed_mm, bead)
            dp120, v120 = ergun_pa(120.0, bore, bed_mm, bead)
            cols.append(dict(column=name, bead_mm=bead, sieve_kg=round(kg, 2), speed_m_s_at_110=round(v110, 3),
                             contact_s_at_110=round(bed_mm / 1000 / v110, 1), dp_Pa_at_110=round(dp110),
                             dp_Pa_at_120=round(dp120), gas_L=round(dryer_gas_L(name), 2)))
    pick = next(c for c in cols if c["column"] == DRYER_PICK and c["bead_mm"] == SIEVE["bead_mm"][0])
    build_g = [s / 24470 * 18.015 * ft.T3_BUILD_H * 60 for s in (min(min(v) for v in src.values()),
                                                                  max(max(v) for v in src.values()))]
    purge_g = purge_water_g(ft.GAS_L + sum(LOOP_EXTRA_L.values()))
    hold_g = pick["sieve_kg"] * SIEVE["work_cap"] * 1000
    builds = (hold_g / (build_g[1] + purge_g), hold_g / build_g[1])
    add = (pick["dp_Pa_at_110"] / 1000 + GUARD_KPA[0], pick["dp_Pa_at_120"] / 1000 + GUARD_KPA[1])
    lift = (run_c["blower_rise_kPa"] + add[0], run_l["blower_rise_kPa"] + add[1])
    spec_dry = round(1.25 * (top + add[1]), 1)
    # the canned blower: its motor's whole input goes into the gas (fluid power / BLOWER_EFF at the dryer's lift), from
    # §2's blower inlet; a second G11e coil after the can is its after-cooler
    q = RUN["T3"]
    heat = (q / 60000 * lift[0] * 1000 / BLOWER_EFF[1], q / 60000 * lift[1] * 1000 / BLOWER_EFF[0])
    t_in = [cooler(q, t)["t_blower_in"] for t in (T_COLLECTOR[0], T_COLLECTOR[-1])]
    mcp = coil(q, T_ROOM)[2]
    t_can = (t_in[0] + heat[0] / mcp, t_in[1] + heat[1] / mcp)
    t_ac = tuple(coil(q, t)[0] for t in t_can)
    dp_ac = _tube(q, COOLER["d_mm"], COOLER["L_m"], COOLER["bends"] * 0.4)[0]
    fp5, fp1 = frost_point_C(H2O_REF_PPM), frost_point_C(1.0)
    res["dryer"] = dict(rows=rows, side_stream_Lpm_for_ref=side, columns=cols, pick=pick, build_water_g=build_g,
                        purge_water_g=purge_g, sieve_holds_g=hold_g, builds_between_regenerations=builds,
                        added_kPa=add, blower_lift_kPa=lift, blower_spec_kPa=spec_dry,
                        frost_point_C={"5 ppm": fp5, "1 ppm": fp1}, guard_kPa=GUARD_KPA, sieve=SIEVE,
                        out_ppm=DRYER_OUT_PPM,
                        canned_blower=dict(heat_W=[round(h, 1) for h in heat], out_C=[round(t, 1) for t in t_can],
                                           after_cooler_C=[round(t, 1) for t in t_ac], after_cooler_Pa=round(dp_ac)))
    once = water(RUN["T3"], ft.T3_BUILD_H)
    return [
        "### The dryer", "",
        "A column of 3A molecular sieve on the blower's outlet, after its check valve, then a guard filter that keeps "
        "sieve dust off the bed. On the pressure side, it leaves §1's box and blower-inlet pressures as they are. "
        "3A's pores take water and turn away argon and O2. Box H2O with the dryer taking the whole loop flow and the "
        f"2 L/min bleed carrying the rest out, for the review's dryer outlets of {DRYER_OUT_PPM[0]:g}, "
        f"{DRYER_OUT_PPM[1]:g} and {DRYER_OUT_PPM[2]:g} ppm (Pack 1969: under 0.1 ppm at best, 1-2 ppm in service):", "",
        md_table(rows, list(rows[0])), "",
        f"Once-through at {RUN['T3']:g} L/min holds {min(once[50.0]):.1f}-{max(once[300.0]):.1f} ppm for the same sources. A "
        f"side stream at a 1 ppm outlet would need {side[0]:.0f}-{side[1]:.0f} L/min to hold {H2O_REF_PPM:g} ppm (dried "
        "powder to humid powder), so the dryer takes the whole flow.", "",
        "Columns (Ergun, argon at fast_track's density, random-packed beads; the gas volume counts the voids, the "
        f"beads' macropores at {BEAD_PORE:.0%} of their volume, and {DRYER_END_MM:g} mm of free bore):", "",
        md_table(cols, list(cols[0])), "",
        f"**The pick: {DRYER_PICK} of 8x12 mesh beads**, {pick['sieve_kg']:g} kg of sieve, "
        f"{pick['contact_s_at_110']:g} s of contact at 110 L/min. It adds {pick['gas_L']:g} L to the loop "
        f"(LOOP_EXTRA_L, so the purge in §5 counts it).",
        f"- Water a build: {build_g[0]:.2f}-{build_g[1]:.2f} g from the powder and the box during the build, and up to "
        f"{purge_g:.2f} g from the room air the purge displaces, if the blower runs through the purge. At a "
        f"{SIEVE['work_cap']:.0%} working capacity the column holds {hold_g:.0f} g: {builds[0]:.0f} builds between "
        f"regenerations with the purge's water, {builds[1]:.0f} without. Regenerate by baking the column at "
        "200-250 °C under a slow argon flow, or pour in fresh beads.",
        f"- The blower: the column and the guard filter ({GUARD_KPA[0]:g}-{GUARD_KPA[1]:g} kPa) add "
        f"{add[0]:.1f}-{add[1]:.1f} kPa, so the lift becomes {lift[0]:.1f}-{lift[1]:.1f} kPa at 110 L/min, and the "
        f"spec (25 % over the loaded case at {spec['flow_Lpm']:g} L/min) {spec_dry:g} kPa instead of "
        f"{spec['rise_kPa']:g}. Both candidates have far more: Becker's two-stage VASF reaches +510 mbar, the "
        "Micronel about 85-90 hPa at 110 L/min in air (blowers.csv SC-C2, SM-S13).",
        "- The gas reaches the column at about 30-50 °C behind the Becker: §2's 29-33 °C at its inlet, plus the rise "
        "its chart shows for air at 0-100 mbar (an outlet of about 20-40 °C, blowers.csv SC-C2). The canned blower "
        f"puts its motor's whole input into the gas: {heat[0]:.0f}-{heat[1]:.0f} W at that lift (fluid power over "
        f"BLOWER_EFF's {BLOWER_EFF[0]:g}-{BLOWER_EFF[1]:g}), so the gas leaves the can at {t_can[0]:.0f}-{t_can[1]:.0f} °C. "
        f"A second G11e coil after the can, its after-cooler, takes that to {t_ac[0]:.0f}-{t_ac[1]:.0f} °C, inside the "
        f"Becker's range, for {dp_ac:.0f} Pa more lift. Option L counts it.",
        f"- A dew-point transmitter tells whether it works. {H2O_REF_PPM:g} ppm is a frost point of {fp5:g} °C at the "
        f"box's pressure, and 1 ppm {fp1:g} °C, so it has to read to about -80 °C. It goes on the trace O2 "
        "analyzer's sample line (§1: from the blower's outlet, before the column, back to the blower's inlet), so "
        "it reads the box's water and costs no argon.", ""]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    res = dict(inputs=dict(flows=FLOWS, run=RUN, nozzle_kPa={f"{k[0]} {k[1]:g}": v for k, v in NOZZLE_KPA.items()},
                           exh=ft.EXH_BIG, cooler=COOLER, supply=SUPPLY, check_supply=CHECK_SUPPLY,
                           vent_crack_mbar=VENT_CRACK_MBAR, loop_extra_L=LOOP_EXTRA_L, blower_leak=BLOWER_LEAK,
                           shaft_gap=SHAFT_GAP, powder=dict(g=POWDER_G, ppm_mass=POWDER_PPM_MASS),
                           h2o_other=H2O_OTHER_ML_MIN))
    L = ["# FT-1's recirculating loop: sizing (issue 426, step 2)", "",
         "Written by `analysis/argon/loop.py`. Every number is a hand calculation or an estimate; nothing is measured.", ""]

    # 1. pressure budget
    duty = []
    res["budget"] = {}
    for bed, qs in FLOWS.items():
        for q in qs:
            for n_h in HEPA_ELEMENTS:
                for loaded in (False, True):
                    rows = budget(bed, q, n_h, loaded)
                    key = f"{bed} {q:g} L/min, {n_h} HEPA{'s' if n_h > 1 else ''}{', loaded' if loaded else ''}"
                    res["budget"][key] = rows
                    for vc in VENT_CRACK_MBAR:
                        p = pressures(rows, vc)
                        rise = next(r["dp_Pa"] for r in rows if r["element"] == "blower")
                        duty.append(dict(bed=bed, q_Lpm=q, hepas=n_h, hepa="loaded" if loaded else "clean",
                                         vent_mbar=vc, blower_rise_kPa=round(rise / 1000, 2),
                                         fluid_W=round(q / 60000 * rise, 1),
                                         electrical_W=f"{q / 60000 * rise / BLOWER_EFF[1]:.0f}-"
                                                      f"{q / 60000 * rise / BLOWER_EFF[0]:.0f}",
                                         return_mbar=p["return_drop"], box_mbar=p["box"], blower_in_mbar=p["blower_in"],
                                         blower_out_mbar=p["blower_out"],
                                         box_ok=p["box"] <= BOX_MAX_LASING_MBAR, inlet_above_room=p["blower_in"] > 0))
    res["duty"] = duty
    first = budget("T3", 110.0, 1, False)
    L += ["## 1. The pressure round the loop", "",
          "T3 at 110 L/min (PR 397's run point), one HEPA, clean, element by element:", "",
          md_table(first, ["element", "side", "dp_Pa", "basis"]), "",
          "Every case (the vent's tee at +2 mbar with a low-crack check valve, or +7 with FT-1T3's CB75; 'box_ok': "
          f"the box at or under {BOX_MAX_LASING_MBAR:g} mbar, 2 under the relief; 'inlet_above_room': the blower's "
          "inlet over the room's pressure, so its seals leak argon out instead of drawing air in):", "",
          md_table(duty, list(duty[0])), ""]
    d = DESIGN
    pick = [r for r in duty if r["bed"] == d["bed"] and r["hepas"] == d["hepas"] and r["vent_mbar"] == d["vent"]]
    at = {(r["q_Lpm"], r["hepa"]): r for r in pick}
    top = max(at[(q, "loaded")]["blower_rise_kPa"] for q in FLOWS[d["bed"]])
    spec = dict(flow_Lpm=max(FLOWS["T3"]), rise_kPa=round(1.25 * top, 1), d40_flow_Lpm=max(FLOWS["D40"]),
                d40_rise_kPa=max(r["blower_rise_kPa"] for r in duty if r["bed"] == "D40"))
    res["design"] = dict(point=d, rows=pick, blower_spec=spec)
    run_c, run_l = at[(d["q"], "clean")], at[(d["q"], "loaded")]
    L += [f"**The design point:** the T3 at {d['q']:g} L/min, {d['hepas']} HEPA housings in parallel, the vent at "
          f"+{d['vent']:g} mbar. The box sits at +{run_c['box_mbar']:.1f} mbar with clean elements and "
          f"+{run_l['box_mbar']:.1f} loaded (the relief opens below +{ft.RELIEF_MAX_MBAR:g}), the blower's inlet at "
          f"+{run_c['blower_in_mbar']:.1f} mbar, and the blower lifts {run_c['blower_rise_kPa']:.1f}-"
          f"{run_l['blower_rise_kPa']:.1f} kPa: about {run_l['fluid_W']:.0f} W into the gas. "
          f"**The blower's spec:** {spec['flow_Lpm']:g} L/min of argon at {spec['rise_kPa']:g} kPa "
          f"({spec['flow_Lpm'] * 0.06:.1f} m3/h at {spec['rise_kPa'] * 10:.0f} mbar; 25 % over the loaded HEPA's "
          f"{top:g} kPa at {spec['flow_Lpm']:g} L/min), and {spec['d40_flow_Lpm']:g} L/min at "
          f"{spec['d40_rise_kPa']:g} kPa for the Ø40, by speed control or a bypass.", "",
          "The blower's outlet (+30 to +45 mbar, about 0.5 psig) can also feed the trace O2 analyzer's sample "
          "(Alpha Omega asks 0.1-1.5 psig, which the box's +5-15 mbar can't give: control/io-list.csv G-05), with "
          "the sample's outlet returned to the blower's inlet, so the analyzer costs no argon and needs no sample "
          "pump (G8).", ""]
    f7 = feed_d7(110.0)
    L += [f"The T3 nozzle's present Ø7 feed (0.3 m in the box, two bends, the exit into its plenum) would add "
          f"{f7['dp_kPa']} kPa at 110 L/min ({f7['v']} m/s): the loop's nozzle needs a 1/2 in. or larger feed, as "
          "PR 397's new stacks can take.", ""]
    res["feed_d7_110"] = f7

    # 2. cooler
    cool_rows = []
    for bed in FLOWS:
        q = RUN[bed]
        for t_in in T_COLLECTOR:
            c = cooler(q, t_in)
            cool_rows.append(dict(bed=bed, q_Lpm=q, collector_C=t_in, **c))
    res["cooler"] = cool_rows
    L += ["## 2. The gas's temperature, and the cooler", "",
          f"The bare 1 in. return line ({RETURN_LINE['L_m']:g} m and the housings, {H_LINE_OUT:g} W/m2 K outside) "
          f"cools the gas to the HEPA's outlet; then {COOLER['L_m']:g} m of 1 in. bore tube under a 120 mm fan "
          f"({COOLER['fan_v_m_s']:g} m/s over the coil) takes it to the blower:", "",
          md_table(cool_rows, list(cool_rows[0])), ""]

    # 3. O2 and water
    box, joints, b = o2_sources()
    res["o2_sources_mL_min"] = dict(box=box, loop_joints=joints)
    mk = []
    for name, o2 in box.items():
        for bname, he in [("none", 0.0)] + list(BLOWER_LEAK.items()):
            air_1bar = he * MBAR_L_S_TO_ML_MIN
            for basis, f in (("at 1 bar (the spec's own test)", 1.0), ("at 10 mbar across", 10 / 1013.25)):
                if bname == "none" and f < 1:
                    continue
                tot = o2 + joints + X_AIR * air_1bar * f
                mk.append(dict(box=name, blower=bname, blower_leak_basis=basis if bname != "none" else "-",
                               O2_in_mL_min=f"{tot:.3g}",
                               **{f"{t}_ppm_Lpm": f"{makeup_for(tot, t):.3g}" for t in TARGETS_PPM}))
    for h in SHAFT_GAP["h_um"]:
        for dp in (-500.0, -100.0, 200.0):
            o2, q = shaft_gap_o2(dp, h)
            tot = box["tight: sponge gasket and FKM permeation"] + joints + o2
            mk.append(dict(box="tight: sponge gasket and FKM permeation",
                           blower=f"unsealed shaft, {h:g} µm gap", blower_leak_basis=f"blower inlet {dp / 100:+g} mbar "
                           f"({'air in' if q < 0 else 'argon out'} {abs(q):.3g} mL/min)", O2_in_mL_min=f"{tot:.3g}",
                           **{f"{t}_ppm_Lpm": f"{makeup_for(tot, t):.3g}" for t in TARGETS_PPM}))
    res["makeup"] = mk
    L += ["## 3. The make-up that holds the O2", "",
          "In a loop the O2 that leaks in stays until the vented make-up carries it out, so at steady state "
          "x = x_argon + O2 in / make-up (argon 5.0, 2 ppm O2). The box's sources are o2_budget.py's at +5 mbar "
          f"(the loop holds the box at +9 to +16 mbar, which only lowers the gaps' back-diffusion); the loop's "
          f"{LOOP_ORINGS} FKM joints add {joints:.2e} mL/min by permeation. The blower's helium leak rate is read two "
          "ways: as if the spec's 1 bar were across it (an upper bound), and at the 10 mbar the loop can put across "
          "it (viscous flow scales with the pressure difference). An unsealed shaft is a slit (o2_budget.slit) at the "
          "blower's inlet pressure.", "",
          "Make-up flow (L/min) for each O2 target:", "",
          md_table(mk, list(mk[0])), ""]

    wt = []
    for q_mu in (0.5, 1.0, 2.0, 5.0):
        w = water(q_mu, ft.T3_BUILD_H)
        for ppm_m, (lo, hi) in w.items():
            wt.append(dict(makeup_Lpm=q_mu, powder_ppm_by_mass=ppm_m, H2O_ppm=f"{lo:.0f}-{hi:.0f}",
                           frost_point_C=f"{frost_point_C(lo)} to {frost_point_C(hi)}"))
    res["water"] = wt
    once = water(RUN["T3"], ft.T3_BUILD_H)
    w2 = water(2.0, ft.T3_BUILD_H)
    L += ["## 4. Water: what the loop keeps that once-through flushes", "",
          f"{POWDER_G:g} g of powder in the box (vacuum-and-purge.md) giving up its water evenly over a "
          f"{ft.T3_BUILD_H} h T3 build, plus the gasket's permeation and the walls and the HEPA element "
          f"({H2O_OTHER_ML_MIN}), mL/min. Once-through at {RUN['T3']:g} L/min would hold the same sources to "
          f"{min(once[50.0]):.0f}-{max(once[150.0]):.0f} ppm (dried powder to powder as received).", "",
          md_table(wt, list(wt[0])), "",
          "The powder sets the water, as vacuum-and-purge.md found. A bleed of 2 L/min with dried powder (50 ppm by "
          "mass) holds about -50 °C; powder as received about -45 to -40 °C. That is "
          f"{min(w2[50.0]) / H2O_REF_PPM:.0f}-{max(w2[150.0]) / H2O_REF_PPM:.0f} times the {H2O_REF_PPM:g} ppm "
          f"that Al LPBF has been run at (humid powder, {max(POWDER_PPM_MASS):g} ppm: up to "
          f"{max(w2[max(POWDER_PPM_MASS)]) / H2O_REF_PPM:.0f}), and AlSi10Mg is the alloy most prone to hydrogen "
          "porosity (Edison's review, "
          "desktop-lpbf/edison/ft-argon-loop-review/answer.md §2). So the loop gets a dryer:", ""]
    L += dryer_section(res, run_c, run_l, spec, top)

    # 4. argon per build
    gas_loop = ft.GAS_L + sum(LOOP_EXTRA_L.values())
    std = ft.t3_std_factor()
    ab = []
    for bed, q in RUN.items():
        bh = ft.T3_BUILD_H
        o = once_through_per_build(q, bh)
        ab.append(dict(bed=bed, mode=f"once-through at {q:g} L/min", purge_m3=f"{o['purge'][0]:.2f}-{o['purge'][1]:.2f}",
                       build_m3=f"{o['build']:.2f}", cool_m3=f"{o['cool']:.2f}",
                       total_std_m3_Provo=f"{o['total'][0] * std:.2f}-{o['total'][1] * std:.2f}"))
        for q_mu in (1.0, 2.0, 5.0):
            for boost in (0.0, 0.05):
                a = argon_per_build(q_mu, gas_loop, bh, boost_share=boost)
                ab.append(dict(bed=bed, mode=f"loop, {q_mu:g} L/min bleed" + (f", and the {ft.PURGE_LPM:g} L/min "
                                                                               f"boost {boost:.0%} of the time" if boost else ""),
                               purge_m3=f"{a['purge'][0]:.2f}-{a['purge'][1]:.2f}", build_m3=f"{a['build']:.2f}",
                               cool_m3=f"{a['cool']:.2f}",
                               total_std_m3_Provo=f"{a['total'][0] * std:.2f}-{a['total'][1] * std:.2f}"))
    res["argon_per_build"] = ab
    L += ["## 5. Argon a build", "",
          f"The {ft.T3_BUILD_H} h build of PR 339 §10.2 on both beds (the Ø40's real builds are shorter: scale "
          f"the build column), box m3 at +10 mbar and 25 C, and the total in standard m3 at Provo (x{std:.3f}). "
          f"The loop's gas is the box's {ft.GAS_L:.1f} L plus {sum(LOOP_EXTRA_L.values()):.1f} L of loop, purged "
          f"once-through to 100 ppm at the repo's 2-5x mixing penalty. The bleed runs through the build and the "
          f"cool-down, and the boost on top of it when O2 runs high (ftctl runs the blower and the make-up until the vent).", "",
          md_table(ab, list(ab[0])), ""]

    # 5. failures
    L += ["## 6. What fails safe", "",
          "The laser's hard-wired chain, the O2 interlock (O2_HIGH), the passive relief (E6) and the room O2 monitor "
          "(S4 and K4) stay as they are. The loop adds two inputs (LOOP_FLOW_OK, BOX_P_OK) and one output (BLOWER).", "",
          "| Failure | What happens | Detected by | Safe state |", "|---|---|---|---|"]
    rate = blocked_rate(2.0, gas_loop)
    ret = [d["return_mbar"] for d in duty if d["bed"] == "T3" and d["q_Lpm"] == RUN["T3"]]
    for f in FAILURES:
        what = f[1].replace("about 1.4 mbar/s at 2 L/min... (see blocked_rate)", f"about {rate:.1f} mbar/s at 2 L/min")
        what = what.format(inv=gas_loop, turn=gas_loop / RUN["T3"] * 60)
        how = f[2].format(ret=f"{min(ret):.0f}-{max(ret):.0f}")
        L.append(f"| {f[0]} | {what} | {how} | {f[3]} |")
    L.append("")
    res["blocked_vent_rise_mbar_s_at_2Lpm"] = rate
    (OUT / "loop.json").write_text(json.dumps(res, indent=1, default=float))
    (OUT / "loop.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
