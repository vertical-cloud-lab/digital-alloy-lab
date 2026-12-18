"""FT-1's gas details for issue 488: the flow cap's orifice, the box relief, the door-top vent, the purge diffuser, the
box pressure gauge, the box pressure-decay test and the main valve's place. Reuses fast_track.py's gas model.

    python desktop-lpbf/fast-track/wiring/gas_calc.py        # writes wiring/out/gas-calc.md and gas-calc.json

Labels: (source) a maker's published number, (model) fast_track.py or this script's arithmetic on sources,
(estimate) this design's judgment.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import fast_track as ft  # noqa: E402

OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

PSI_KPA = 6.894757
INWC_MBAR = 2.4909                         # 1 in. w.c. (60 F) in mbar
P_AMB = ft.P_PROVO_KPA                     # kPa, Provo (model: ICAO standard atmosphere at 1,387 m)
G_AR, G_AIR = 5 / 3, 1.4
M_AR, M_AIR = 39.948, 28.965

# --- O'Keefe metal orifices: air flow, SCFH at 70 F and 14.7 psia, at 30 psig supply into the atmosphere (choked),
# "data obtained with Type B restrictor" (O'Keefe Controls Cat. 11, flow chart (c) 2006, p. 20; read 2026-12-17)
OKEEFE_30PSIG_SCFH = {73: 190, 76: 206, 79: 222, 81: 239, 86: 265, 89: 280, 94: 314, 96: 331, 100: 356}
OKEEFE_CV = {73: 0.12, 76: 0.13, 79: 0.14, 81: 0.15, 86: 0.17, 89: 0.18, 94: 0.20, 96: 0.21, 100: 0.23}   # (source)


def choked_ratio_ar_air() -> float:
    """Argon's choked flow over air's, in standard volume, at the same upstream pressure and temperature (model)."""
    def flux(g, m):
        return math.sqrt(g * m) * (2 / (g + 1)) ** ((g + 1) / (2 * (g - 1)))
    return flux(G_AR, M_AR) / flux(G_AIR, M_AIR) * M_AIR / M_AR


def orifice_slpm(size: int, psig: float) -> float:
    """Argon (std L/min, 1 atm and 70 F) through O'Keefe orifice `size` with the regulator at `psig` in Provo: the
    chart's 30 psig air flow scaled by argon's choked ratio and by the upstream absolute pressure (model)."""
    air_slpm = OKEEFE_30PSIG_SCFH[size] * ft.SCFH_LPM
    p0_chart = ft.P_STD_KPA + 30 * PSI_KPA
    p0 = P_AMB + psig * PSI_KPA
    return air_slpm * choked_ratio_ar_air() * p0 / p0_chart


def choked_below_kpa_abs(psig: float) -> float:
    """The orifice stays choked while its outlet is under this (kPa abs): argon's critical ratio (model)."""
    return (P_AMB + psig * PSI_KPA) * (2 / (G_AR + 1)) ** (G_AR / (G_AR - 1))


# --- the box relief: a dead-weight pallet on a narrow seat, on the door's top
RELIEF = dict(seat_d_mm=32.0, land_mm=1.0, cd=0.6)          # (estimate)
RHO_BOX = 1.40                                              # argon at Provo and ~20 mbar over, 25 C (model, ideal gas)


def pallet_mass_g(r_mbar: float, seat_d_mm: float) -> float:
    """The pallet's mass (g) that lifts at r_mbar over the room on a seat of seat_d_mm, the pressure acting on the
    seat's mean diameter (model)."""
    a = math.pi / 4 * ((seat_d_mm + RELIEF["land_mm"]) / 1000) ** 2
    return r_mbar * 100 * a / 9.80665 * 1000


def pallet_lift_mm(q_box_lpm: float, r_mbar: float, seat_d_mm: float) -> float:
    """The lift (mm) at which the curtain under the pallet passes q_box_lpm at the set pressure (model: orifice flow
    through the curtain, Cd 0.6)."""
    v = math.sqrt(2 * r_mbar * 100 / RHO_BOX)
    area = q_box_lpm / 60000 / (RELIEF["cd"] * v)
    return area / (math.pi * seat_d_mm / 1000) * 1000


