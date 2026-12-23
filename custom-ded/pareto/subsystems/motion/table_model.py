"""Deflection and thermal growth of CuDED-1's XY table under the 400 C heater (issue 522, motion study).

    python3 table_model.py      # under 1 s; writes out/table_model.json (front.py reads the screw's rise from it)

A lumped conduction-convection-radiation network, solved for steady state and stepped in time over a build, for
three cases: the heater stack as the CAD draws it (insulation board and four ceramic standoffs straight on the
aluminum table top), the same with the water-cooled base plate the BOM lists (line T03), and a thicker board.
Then the screw growth that moves the deposit point, the Y carriage's roll under the X payload, and the X module's
bending. Masses come from the CAD (custom-ded/cad/out/parts.json via motion_model.py); the heater's insulation
values are the design worker's (custom-ded/design/power_budget.py: k 0.08 W/m K, 25 mm). Every other input is
labeled estimate below. It is a screening model: no contact resistances were measured.
"""
import json
import math
from pathlib import Path

import motion_model as mm

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
SIGMA = 5.670e-8
T_AMB = 25.0               # chamber argon and walls, C (estimate: the purge holds the chamber near room temperature)
T_HEATER = 400.0

# ---- heater stack to table top -----------------------------------------------------------------------------------
INS_K, INS_T, INS_A = 0.08, 0.025, 0.200 * 0.200       # W/m K, m, m2 (design/power_budget.py)
STANDOFF_K, STANDOFF_D, STANDOFF_L, N_STANDOFF = 2.5, 0.012, 0.025, 4   # steatite, 12 mm x 25 mm (estimate)
EDGE_A = 4 * 0.200 * 0.025                               # heater plate edges, m2
EPS_HEATER, EPS_TABLE = 0.45, 0.15                       # oxidized steel (design); bare or clear-anodized Al (estimate)
F_EDGE_TO_MARGIN = 0.20                                  # view factor, heater edges to the table top's margin (estimate)

# ---- table nodes (aluminum, cp 900 J/kg K) ------------------------------------------------------------------------
CP_AL = 900.0
M_TOP = 2.516                                            # X carriage / table top (CAD)
M_X = 12.0                                               # X module (CAD; FUYU's listing says 7.3 kg)
M_Y = 13.17                                              # Y module + Y carriage plate (CAD group y)
H_SURF = 6.0 + 4 * EPS_TABLE * SIGMA * (T_AMB + 273.15 + 10) ** 3   # W/m2 K, convection (design's 6) + radiation
A_TOP, A_X, A_Y = 0.10, 0.28, 0.28                       # exposed areas, m2 (estimate from the CAD's outlines)
G_TOP_X = 1.0                                            # table top to X module through 4 blocks and the nut, W/K (estimate)
G_X_Y = 1.0                                              # X module to Y module through the Y carriage, W/K (estimate)
G_Y_FLOOR = 5.0                                          # Y module to the chamber floor through the base plate, W/K (estimate)

# ---- geometry for growth and tilt --------------------------------------------------------------------------------
ALPHA_STEEL, ALPHA_AL, ALPHA_CUNI = 11.7e-6, 23.0e-6, 17.0e-6
SCREW_L = 0.30                                           # fixed bearing to nut at the far end (estimate)
E_AL = 69e9
PROFILE = (0.120, 0.080, 0.005)                          # FSL120-class profile, width, height, wall (estimate)


def stack_conductance(case):
    g_ins = INS_K * INS_A / (INS_T * (2.0 if case == "thick_board" else 1.0))
    g_so = N_STANDOFF * STANDOFF_K * math.pi * (STANDOFF_D / 2) ** 2 / (STANDOFF_L * (2.0 if case == "thick_board" else 1.0))
    return g_ins + g_so


def q_in(t_top, case):
    """Heat into the table top, W: conduction through the stack plus edge radiation onto the margin."""
    if case == "cooled_base":
        # the water-cooled plate under the board takes the conducted heat; only the edge radiation reaches the table
        g = 0.0
    else:
        g = stack_conductance(case)
    rad = (SIGMA * (T_HEATER + 273.15) ** 4 - SIGMA * (t_top + 273.15) ** 4) * EDGE_A * F_EDGE_TO_MARGIN \
        / (1 / EPS_HEATER + 1 / EPS_TABLE - 1)
    return g * (T_HEATER - t_top) + rad


def step(T, case, dt):
    t1, t2, t3 = T
    q1 = q_in(t1, case) - H_SURF * A_TOP * (t1 - T_AMB) - G_TOP_X * (t1 - t2)
    q2 = G_TOP_X * (t1 - t2) - H_SURF * A_X * (t2 - T_AMB) - G_X_Y * (t2 - t3)
    q3 = G_X_Y * (t2 - t3) - H_SURF * A_Y * (t3 - T_AMB) - G_Y_FLOOR * (t3 - T_AMB)
    return (t1 + q1 * dt / (M_TOP * CP_AL), t2 + q2 * dt / (M_X * CP_AL), t3 + q3 * dt / (M_Y * CP_AL))


