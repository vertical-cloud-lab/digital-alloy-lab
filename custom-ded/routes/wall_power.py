"""Wall-power model for the copper DED process routes (issue 469).

Estimates the electrical power each route draws at the wall for a useful deposit in
pure Cu and in CuNi / NAB, and checks it against the free capacity in CB 154.

Every input is either sourced in README.md / routes.csv (the "src" field) or labeled
"estimate". Run:  /tmp/venv312/bin/python custom-ded/routes/wall_power.py
Writes wall_power.csv next to this file.
"""
import csv
import math
from pathlib import Path

# ---- Free capacity in CB 154 (shared context, PR 471 notes; to be confirmed by Facilities)
V_LN = 231.0          # V line-to-neutral, after the atomizer transformer
I_FREE = 11.0         # A per phase left after the atomizer
BUDGETS_KVA = {
    "1ph_231V_11A": V_LN * I_FREE / 1000,                 # one phase, line-to-neutral: 2.54 kVA
    # 3-phase: S = sqrt(3) * V_LL * I with V_LL = sqrt(3) * V_LN, i.e. 3 * V_LN * I = 7.62 kVA
    "3ph_400V_11A": math.sqrt(3) * (math.sqrt(3) * V_LN) * I_FREE / 1000,
    # a single-phase machine wired line-to-line (400 V) across two phases: 4.4 kVA
    "1ph_400V_LL_11A": math.sqrt(3) * V_LN * I_FREE / 1000,
    "us_120V_20A_cont": 120 * 20 * 0.8 / 1000,            # NEC 80 % continuous on a 20 A branch: 1.92 kVA
}

# ---- Conversion assumptions (all "estimate" unless a source is given in README.md)
EFF = {
    "ir_fiber": 0.35,     # Yb fiber: IPG YLR > 40 %, Raycus 1 kW draws <= 4 kW (>= 25 %); 35 % estimate
    "ir_diode": 0.40,     # 9xx nm direct diode, estimate
    "blue_diode": 0.20,   # BWT 1 kW 445 nm: < 5 kW input (>= 20 %), rpmclasers.com datasheet R1Z0
    "green": 0.15,        # 515 nm disk/fiber with frequency doubling, estimate
    "arc": 0.85 * 0.95,   # inverter efficiency x power factor -> kW_arc / kVA_in, estimate
    "eb": 0.80,           # EB gun HV supply, estimate
}
# Main-supply figures cover the heat source only; these auxiliaries go on a separate 120 V outlet.
PUMP_KW = 0.15            # building chilled water loop: circulation pump only, estimate
AIR_COOLER_KW = 0.3       # closed-loop air/water radiator (TIG/PTA cooler), estimate
CHILLER_COP = 3.0         # compressor chiller if no building water, estimate
AUX_KW = 0.4              # feeder, controls, gas solenoids, PC; motion and fume extraction excluded, estimate


def laser_kva(p_beam_kw, eff, chilled_water=True):
    """kVA on the main (231/400 V) supply; with building water the chiller is only a pump (on 120 V)."""
    p_in = p_beam_kw / eff
    heat = p_in - p_beam_kw
    return p_in if chilled_water else p_in + heat / CHILLER_COP


def arc_kva(amps, volts, extra_kw=0.0):
    """kVA drawn by the welding/PTA inverter (plus hot-wire supply) on the main supply."""
    return amps * volts / 1000 / EFF["arc"] + extra_kw


def aux_kw(kind):
    """Auxiliaries that can run from a 120 V outlet: feeder, controls, cooler or water pump."""
    return AUX_KW + (PUMP_KW if kind == "laser" else AIR_COOLER_KW)