def ball_valve_drop_mbar(cv: float, q_box_lpm: float, p_box_mbar: float = 5.0) -> float:
    """The drop across a valve of flow coefficient cv passing q_box_lpm of argon from the box (model, Swagelok's
    equation as in fast_track._cv_drop)."""
    slpm = q_box_lpm * ft.t3_std_factor(p_box_mbar)
    p1 = (P_AMB + p_box_mbar / 10) / 100
    return ft._cv_drop(cv, p1, slpm) * 1000


def decay_seconds(leak_lpm_at_10: float, p_hi=12.0, p_lo=8.0, v_l=None) -> float:
    """The time (s) the box takes to fall from p_hi to p_lo mbar with the feed shut and every port capped, for a
    leak of leak_lpm_at_10 L/min (box volume) at +10 mbar, the leak like an orifice (flow ~ sqrt(dp)) (model)."""
    v_l = v_l or ft.GAS_L
    k = leak_lpm_at_10 / 60 / math.sqrt(10.0)            # L/s per sqrt(mbar)
    # dp/dt = -(P_amb / V) * k * sqrt(p): integrate sqrt(p) from p_lo to p_hi
    p_amb_mbar = P_AMB * 10
    return 2 * (math.sqrt(p_hi) - math.sqrt(p_lo)) * v_l / (p_amb_mbar * k)


# --- the purge branch as bought (issue 488, budget row W15): a tee after G-03's tee and a 2-way ball valve to the
# diffuser, in place of the 3-way valve. The nozzle's path stays open, so with the branch valve open the flow splits
# between the two paths by their drops (model, with the branch's run an estimate).
BRANCH_L_M = 1.0                           # the panel to the left wall's low bulkhead (estimate)
BRANCH_K = (("tee, run to branch", 1.0), ("two tube bends", 2 * 0.4), ("bulkhead union", 0.5),
            ("exit through the muffler", 1.0))                 # Crane TP-410 class (estimate)
BRANCH_CV = 3.0                            # a 3/8 in. brass ball valve (estimate: such valves list Cv 2.5-6)


def nozzle_path_pa(q_box_lpm: float) -> float:
    """The T3 path's drop (Pa) at q_box_lpm: the feed (fast_track._feed) and the distributor holes (mid K)."""
    if q_box_lpm <= 0:
        return 0.0
    fd = ft._feed(q_box_lpm)
    n_h, d_h = ft.NOZZLE_HOLES
    rho_box = (P_AMB + 1.0) * 1000 * 0.039948 / (8.314 * ft.T_BOX_K)
    v_h = fd["m_dot"] / (rho_box * n_h * ft._area(d_h))
    return fd["dp_fr"] + fd["dp_k"] + sum(ft.K_HOLE) / 2 * ft._qd(v_h, rho_box)


def branch_path_pa(q_box_lpm: float) -> float:
    """The diffuser branch's drop (Pa) at q_box_lpm: its 3/8 in. run, fittings and the ball valve."""
    if q_box_lpm <= 0:
        return 0.0
    fd = ft._feed(q_box_lpm)
    return (fd["dp_fr"] * BRANCH_L_M / ft.FEED_L_M + sum(k for _, k in BRANCH_K) * ft._qd(fd["v"], fd["rho"])
            + ball_valve_drop_mbar(BRANCH_CV, q_box_lpm, 2.0) * 100)


def purge_split(q_total: float) -> dict:
    """How q_total (L/min in the box) divides with the branch valve open: equal drops on both paths (bisection)."""
    lo, hi = 0.0, q_total
    for _ in range(60):
        q_d = (lo + hi) / 2
        if branch_path_pa(q_d) > nozzle_path_pa(q_total - q_d):
            hi = q_d
        else:
            lo = q_d
    q_d = (lo + hi) / 2
    return dict(total_Lpm=q_total, diffuser_Lpm=round(q_d, 1), nozzle_Lpm=round(q_total - q_d, 1),
                diffuser_share=round(q_d / q_total, 2), drop_mbar=round(branch_path_pa(q_d) / 100, 1))