def run(case, hours=6.0, dt=2.0):
    T = (T_AMB, T_AMB, T_AMB)
    hist = []
    for i in range(int(hours * 3600 / dt) + 1):
        if i % int(600 / dt) == 0:
            hist.append(dict(t_min=round(i * dt / 60), top=round(T[0], 2), x=round(T[1], 2), y=round(T[2], 2),
                             q_in_w=round(q_in(T[0], case), 1)))
        T = step(T, case, dt)
    # steady state by running long
    S = T
    for _ in range(int(48 * 3600 / 20)):
        S = step(S, case, 20.0)
    return hist, dict(top=round(S[0], 2), x=round(S[1], 2), y=round(S[2], 2), q_in_w=round(q_in(S[0], case), 1))


def at(hist, minutes):
    return min(hist, key=lambda h: abs(h["t_min"] - minutes))


def main():
    OUT.mkdir(exist_ok=True)
    res = {}
    for case in ("as_drawn", "thick_board", "cooled_base"):
        hist, ss = run(case)
        # warm-up 25 min (design), then a 4 h build: drift is the screw's rise from the start of the build
        start, end = at(hist, 30), at(hist, 270)
        dts_build = end["x"] - start["x"]
        res[case] = dict(steady=ss, history=hist, screw_dt_k_build=round(dts_build, 2),
                         screw_dt_k_steady=round(ss["x"] - T_AMB, 2),
                         drift_um_build=round(ALPHA_STEEL * SCREW_L * dts_build * 1e6, 1),
                         drift_um_steady=round(ALPHA_STEEL * SCREW_L * (ss["x"] - T_AMB) * 1e6, 1),
                         table_top_steady_c=ss["top"])
    # tilt of the Y carriage under the X payload at the end of travel (FSL120 class roll stiffness, estimate)
    m = mm.LOADS["x_payload_kg"] * mm.G * mm.X_HALF_TRAVEL_M
    tilt = {name: dict(k_nm_per_deg=k, tilt_deg=round(m / k, 4),
                       xy_shift_um=round(math.radians(m / k) * mm.DEPOSIT_HEIGHT_M * 1e6, 1),
                       z_drop_um=round(math.radians(m / k) * mm.X_HALF_TRAVEL_M * 1e6, 1))
            for name, k in (("FSL120 (estimate)", 1500.0), ("Zaber X-LRQ roll (maker)", 1180.0),
                            ("Velmex BiSlide (maker)", 10272.0))}
    # X module bending as a cantilever from the Y carriage (load 90 mm past a 120 mm carriage, estimate)
    b, h, t = PROFILE
    I = (b * h ** 3 - (b - 2 * t) * (h - 2 * t) ** 3) / 12
    P = mm.LOADS["x_payload_kg"] * mm.G
    a = mm.X_HALF_TRAVEL_M - 0.06
    bend_um = P * a ** 3 / (3 * E_AL * I) * 1e6
    # heater plate and substrate growth on warm-up (they float on pins: README)
    plate_growth_mm = ALPHA_STEEL * 0.200 * (T_HEATER - T_AMB) * 1e3
    sub_growth_mm = ALPHA_CUNI * 0.150 * (T_HEATER - T_AMB) * 1e3
    out = dict(cases=res, tilt=tilt, x_module_bending_um=round(bend_um, 2), profile_I_m4=I,
               heater_plate_growth_mm=round(plate_growth_mm, 2), substrate_growth_mm=round(sub_growth_mm, 2),
               screw_dt_k_no_cooling=res["as_drawn"]["screw_dt_k_build"],
               notes="screw_dt_k_no_cooling is the X screw's rise over a 4 h build that starts 30 min after the "
                     "heater does (as drawn); front.py uses it for the thermal term of the nozzle error.")
    (OUT / "table_model.json").write_text(json.dumps(out, indent=1))
    for case, r in res.items():
        print(f"{case:12s} steady: top {r['steady']['top']:6.1f} C, X module {r['steady']['x']:5.1f} C, "
              f"Y module {r['steady']['y']:5.1f} C, heat in {r['steady']['q_in_w']:5.1f} W | X screw rise over the "
              f"build {r['screw_dt_k_build']:4.1f} K -> drift {r['drift_um_build']:5.1f} um "
              f"(steady {r['drift_um_steady']:5.1f} um)")
    for k, v in tilt.items():
        print(f"tilt {k:26s} {v['tilt_deg']:.4f} deg -> XY {v['xy_shift_um']:5.1f} um, Z {v['z_drop_um']:5.1f} um")
    print(f"X module bending at the end of travel: {bend_um:.2f} um; heater plate grows {plate_growth_mm:.2f} mm, "
          f"substrate {sub_growth_mm:.2f} mm on warm-up")


if __name__ == "__main__":
    main()