# ---- Heat-source settings for a useful deposit (route id -> (Cu setting, CuNi/NAB setting, note))
# Laser entries are beam kW; arc entries are (A, V). Sources are listed in routes.csv.
ROUTES = {
    "LP-DED-IR":       ("laser", "ir_fiber", 2.0, 1.0, "Cu 2 kW (RRCAT); CuNi/NAB 1 kW estimate"),
    "LP-DED-blue":     ("laser", "blue_diode", 0.65, 0.5, "Cu 650 W (Liu 2023); CuNi/NAB 0.5 kW estimate"),
    "LP-DED-green":    ("laser", "green", 1.0, 0.5, "Cu 1 kW estimate; CuNi/NAB 0.5 kW estimate"),
    "LW-DED-IR-multi": ("laser", "ir_diode", 1.2, 1.2, "Meltio M450 1.2 kW; Cu not validated"),
    "LW-DED-blue":     ("laser", "blue_diode", 1.0, 1.0, "Meltio M600 1.0 kW blue"),
    "LHW-IR":          ("laser", "ir_fiber", 9.0, 9.0, "Penn State 9 kW hot-wire NAB (Hatala 2024); +0.5 kW hot-wire supply estimate"),
    "GTAW-cold":       ("arc", None, (150, 13), (130, 12), "Cu 125-150 A (Williams et al. 2019, 102% IACS), 13 V estimate; CuNi/NAB 130 A x 12 V estimate"),
    "GTAW-hot":        ("arc", None, (150, 13), (130, 12), "as GTAW-cold + 0.5 kW hot-wire supply estimate"),
    "GMAW-pulsed":     ("arc", None, (240, 25), (175, 24.8), "Cu 175-240 A (TWI, < 5 mm), 25 V estimate; NAB 175 A x 24.8 V (Ding 2016, low end)"),
    "CMT":             ("arc", None, (180, 17), (133, 18.4), "Cu 180 A x 17 V estimate; CuNi 90/10 133 A x 18.4 V (Maleta 2024); NAB 210 A x 19.4 V needs 5.0 kVA"),
    "PTA-powder":      ("arc", None, (250, 28), (120, 26), "Cu 250 A estimate; CuNi/NAB small bead 120 A estimate (Kucita used 165-220 A)"),
    "uPTA-powder":     ("arc", None, (50, 22), (40, 22), "Micro GAP 50 DC range 0.5-50 A; voltage estimate"),
    "PTA-wire":        ("arc", None, (250, 28), (150, 26), "estimate"),
}
# Fraction of the source output that ends up in a Cu pool (absorptivity for lasers, arc thermal
# efficiency for arcs). Pure Cu at 1070 nm: ~15 % molten (PR 245 survey, section 2); green/blue on Cu
# ~60 % (survey); CuNi/NAB at 1070 nm 0.3; arc efficiencies GTAW 0.7, PTA 0.6, GMAW/CMT 0.8. All estimate.
COUPLING = {
    "ir_fiber": (0.15, 0.30), "ir_diode": (0.15, 0.30), "blue_diode": (0.60, 0.60), "green": (0.60, 0.60),
    "GTAW-cold": (0.7, 0.7), "GTAW-hot": (0.7, 0.7), "GMAW-pulsed": (0.8, 0.8), "CMT": (0.8, 0.8),
    "PTA-powder": (0.6, 0.6), "uPTA-powder": (0.6, 0.6), "PTA-wire": (0.6, 0.6),
}

# hot-wire supply: Hatala et al. 2024 ran 100 A x 2.26 V (0.23 kW) on the NAB wire; 0.5 kW with losses, estimate
EXTRA_KW = {"LHW-IR": 0.5, "GTAW-hot": 0.5}


def main():
    rows = []
    for rid, (kind, src, cu, cuni, note) in ROUTES.items():
        if kind == "laser":
            c_cu, c_ni = COUPLING[src]
            q_cu, q_ni = cu * c_cu, cuni * c_ni
            k_cu = laser_kva(cu, EFF[src]) + EXTRA_KW.get(rid, 0)
            k_ni = laser_kva(cuni, EFF[src]) + EXTRA_KW.get(rid, 0)
            k_cu_chiller = laser_kva(cu, EFF[src], chilled_water=False) + EXTRA_KW.get(rid, 0)
            aux = aux_kw("laser")
        else:
            c_cu, c_ni = COUPLING[rid]
            q_cu, q_ni = cu[0] * cu[1] / 1000 * c_cu, cuni[0] * cuni[1] / 1000 * c_ni
            k_cu = arc_kva(*cu, EXTRA_KW.get(rid, 0))
            k_ni = arc_kva(*cuni, EXTRA_KW.get(rid, 0))
            k_cu_chiller = k_cu
            aux = aux_kw("arc")
        row = {
            "route_id": rid,
            "wall_kVA_pure_Cu": round(k_cu, 1),
            "wall_kVA_CuNi_NAB": round(k_ni, 1),
            "wall_kVA_pure_Cu_with_own_chiller": round(k_cu_chiller, 1),
            "aux_kW_on_120V": round(aux, 2),
            "kW_into_pool_pure_Cu": round(q_cu, 2),
            "kW_into_pool_CuNi_NAB": round(q_ni, 2),
            "wall_to_pool_pct_pure_Cu": round(100 * q_cu / (k_cu + aux), 1),
        }
        for b, cap in BUDGETS_KVA.items():
            row[f"CuNi_NAB_fits_{b}"] = "yes" if k_ni <= cap else "no"
            row[f"Cu_fits_{b}"] = "yes" if k_cu <= cap else "no"
        row["basis"] = note
        rows.append(row)
    out = Path(__file__).with_name("wall_power.csv")
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("budgets (kVA):", {k: round(v, 2) for k, v in BUDGETS_KVA.items()})
    for r in rows:
        print(r["route_id"], r["wall_kVA_pure_Cu"], r["wall_kVA_CuNi_NAB"], r["kW_into_pool_pure_Cu"],
              r["wall_to_pool_pct_pure_Cu"],
              r["Cu_fits_3ph_400V_11A"], r["CuNi_NAB_fits_1ph_231V_11A"], r["CuNi_NAB_fits_3ph_400V_11A"])


if __name__ == "__main__":
    main()