def main():
    g = ft.gas_line()
    std = ft.t3_std_factor()
    res = dict(model=dict(T3_box_Lpm=ft.T3_LPM, T3_std_Lpm=round(ft.T3_LPM * std, 1), purge_box_Lpm=ft.PURGE_LPM,
                          gas_L=round(ft.GAS_L, 1), cap_target_slpm=ft.CAP_SLPM, std_per_box=round(std, 4)))
    # 1. the orifice
    rows = []
    for size in (79, 81, 86):
        r = dict(size=size, d_in=size / 1000, d_mm=round(size / 1000 * 25.4, 2), cv=OKEEFE_CV[size])
        for psig in (30.0, 40.0, ft.SOLENOID_MAX_PSI):
            s = orifice_slpm(size, psig)
            r[f"slpm_{psig:.0f}psig"] = round(s, 1)
            r[f"box_Lpm_{psig:.0f}psig"] = round(s / std, 1)
        rows.append(r)
    res["orifice"] = dict(rows=rows, ar_air_ratio=round(choked_ratio_ar_air(), 3),
                          choked_while_outlet_below_kPa_abs=round(choked_below_kpa_abs(30.0), 1),
                          choked_while_outlet_below_kPa_gauge=round(choked_below_kpa_abs(30.0) - P_AMB, 1))
    chosen = 81
    cap_slpm = orifice_slpm(chosen, 30.0)
    cap_box = cap_slpm / std
    worst_box = orifice_slpm(chosen, 40.0) / std               # with the line relief at 40 psig
    # 2. the relief: set point R from the exhaust budget, and the pallet
    ex = g["exhaust"]
    rel = {}
    for name, e in ex.items():
        lo = e["relief_from"]
        rel[name] = dict(lasing=e["lasing_mbar"], loaded=e["lasing_loaded_mbar"], relief_from=lo,
                         window=f"{lo}-{ft.RELIEF_MAX_MBAR:.0f}" if lo < ft.RELIEF_MAX_MBAR else "none")
    sets = {"bigger bores, CB75": 18.5, "bigger bores, low-crack check valve": 15.0}
    pallets = []
    for name, r_set in sets.items():
        for d in (32.0, 40.0):
            pallets.append(dict(exhaust=name, R_mbar=r_set, seat_d_mm=d, mass_g=round(pallet_mass_g(r_set, d), 1),
                                lift_at_cap_mm=round(pallet_lift_mm(cap_box, r_set, d), 2),
                                lift_at_40psig_mm=round(pallet_lift_mm(worst_box, r_set, d), 2),
                                g_per_mbar=round(pallet_mass_g(1.0, d), 2)))
    res["relief"] = dict(exhaust=rel, pallets=pallets, cap_box_Lpm=round(cap_box, 1),
                         cap_box_Lpm_line_relief_40psig=round(worst_box, 1))
    # 3. the door-top vent (purge) and the diffuser's branch valve
    res["vent"] = dict(
        swagelok_40G_cv=1.5, purge_drop_mbar=round(ball_valve_drop_mbar(1.5, ft.PURGE_LPM, 2.0), 2),
        at_T3_drop_mbar=round(ball_valve_drop_mbar(1.5, ft.T3_LPM, 5.0), 1),
        bulkhead_bore_mm=7.7)
    res["purge_split"] = dict(branch_length_m=BRANCH_L_M, branch_cv=BRANCH_CV,
                              rows=[purge_split(ft.PURGE_LPM), purge_split(ft.T3_LPM)])
    # 4. the decay test
    res["decay"] = dict(gas_L=round(ft.GAS_L, 1), rows=[
        dict(leak_Lpm_at_10mbar=q, s_12_to_8=round(decay_seconds(q)), s_12_to_6=round(decay_seconds(q, 12, 6)),
             s_5_to_3_inwc=round(decay_seconds(q, 5.0 * INWC_MBAR, 3.0 * INWC_MBAR)))
        for q in (0.02, 0.05, 0.1, 0.2, 0.5)], kelvin_mbar=round(P_AMB * 10 / ft.T_BOX_K, 2))
    # 5. the main valve's place (fast_track.gas_line()): its drop ahead of the meter and after it
    res["solenoid"] = g["solenoid"]
    res["meter"] = g["meter"]
    (OUT / "gas-calc.json").write_text(json.dumps(res, indent=1) + "\n")
    write_md(res, chosen, cap_slpm, cap_box)
    print(json.dumps({k: res[k] for k in ("orifice", "vent")}, indent=1))
    print("relief", json.dumps(res["relief"]["pallets"], indent=0))
    print("decay", res["decay"])


def md_table(rows, cols):
    L = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        L.append("| " + " | ".join(str(r[c]) for c in cols) + " |")
    return "\n".join(L)


def write_md(res, chosen, cap_slpm, cap_box):
    o, r, v, d = res["orifice"], res["relief"], res["vent"], res["decay"]
    L = ["<!-- generated by gas_calc.py; numbers are (model) unless marked -->",
         "# FT-1 gas numbers (issue 488)", "",
         f"Box gas volume {res['model']['gas_L']} L; T3 flow {res['model']['T3_box_Lpm']:g} L/min in the box = "
         f"{res['model']['T3_std_Lpm']} std L/min at Provo; purge {res['model']['purge_box_Lpm']:g} L/min "
         "(fast_track.py).", "",
         "## Flow-cap orifice (O'Keefe metal orifice, chart at 30 psig, air, Type B)", "",
         f"Argon's choked flow is {o['ar_air_ratio']} of air's in standard volume; the regulator's 30 psig in Provo is "
         f"{(P_AMB + 30 * PSI_KPA) / (ft.P_STD_KPA + 30 * PSI_KPA):.3f} of the chart's absolute pressure. The orifice "
         f"stays choked while its outlet is under {o['choked_while_outlet_below_kPa_gauge']} kPa gauge.", "",
         md_table(o["rows"], list(o["rows"][0])), "",
         f"Chosen: No. {chosen} (0.0{chosen} in.), {cap_slpm:.1f} std L/min = {cap_box:.1f} L/min in the box at 30 psig.",
         "", "## Box relief: the exhaust's window and the pallet", "",
         md_table([dict(exhaust=k, **x) for k, x in r["exhaust"].items()],
                  ["exhaust", "lasing", "loaded", "relief_from", "window"]), "",
         md_table(r["pallets"], list(r["pallets"][0])), "",
         f"The cap at 30 psig is {r['cap_box_Lpm']} L/min in the box; with the regulator up to a 40 psig line "
         f"relief, {r['cap_box_Lpm_line_relief_40psig']} L/min.", "",
         "## Door-top vent", "",
         f"A Cv {v['swagelok_40G_cv']} ball valve drops {v['purge_drop_mbar']} mbar at the {res['model']['purge_box_Lpm']:g}"
         f" L/min purge and {v['at_T3_drop_mbar']} mbar at the T3's 86 L/min.", "",
         "## Purge branch: a tee and a ball valve (budget row W15)", "",
         f"With the branch valve open, the flow divides between the T3 path and the diffuser branch (a "
         f"{res['purge_split']['branch_length_m']:g} m run and a Cv {res['purge_split']['branch_cv']:g} ball valve, "
         f"both estimates):", "",
         md_table(res["purge_split"]["rows"], ["total_Lpm", "diffuser_Lpm", "nozzle_Lpm", "diffuser_share",
                                               "drop_mbar"]), "",
         "## Pressure-decay test (feed shut, every port capped)", "",
         md_table(d["rows"], ["leak_Lpm_at_10mbar", "s_12_to_8", "s_12_to_6", "s_5_to_3_inwc"]), "",
         f"A change of 1 K in the box's gas moves its pressure {d['kelvin_mbar']} mbar.", "",
         "## Main valve", "",
         f"8077K237 (Cv 0.58): {res['solenoid']['upstream_drop_psi']} psi ahead of the meter at 30 psig, "
         f"{res['solenoid']['downstream_drop_mbar']} mbar after it (fast_track.gas_line()).", ""]
    (OUT / "gas-calc.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
