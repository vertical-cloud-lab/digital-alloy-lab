"""Fast-track alternatives for the desktop LPBF (2026-11-26): sizing, cost and schedule.

Sterling asked on 2026-11-26 (PR 266) for alternative designs that simplify the process and give a working
machine in about 3-6 weeks from start to finish. This script backs the numbers in README.md:

1. Sizing for the recommended fast-track machine (FT-1): argon purge and use, the heat budget of the heated
   well, the box's temperature rise, spot size and depth of focus for the used optics, powder per build.
2. Cost of each alternative from parts.csv (low and high, and how much needs a purchase order).
3. A forward-pass schedule for each alternative (working days, low and high), its milestones, and a Gantt chart.

    python desktop-lpbf/fast-track/fast_track.py          # writes out/*.csv, out/summary.md, img/*.png

Every input is a named constant with its source or the word "estimate". Nothing here is measured.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
IMG = HERE / "img"

# --------------------------------------------------------------------------------------------------
# 1. Sizing
# --------------------------------------------------------------------------------------------------
IN = 0.0254
AIR_O2_PPM = 209_000

# Box: a 16 x 12 x 8 in 304 stainless NEMA 4X enclosure (catalogue size; internal ~ outside for a 14 ga box).
BOX_IN = (16, 12, 8)
BOX_L = BOX_IN[0] * BOX_IN[1] * BOX_IN[2] * IN**3 * 1000          # litres
INTERNALS_L = 1.7                                                   # deck, well, plate, stage, hopper: measured in the CAD model (cad/ft_checks.py, FT-1)
GAS_L = BOX_L - INTERNALS_L
BOX_AREA_M2 = 2 * (BOX_IN[0] * BOX_IN[1] + BOX_IN[0] * BOX_IN[2] + BOX_IN[1] * BOX_IN[2]) * IN**2

# Purging: perfect mixing gives C = C0 exp(-V_purged / V). Through G9's diffuser low on one wall, with the nozzle off
# and the vent at the top open, argon fills the box from the floor up and beats perfect mixing: the purge CFD reaches
# 1000 ppm in 3.1 min and 100 ppm in about 4.9 min (box average), against 6.4 / 9.1 min well mixed (R3.3 on CAD v2,
# analysis/out/cfd/results.md; model, isothermal and leak-free). That is the expected time; well mixed is the slow
# end, if the plate's heat or a leak stirs the box. 500 ppm is interpolated on log O2. #493: this replaces the 2-5x
# penalty on perfect mixing that came before the CFD, which is kept only for the T3 bed's argon (no purge CFD of its own).
PURGE_CFD_MIN = {1000: 3.1, 100: 4.9}
MIXING_PENALTY = (2.0, 5.0)
PURGE_LPM = 20.0                       # argon during the purge: the purge CFD's flow (analysis/out/cfd/results.md). On FT-1 the
                                       # meter no longer limits it: G1b (Dwyer RMC-104) reads about 18-185 L/min in the box; FT-0's
                                       # and FT-1V's 78595A5 (G1) reads to 70 scfh (33 std L/min, ~39 L/min in the box at Provo)
TARGETS_PPM = (1000, 500, 100)

# Cross-flow over the plate, once-through from the cylinder (no blower): slot nozzle.
NOZZLE_W_MM, NOZZLE_H_MM, NOZZLE_V = 45.0, 4.0, 2.5   # m/s at the slot (gas-flow.md's target is 2.5 m/s over the plate)
CYLINDER_M3 = 9.5                                      # size-300 cylinder of argon: "approximately 336 Cubic Foot" (Airgas
                                                       # AR 300 page, read 2026-12-09) = 9.5 std m3 (1 atm, 70 F)
ARGON_USD_PER_M3 = (10.0, 30.2)                        # issue 426 (analysis/argon/argon_prices.csv, options.md section 1):
                                                       # low: industrial size 200, gas only, the University of Utah's Airgas
                                                       # price (UT-01, $71.07); high: UHP 5.0 size 300 on E&I's Airgas
                                                       # contract, one at a time with a month's rental, delivery and hazmat
                                                       # (NAT-EI-04); read 2026-12-12. Was 11.8-32.0 (the high an estimate)
ARGON_USD_TYPICAL = {"industrial": 16.0, "UHP": 24.4}  # the same contract, two cylinders a delivery (NAT-EI-02, NAT-EI-04)
ARGON_PRICE_BASIS = "sourced, issue 426: University of Utah's Airgas price to E&I's contract, rental and delivery in"
DEWAR = ("180 L", 140.0, 350.0, 1.3)                   # Chart Dura-Cyl 180 MP: 4,961 cu ft of argon (140 std m3), 350 SCFH
                                                       # continuous gas flow, 1.3 %/day normal evaporation (Chart's Liquid
                                                       # Cylinder Product Manual, P/N 10642912 Rev. P, p. 39, read 2026-12-09).
                                                       # No public fill price found.

# Build: one Ø40 mm plate, 30 µm layers, AlSi10Mg at 50 % bed packing, 2.0x dose (#492: the control's dose,
# commission.dose_calibration's 2 layers' worth a stroke; was 1.8x, budgets.py's factor, which no control code doses).
PLATE_D_MM = 40.0
LAYER_UM = 30.0
BUILD_H_MM = (10.0, 15.0)
RHO_ALSI10MG = 2.67     # g/cm3
PACKING = 0.50
DOSE_FACTOR = 2.0
DISC_D_MM = 39.8        # the substrate disc (MK-05) the layer covers: commission.layer_mass_g's 0.050 g a layer
SCAN_FILL = 0.30        # fraction of the plate scanned per layer (a few coupons), estimate
HATCH_MM = 0.10
SCAN_V_MM_S = 1000.0
SPREAD_S = (8.0, 15.0)  # dose + spread + return per layer (estimate; Heriot-Watt found spreading dominated)

# Heat: the plate and the well block are both heated to 200 °C, so their clearance doesn't change (same alloy,
# same temperature). They sit on ceramic standoffs on the deck. Lumped losses (estimate): convection h and
# radiation (emissivity of oxidised Al / powder) from the exposed surfaces, plus conduction through the standoffs.
T_HOT, T_AMB = 200.0, 25.0
H_CONV = 8.0            # W/m2K, natural convection in argon (estimate)
EMISSIVITY = 0.3        # oxidised 6061 and powder (estimate)
SIGMA = 5.670e-8
WELL_BLOCK_MM = (80.0, 80.0, 40.0)        # 6061 block with the Ø40 bore
STANDOFF = dict(n=4 + 3, d_mm=6.35, L_mm=12.7, k=1.46)  # Macor (k 1.46 W/mK), 4 under the block, 3 under the plate
HEATERS_W = 6 * 50.0                      # 6 x Ø6 x 20 mm 24 V 50 W cartridges (parts.csv H1): 2 in the plate, 4 in the block (round 2)
DECK_T_MM = 10.0                          # 6061 deck plate on the box floor
BED_Z_MM = DECK_T_MM + STANDOFF["L_mm"] + WELL_BLOCK_MM[2]   # powder plane = top of the well block
WINDOW_ABOVE_BED_MM = BOX_IN[2] * IN * 1000 - BED_Z_MM      # window in the lid (the box's door)
# The box sheds the heat through its walls; with a fan on the outside the wall coefficient rises (estimates).
H_BOX_STILL, H_BOX_FAN = 6.0, 20.0        # W/m2K overall, inside-to-outside, per box area
ABSORPTIVITY = (0.3, 0.6)                 # share of the beam absorbed by Al powder in LPBF, conduction to keyhole (estimate)
REFL_IN_BOX = 0.894                       # share of the light the plate reflects that is absorbed in the box, not sent back up
                                          # through the window: blasted plate, ray trace (analysis/optics/back-reflection/
                                          # out/thermal.json 'box'; 0.62 polished to 0.93 powder; issue 451 §10.5)
STAGE_MAX_C = 50.0                        # Zaber X-LSM150B/X-LSM100B and X-VSR20A operating range 0-50 C (datasheets, read 2026-11-27)
FTCTL_BOX_HOLD_C = 45.0                   # ftctl holds between layers above this box air (control/ftctl/config.py box_air_hold_C)

# Optics: used IPG YLR-400-SM (M2 <= 1.1, 1.07 µm) with IPG's standard collimators, through a used
# hurrySCAN 25 (25 mm aperture) and a LINOS f = 254 mm F-Theta-Ronar.
M2, LAMBDA_UM, F_MM = 1.1, 1.07, 254.0
BEAMS_MM = (5.0, 7.5)                     # IPG's standard collimated beam diameters (IPG quote of 2026-11-18)
P_LASER_W = 400.0


def purge_cfd_min(target_ppm):
    """The purge CFD's time to target_ppm through G9's low diffuser (min), interpolated on log O2 between its points."""
    (c1, t1), (c2, t2) = sorted(PURGE_CFD_MIN.items(), reverse=True)
    return t1 + (t2 - t1) * math.log(c1 / target_ppm) / math.log(c1 / c2)


def purge():
    """The purge of the Ø40 box at PURGE_LPM: real_min_low and argon_L_low are the CFD's (expected), real_min_high and
    argon_L_high perfect mixing's (the slow end)."""
    rows = []
    vol_changes = {t: math.log(AIR_O2_PPM / t) for t in TARGETS_PPM}
    for t, n in vol_changes.items():
        ideal_min = n * GAS_L / PURGE_LPM
        cfd_min = purge_cfd_min(t)
        rows.append(dict(target_ppm=t, volume_changes=round(n, 2), ideal_min=round(ideal_min, 1),
                         real_min_low=round(cfd_min, 1), real_min_high=round(ideal_min, 1),
                         argon_L_low=round(cfd_min * PURGE_LPM), argon_L_high=round(n * GAS_L)))
    return rows


def purge_allowance_t3():
    """Argon for the T3 bed's purge to 100 ppm (L, low and high): the T3 bed has no purge CFD of its own, so it keeps
    the 2-5x penalty on perfect mixing that came before the Ø40's CFD (a margin until its first purge's O2 log)."""
    n = math.log(AIR_O2_PPM / TARGETS_PPM[-1])
    return n, n * GAS_L * MIXING_PENALTY[0], n * GAS_L * MIXING_PENALTY[1]


def build_time_and_gas():
    area_mm2 = math.pi / 4 * PLATE_D_MM**2
    scan_s = SCAN_FILL * area_mm2 / HATCH_MM / SCAN_V_MM_S * 1.3   # +30 % for jumps and delays (estimate)
    out = []
    for h in BUILD_H_MM:
        layers = h * 1000 / LAYER_UM
        t_h = [layers * (scan_s + s) / 3600 for s in SPREAD_S]
        nozzle_lpm = NOZZLE_W_MM * NOZZLE_H_MM * 1e-6 * NOZZLE_V * 60_000
        purge_L = purge()[-1]["argon_L_high"]
        gas_m3 = [(nozzle_lpm * 60 * t + purge_L) / 1000 for t in t_h]
        powder_g = math.pi / 4 * DISC_D_MM**2 * h * 1e-3 * RHO_ALSI10MG * PACKING * DOSE_FACTOR   # dosed (#492)
        out.append(dict(build_mm=h, layers=round(layers), scan_s_per_layer=round(scan_s, 1),
                        hours_low=round(t_h[0], 2), hours_high=round(t_h[1], 2), nozzle_L_min=round(nozzle_lpm, 1),
                        argon_m3_low=round(gas_m3[0], 2), argon_m3_high=round(gas_m3[1], 2),
                        builds_per_cylinder=f"{CYLINDER_M3 / gas_m3[1]:.1f}-{CYLINDER_M3 / gas_m3[0]:.1f}",
                        argon_usd=f"{gas_m3[0] * ARGON_USD_PER_M3[0]:.0f}-{gas_m3[1] * ARGON_USD_PER_M3[1]:.0f}",
                        powder_g=round(powder_g)))
    return out


def heat():
    dT = T_HOT - T_AMB
    a, b, c = (x / 1000 for x in WELL_BLOCK_MM)
    block_area = 2 * (a * b + a * c + b * c) - 2 * math.pi / 4 * (PLATE_D_MM / 1000) ** 2
    top_area = math.pi / 4 * (PLATE_D_MM / 1000) ** 2           # powder or part surface on the plate
    h_rad = EMISSIVITY * SIGMA * ((T_HOT + 273.15) ** 4 - (T_AMB + 273.15) ** 4) / dT
    q_surf = (H_CONV + h_rad) * (block_area + top_area) * dT
    s = STANDOFF
    g_standoff = s["n"] * s["k"] * math.pi / 4 * (s["d_mm"] / 1000) ** 2 / (s["L_mm"] / 1000)
    q_cond = g_standoff * dT
    q = q_surf + q_cond
    # The laser adds its absorbed power, averaged over a layer (scan time over scan + spread time).
    area_mm2 = math.pi / 4 * PLATE_D_MM**2
    scan_s = SCAN_FILL * area_mm2 / HATCH_MM / SCAN_V_MM_S * 1.3
    duty = scan_s / (scan_s + SPREAD_S[0])
    laser_w = [P_LASER_W * a * duty for a in ABSORPTIVITY]
    total = [q + w for w in laser_w]
    rise = {name: [t / (hb * BOX_AREA_M2) for t in total] for name, hb in (("still", H_BOX_STILL), ("fan", H_BOX_FAN))}
    # The light the plate reflects (a plate that absorbs 0.3 reflects 0.7) is absorbed in the box too, most of it on the
    # door and walls (issue 451 §10.5). Upper bound: all of it heats the box air. The door and walls shed part of what
    # they absorb straight to the room, so the real rise lies between this and the one above.
    refl_w = [P_LASER_W * (1 - a) * duty * REFL_IN_BOX for a in ABSORPTIVITY]
    rise_r = {name: [(t + r) / (hb * BOX_AREA_M2) for t, r in zip(total, refl_w)]
              for name, hb in (("still", H_BOX_STILL), ("fan", H_BOX_FAN))}
    return dict(surface_W=round(q_surf, 1), standoffs_W=round(q_cond, 1), heater_load_W=round(q, 1), heaters_W=HEATERS_W,
                margin=round(HEATERS_W / q, 2), laser_avg_W=f"{laser_w[0]:.0f}-{laser_w[1]:.0f}",
                box_area_m2=round(BOX_AREA_M2, 3),
                box_rise_still_K=f"{rise['still'][0]:.0f}-{rise['still'][1]:.0f}",
                box_rise_fan_K=f"{rise['fan'][0]:.0f}-{rise['fan'][1]:.0f}",
                box_air_C_still_vs_stage_max=f"{T_AMB + rise['still'][1]:.0f} vs {STAGE_MAX_C:.0f}",
                box_air_C_fan=f"{T_AMB + rise['fan'][1]:.0f}",
                reflected_in_box_W=f"{min(refl_w):.0f}-{max(refl_w):.0f}",
                with_reflected_rise_still_K=f"{min(rise_r['still']):.0f}-{max(rise_r['still']):.0f}",
                with_reflected_rise_fan_K=f"{min(rise_r['fan']):.0f}-{max(rise_r['fan']):.0f}",
                with_reflected_air_C_fan_vs_ftctl_hold=f"{T_AMB + max(rise_r['fan']):.0f} vs {FTCTL_BOX_HOLD_C:.0f}")


def optics():
    rows = []
    for d in BEAMS_MM:
        spot_um = 4 * M2 * LAMBDA_UM * F_MM / (math.pi * d)
        w0_m = spot_um / 2 * 1e-6
        zr_mm = math.pi * w0_m**2 / (M2 * LAMBDA_UM * 1e-6) * 1000
        beam_at_window_mm = d * WINDOW_ABOVE_BED_MM / F_MM
        irr_kw_cm2 = P_LASER_W / (math.pi / 4 * (beam_at_window_mm / 10) ** 2) / 1000
        grow_5mm = math.sqrt(1 + (5 / zr_mm) ** 2)
        rows.append(dict(beam_mm=d, spot_um=round(spot_um), rayleigh_mm=round(zr_mm, 2),
                         spot_growth_at_5mm_defocus=round(grow_5mm, 2), beam_at_window_mm=round(beam_at_window_mm, 2),
                         window_kW_per_cm2_at_400W=round(irr_kw_cm2, 1)))
    return rows


# --------------------------------------------------------------------------------------------------
# 1b. FT-1T3's argon line (2026-12-09). FT-1 now builds three sub-size E8 bars on a 112 x 51 mm plate, and its
#     cross-flow needs 86 L/min while lasing (PR 339 §6.2, §10.2). Sterling (PR 294): "Argon at 86 L/min, with the
#     regulator and flow meter checked against it". Hand calculations: Darcy-Weisbach with Haaland's friction factor in
#     the tubes, loss coefficients from Idelchik (Handbook of Hydraulic Resistance, 3rd ed., 1994) and Crane (TP-410)
#     for the rest, each named where it is used. The gas is the CFD's argon (1.65 kg/m3), which over-states Provo's
#     (about 1.39 kg/m3) and so every pressure drop below by about a fifth: read them as upper estimates.
# --------------------------------------------------------------------------------------------------
T3_LPM = 86.0            # argon while lasing, as a volume flow in the box (the CFD's, which sets the 2.5 m/s over the
                         # blanks): 1.2 x FT-1's 0.6 L/min per mm of the 120 mm slot (PR 339 §6.2; cad/ft_model.py T3["lpm"])
T3_DWELL_LPM = 2.0       # the low flow between scans (PR 339 §10.2; analysis/cfd/o2_budget.py's 2 L/min dwell). ftctl
                         # does this only with Config.argon_low_between_scans (issue 426); by default it keeps the full
                         # flow through every recoat and drops to its hold flow only in thermal dwells
T3_BUILD_H = 4.1         # three bars at FT-1's starting set, no dwell (PR 339 §10.2)
T3_LASING = 0.80         # share of the build the laser is on and the cross-flow runs (PR 339 §10.2)
COOL_H, COOL_LPM = 0.8, 5.0   # cool-down to 60 C on the hold flow (control/README.md: 47 min; ftctl Gas.idle_flow_Lpm 5)
RHO_AR, MU_AR = 1.65, 22.6e-6        # kg/m3 and Pa s, argon at 25 C and ~1020 mbar (analysis/cfd/make_case.py)
P_STD_KPA, T_STD_K = 101.325, 294.26  # standard conditions of US cylinder contents and SCFH scales: 1 atm, 70 F (CGA)
P_PROVO_KPA = 85.6       # ICAO standard atmosphere at Provo's 1,387 m (4,551 ft)
T_BOX_K = 298.15         # the CFD's 25 C
SCFH_LPM = 0.4719        # 1 SCFH in L/min
N2_SWAGELOK = 6950.0     # Cv equation constant for std L/min, bar(a) and K (Swagelok, "Valve Sizing", MS-06-84)
G_AR = 1.38              # argon's specific gravity against air

# The feed: regulator (G1b) -> main solenoid (G3b: McMaster 8077K237) -> needle valve and flowmeter (G1b: Dwyer RMC-104)
# -> 3/8 in. tube -> bulkhead -> the nozzle's Ø10 plenum (cad/ft_model.py t3_gas(): fed at its center from the front
# through a Ø7 bore). The 2 L/min dwell flow bypasses them on G7's low-flow solenoid and needle valve.
FEED_ID_MM, FEED_L_M = 7.0, 2.3      # the CAD's Ø7 bore ("the 3/8 in. tube's own bore"; 304 at 0.035 in. wall is 7.7);
                                     # 2 m from the panel + 0.3 m in the box
FEED_K = (("bulkhead union", 0.5), ("three tube bends", 3 * 0.4), ("exit into the plenum", 1.0))   # Crane TP-410 (bend
                                     # r/d 2: 12 fT ~ 0.3-0.4), Idelchik 4-1 (exit into a large volume: 1.0); estimate
SOLENOID_CV, SOLENOID_MAX_PSI = 0.58, 55.0   # McMaster 8077K237: Cv 0.58, direct acting, max 55 psi (mcmaster-parts.csv,
                                     # read 2026-11-17 in PR 266)
REG_PSIG = 30.0          # the regulator's delivery pressure to the solenoid and the flowmeter (estimate; the RMC-104 takes
                         # 100 psi, the solenoid 55)
REG_CHANGEOVER_PSIG = 200.0          # change the cylinder at about 200 psig (estimate): the regulator's seat has to pass
                                     # the flow cap from there
REG_SR450D_CV = 0.27                 # Victor SR450D, "0.27 Cv flow coefficient" (Airgas page, read 2026-12-09): the one
                                     # inert-gas cylinder regulator found with a published Cv (no public price)
RMC = dict(name="Dwyer RMC-104", scale=(40.0, 400.0), acc_fs=0.02)   # air scale, SCFH at 70 F and 14.7 psia; "2% of full
                                     # scale" (Global Test Supply's page, read 2026-12-09); parts.csv G1b
FLOWREG_SCFH = 70.0                  # the CGA-580 flowmeter-regulators' argon scale tops out at 70 SCFH: McMaster 78595A5
                                     # (G1), Harris 355-2AR-580 ("10 - 70", "Capacity Up to 140 SCFH"), Victor FM147
                                     # ("15 -70 SCFH ... for argon"); read 2026-11-13 and 2026-12-09
NOZZLE_HOLES = (30, 1.5)             # the nozzle's distributor: 30 holes Ø1.5, plenum to slot (cad/ft_model.py T3["noz_holes"])
K_HOLE = (1.5, 2.7)      # a short hole from a plenum: entry 0.5 + exit 1.0, to a sharp thin orifice's 2.7 (Idelchik 4-11, 4-14)

# The exhaust, as the CAD draws it (cad/ft_model.py T3, t3_gas(), P["exh_port"]): the collector's 125 x 6 opening, a
# 7 mm channel, a 1.5 mm baffle with 25 holes Ø3, a 9.5 x 12 rear manifold, a Ø9.5 port at each end, two 1/2 in.
# branches (~0.25 m) to a tee, a 3/4 in. main through a bulkhead in the box's right wall (0.15 m inside), 1.5 m to the
# HEPA (G4) and the check valve, then into a hood or snorkel at room pressure.
EXH = dict(open=(125.0, 6.0), holes=(25, 3.0), man=(9.5, 12.0), port_d=9.5,
           branch_id=9.5, branch_L=0.25,   # 1/2 in. OD tube with a 3/8 in. bore, matching the Ø9.5 port
           main_id=15.9, main_L=0.15,      # 3/4 in. OD tube with a 5/8 in. bore (0.065 in. wall: 15.7), in the box
           out_id=15.9, out_L=1.5,         # the same tube outside, from the bulkhead to the HEPA
           hepa_port_d=12.7)               # McMaster 5169K72: 1/2 NPSC ports (mcmaster-parts.csv, read 2026-11-17)
EXH_BIG = dict(branch_id=10.9, main_id=16.6, out_id=25.4, hepa_port_d=19.0)
EXH_BIG_TEXT = ("thin-wall tube (1/2 in. x 0.035 in.: Ø10.9; 3/4 in. x 0.049 in.: Ø16.6; both Speedy Metals, read "
                "2026-12-09), a 1 in. bore (Ø25.4) from the bulkhead to the HEPA, and a HEPA housing with 3/4 NPT ports "
                "or larger")
HEPA_MEDIA_CM2 = (300.0, 800.0)      # pleated media in a 2-1/2 in. OD x 2-11/16 in. element (9179K14): estimate
HEPA_PA_AT_5CM_S = 250.0             # H13-class glass-fiber media, clean, at 5.3 cm/s (EN 1822 test velocity): typical, estimate
HEPA_CAP75 = ((150.0, 70.0), (274.0, 150.0))   # Whatman HEPA-CAP 75 (6702-7500, 1240 cm2 of media): ~150 std L/min of
                                     # air at 70 mbar and ~274 at 150 mbar, read off the curve in Cytiva's instructions
                                     # for use (00090318, read 2026-12-09): the one capsule HEPA found with a published curve
MU_AIR = 18.2e-6                     # Pa s, air at 20 C
HEPA_LOADED = 2.0                    # change the element at twice its clean drop (common practice; estimate)
DOOR_LIFT_MBAR, RELIEF_MAX_MBAR = 22.0, 20.0   # the door's front corners lift at about +22 mbar (analysis/out/fea/struct.md
                                     # 4a); the relief opens below +20 mbar (parts.csv E6)
RELIEF_MARGIN_MBAR = 2.0             # a relief set this far over the box's highest working pressure (estimate)
CB75 = (5.0, 6.9)                    # Control Devices CB75 (3/4 in. FNPT, brass): "cracking pressure of 0.1 psi", "60 scfm"
                                     # (GoVets, read 2026-12-09); Cv not published: 5 assumed (estimate)
EXH_VARIANTS = {
    "as drawn, CB75 check valve": dict(check=CB75, check_name="Control Devices CB75 (G3b), Cv 5 assumed"),
    "bigger bores, CB75": dict(exh=EXH_BIG, check=CB75, check_name="Control Devices CB75 (G3b), Cv 5 assumed"),
    "bigger bores, low-crack check valve": dict(exh=EXH_BIG, check=(10.0, 2.0),
                                                check_name="a 3/4-1 in. swing or light-spring check valve at ~0.03 psi "
                                                           "(not chosen), Cv 10 assumed"),
}


def _fd(re: float, rel_rough: float = 1e-5) -> float:
    """Darcy friction factor: laminar below Re 2300, Haaland (1983) above (drawn tube, relative roughness ~1e-5)."""
    if re < 2300:
        return 64.0 / re
    return (-1.8 * math.log10((rel_rough / 3.7) ** 1.11 + 6.9 / re)) ** -2


def _qd(v: float, rho: float = RHO_AR) -> float:
    return 0.5 * rho * v * v


def _area(d_mm: float) -> float:
    return math.pi / 4 * (d_mm / 1000) ** 2


def _cv_slpm(cv: float, p1_bar: float, dp_bar: float, t_k: float = 294.0) -> float:
    """Argon through a valve of flow coefficient cv: std L/min at p1 (bar a) and a drop dp (Swagelok MS-06-84)."""
    x = min(dp_bar / p1_bar, 0.5)
    if dp_bar >= p1_bar / 2:                                     # choked
        return 0.471 * N2_SWAGELOK * cv * p1_bar * math.sqrt(1 / (G_AR * t_k))
    return N2_SWAGELOK * cv * p1_bar * (1 - 2 * x / 3) * math.sqrt(x / (G_AR * t_k))


def _cv_drop(cv: float, p1_bar: float, slpm: float) -> float:
    """The drop (bar) that passes slpm of argon through cv from p1 (bar a); inf if it would choke."""
    lo, hi = 0.0, p1_bar / 2
    if _cv_slpm(cv, p1_bar, hi) < slpm:
        return float("inf")
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if _cv_slpm(cv, p1_bar, mid) < slpm else (lo, mid)
    return hi


def t3_std_factor(p_box_mbar: float = 10.0) -> float:
    """Standard volume (1 atm, 70 F) per box volume at Provo, the box at p_box_mbar over the room, gas at 25 C."""
    return (P_PROVO_KPA + p_box_mbar / 10) / P_STD_KPA * T_STD_K / T_BOX_K


def _feed(q_lpm: float) -> dict:
    """The 3/8 in. feed at q_lpm in the box: mass flow, velocity, Re and its drops (Pa), at about the box's pressure
    (the needle valve is upstream of it)."""
    slpm = q_lpm * t3_std_factor()
    m_dot = slpm / 60000 * P_STD_KPA * 1000 * 0.039948 / (8.314 * T_STD_K)          # kg/s
    a = _area(FEED_ID_MM)
    p_line = (P_PROVO_KPA + 5.0) * 1000                                              # mean line pressure, Pa (estimate)
    rho = p_line * 0.039948 / (8.314 * 294.0)
    v = m_dot / (rho * a)
    re = m_dot / a * FEED_ID_MM / 1000 / MU_AR
    f = _fd(re)
    return dict(slpm=slpm, m_dot=m_dot, rho=rho, v=v, re=re, p_line=p_line,
                dp_fr=f * FEED_L_M / (FEED_ID_MM / 1000) * _qd(v, rho),
                dp_k=sum(k for _, k in FEED_K) * _qd(v, rho))


def rmc_reading(q_lpm: float, box_mbar: float = 10.0) -> float:
    """What G1b's air-scale rotameter shows (SCFH of air) for q_lpm of argon in the box. The meter's tube sits at the
    box's pressure plus the feed's drop, and a rotameter calibrated on air at 1 atm reads Q_std / sqrt(P2 / (P1 SG))
    for a gas of specific gravity SG at P2 (the usual gas correction, as in Dwyer's and Brooks's tables; same T)."""
    fd = _feed(q_lpm)
    p2 = P_PROVO_KPA + box_mbar / 10 + (fd["dp_fr"] + fd["dp_k"]) / 1000
    return fd["slpm"] / SCFH_LPM / math.sqrt(p2 / P_STD_KPA / G_AR)


def _rmc_box_lpm(reading: float) -> float:
    lo, hi = 0.01, 2000.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if rmc_reading(mid) < reading else (lo, mid)
    return hi


def exhaust_budget(variant: dict, q_lpm: float = T3_LPM):
    """Pressure drop from the box to the room through the collector, tubes, HEPA and check valve, element by element
    (Pa), at q_lpm in the box. variant overrides EXH and names the check valve (cv, crack_mbar) and the HEPA."""
    e = dict(EXH, **variant.get("exh", {}))
    Q = q_lpm / 60000.0
    rows = []

    def add(name, dp, basis):
        rows.append(dict(element=name, dp_Pa=round(dp, 1), basis=basis))

    a_open = e["open"][0] * e["open"][1] * 1e-6
    q_open = _qd(Q / a_open)
    add("collector opening, entry", 0.5 * q_open, f"{e['open'][0]:.0f} x {e['open'][1]:.0f} mm, {Q / a_open:.2f} m/s; "
        "K 0.5, an opening flush with a wall (Idelchik 3-1)")
    n, d = e["holes"]
    a_h = n * _area(d)
    f_open = a_h / a_open
    zeta = (0.707 * (1 - f_open) ** 0.375 + 1 - f_open) ** 2 / f_open ** 2
    add("baffle", zeta * q_open, f"{n} holes Ø{d:g}, {f_open:.2f} open, {Q / a_h:.1f} m/s in the holes; thin perforated "
        f"plate, zeta {zeta:.0f} on the approach velocity (Idelchik 8-1; the 1.5 mm web lowers it a little)")
    a_m = e["man"][0] * e["man"][1] * 1e-6
    q_m = _qd(Q / 2 / a_m)
    add("rear manifold", 1.0 * q_m, f"{e['man'][0]:g} x {e['man'][1]:g} mm, {Q / 2 / a_m:.1f} m/s at each port; a "
        "collecting header loses about one outlet velocity head (static drop ~2 q, half of it recovered)")
    a_p = _area(e["port_d"])
    q_p = _qd(Q / 2 / a_p)
    kc = 0.5 * (1 - a_p / a_m) ** 0.75 if a_p < a_m else 0.0
    add("end ports", kc * q_p, f"Ø{e['port_d']:g}, {Q / 2 / a_p:.1f} m/s; contraction K {kc:.2f} (Idelchik 3-7)")
    a_b = _area(e["branch_id"])
    vb = Q / 2 / a_b
    q_b = _qd(vb)
    re_b = RHO_AR * vb * e["branch_id"] / 1000 / MU_AR
    fb = _fd(re_b)
    add("port-to-tube fittings", 0.5 * q_b, "K 0.5 (estimate: a straight push-in or compression fitting)")
    add("branches, friction", fb * e["branch_L"] / (e["branch_id"] / 1000) * q_b,
        f"{e['branch_L']:.2f} m of {e['branch_id']:g} mm bore, {vb:.1f} m/s, Re {re_b:,.0f}, f {fb:.3f}")
    add("branches, two bends", 2 * 0.4 * q_b, "K 0.4 each (Crane TP-410: 90 deg bend, r/d 2)")
    a_mn = _area(e["main_id"])
    vm = Q / a_mn
    q_mn = _qd(vm)
    re_m = RHO_AR * vm * e["main_id"] / 1000 / MU_AR
    fm = _fd(re_m)
    borda = (1 - a_b / a_mn) ** 2 * q_b if a_b < a_mn else 0.0
    add("tee", borda + 1.0 * q_mn, "the branches open into the tee's bore (Borda, (1 - A1/A2)^2) and meet head-on: K ~1.0 on "
        "the main (Idelchik 7-4, Crane: through-branch 60 fT ~ 1.5 on a branch's own velocity); estimate")
    add("main in the box, friction", fm * e["main_L"] / (e["main_id"] / 1000) * q_mn,
        f"{e['main_L']:.2f} m of {e['main_id']:g} mm bore, {vm:.1f} m/s, Re {re_m:,.0f}, f {fm:.3f}")
    add("bulkhead and a bend", (0.5 + 0.4) * q_mn, "bulkhead union K 0.5 (estimate), bend K 0.4 (Crane)")
    a_o = _area(e["out_id"])
    vo = Q / a_o
    q_o = _qd(vo)
    re_o = RHO_AR * vo * e["out_id"] / 1000 / MU_AR
    fo = _fd(re_o)
    grow = (1 - a_mn / a_o) ** 2 * q_mn if a_mn < a_o else 0.0
    add("outside to the HEPA, friction and two bends", fo * e["out_L"] / (e["out_id"] / 1000) * q_o + 2 * 0.4 * q_o + grow,
        f"{e['out_L']:.2f} m of {e['out_id']:g} mm bore, {vo:.1f} m/s, Re {re_o:,.0f}, f {fo:.3f}; bends K 0.4 each"
        + ("; the step up from the main (Borda)" if grow else ""))
    a_hp = _area(e["hepa_port_d"])
    q_hp = _qd(Q / a_hp)
    if e["hepa_port_d"] < e["out_id"]:
        dp_ports = (0.5 + 1.0 + 0.5) * q_hp + (1 - a_hp / a_o) ** 2 * q_hp
        why = (f"Ø{e['hepa_port_d']:g} connector bores, {Q / a_hp:.1f} m/s: in, contraction 0.5 + expansion into the housing "
               "1.0; out, 0.5 + the expansion back to the tube (Idelchik 3-7, 4-1)")
    else:
        dp_ports = (1.0 + 0.5) * q_hp
        why = f"Ø{e['hepa_port_d']:g} ports, {Q / a_hp:.1f} m/s: into the housing 1.0, out 0.5 (Idelchik)"
    add("HEPA housing ports", dp_ports, why)
    hp = variant.get("hepa_Pa")
    if hp is None:
        v_media = [Q / (a * 1e-4) * 100 for a in HEPA_MEDIA_CM2]          # cm/s
        hp = [HEPA_PA_AT_5CM_S * v / 5.3 for v in v_media]
        add("HEPA element, clean", sum(hp) / 2, f"media {HEPA_MEDIA_CM2[0]:.0f}-{HEPA_MEDIA_CM2[1]:.0f} cm2 at "
            f"{v_media[1]:.1f}-{v_media[0]:.1f} cm/s, H13 media {HEPA_PA_AT_5CM_S:.0f} Pa at 5.3 cm/s: "
            f"{hp[1]:.0f}-{hp[0]:.0f} Pa (estimate, not published: measure it)")
    else:
        add("HEPA element, clean", hp * q_lpm / T3_LPM, variant.get("hepa_basis", ""))   # media: Darcy flow, drop ~ flow
    cv, crack = variant["check"]
    p1 = (P_PROVO_KPA + 1.0) / 100
    slpm = q_lpm * t3_std_factor()
    dp_cv = _cv_drop(cv, p1, slpm) * 1e5
    add("check valve, cracking", crack * 100, f"{crack:g} mbar ({crack / 68.95:.2f} psi): {variant.get('check_name', '')}")
    add("check valve, flow", dp_cv, f"Cv {cv:g} at {slpm:.0f} std L/min (Swagelok MS-06-84 gas equation)")
    add("exit into the hood", 1.0 * q_o, "K 1.0, the outside tube's velocity head (Idelchik 4-1)")
    return rows


def hepa_cap75(q_lpm: float = T3_LPM):
    """The Whatman HEPA-CAP 75's drop (mbar) at q_lpm: a power law through HEPA_CAP75's two points (air), and the
    same scaled by argon's viscosity (media flow is mostly viscous)."""
    (q1, p1), (q2, p2) = HEPA_CAP75
    n = math.log(q2 / q1) / math.log(p2 / p1)
    air = p1 * (q_lpm / q1) ** (1 / n)
    return air, air * MU_AR / MU_AIR


def gas_line():
    """FT-1T3's feed and exhaust at T3_LPM: velocities and pressure drops, the box's pressure lasing and in dwells,
    and what the regulator, flowmeter, solenoid and relief have to pass."""
    out = {}
    std = t3_std_factor()
    slpm = T3_LPM * std
    out["flow"] = dict(box_Lpm=T3_LPM, std_Lpm_Provo=round(slpm, 1), scfh_Provo=round(slpm / SCFH_LPM),
                       std_Lpm_sea_level=round(T3_LPM * (P_STD_KPA + 1) / P_STD_KPA * T_STD_K / T_BOX_K, 1),
                       scfh_sea_level=round(T3_LPM * (P_STD_KPA + 1) / P_STD_KPA * T_STD_K / T_BOX_K / SCFH_LPM))
    fd = _feed(T3_LPM)
    n_h, d_h = NOZZLE_HOLES
    rho_box = (P_PROVO_KPA + 1.0) * 1000 * 0.039948 / (8.314 * T_BOX_K)            # the jet and the holes both at Provo
    v_h = fd["m_dot"] / (rho_box * n_h * _area(d_h))
    out["feed"] = dict(id_mm=FEED_ID_MM, length_m=FEED_L_M, v_m_s=round(fd["v"], 1), Re=round(fd["re"]),
                       dp_friction_kPa=round(fd["dp_fr"] / 1000, 1), dp_fittings_kPa=round(fd["dp_k"] / 1000, 1),
                       jet_dynamic_Pa=round(_qd(fd["v"], fd["rho"])), holes_v_m_s=round(v_h, 1),
                       holes_dp_Pa=f"{K_HOLE[0] * _qd(v_h, rho_box):.0f}-{K_HOLE[1] * _qd(v_h, rho_box):.0f}")
    # the main solenoid: upstream at the regulator's pressure, or downstream of the flowmeter at about the line's
    p_reg = (P_PROVO_KPA + REG_PSIG * 6.895) / 100
    out["solenoid"] = dict(cv=SOLENOID_CV, upstream_drop_psi=round(_cv_drop(SOLENOID_CV, p_reg, slpm) * 14.504, 2),
                           downstream_drop_mbar=round(_cv_drop(SOLENOID_CV, (fd["p_line"] + fd["dp_fr"] + fd["dp_k"]) / 1e5,
                                                               slpm) * 1000))
    # the regulator's seat: the Cv that passes the flow cap from a cylinder at the changeover pressure (choked)
    p_co = (P_PROVO_KPA + REG_CHANGEOVER_PSIG * 6.895) / 100
    per_cv = _cv_slpm(1.0, p_co, p_co)
    out["regulator"] = dict(cv_min=round(CAP_SLPM / per_cv, 3), sr450d_slpm=round(REG_SR450D_CV * per_cv))
    # the flowmeter: G1b's air scale, and the flowmeter-regulators' 70 SCFH
    out["meter"] = dict(lasing=round(rmc_reading(T3_LPM)), purge=round(rmc_reading(PURGE_LPM)),
                        cap=round(rmc_reading(CAP_SLPM / std)), box_lo=round(_rmc_box_lpm(RMC["scale"][0]), 1),
                        box_hi=round(_rmc_box_lpm(RMC["scale"][1])),
                        acc_box=round(T3_LPM * RMC["acc_fs"] * RMC["scale"][1] / rmc_reading(T3_LPM), 1),
                        flowreg_box=round(FLOWREG_SCFH * SCFH_LPM / std))
    # exhaust budget and the box's pressure
    out["exhaust"] = {}
    for name, var in EXH_VARIANTS.items():
        rows = exhaust_budget(var)
        tot = sum(r["dp_Pa"] for r in rows) / 100
        crack = var["check"][1]
        flow_only = tot - crack
        hepa = next(r["dp_Pa"] for r in rows if r["element"].startswith("HEPA element")) / 100
        dwell = crack + flow_only * (T3_DWELL_LPM / T3_LPM) ** 2
        loaded = tot + hepa * (HEPA_LOADED - 1)
        out["exhaust"][name] = dict(rows=rows, lasing_mbar=round(tot, 1), lasing_loaded_mbar=round(loaded, 1),
                                    dwell_mbar=round(dwell, 1), flow_mbar=round(flow_only, 1),
                                    relief_from=round(loaded + RELIEF_MARGIN_MBAR, 1))
    out["hepa_cap75"] = tuple(round(x) for x in hepa_cap75())
    # a blocked exhaust: how fast the box rises at T3_LPM, and the flow a relief must pass
    rate = P_PROVO_KPA * 10 * (T3_LPM / 60) / GAS_L                                   # mbar/s
    out["blocked"] = dict(rise_mbar_s=round(rate), s_from_10_to_lift=round((DOOR_LIFT_MBAR - 10) / rate, 2))
    # the flow cap: a sharp orifice after the flowmeter, choked at the regulator's pressure, limits what a wide-open
    # needle valve (or a failed-open controller) can send, so the relief is sized for that and not for the cylinder
    cap = CAP_SLPM / 60000 * P_STD_KPA * 1000 * 0.039948 / (8.314 * T_STD_K)          # kg/s
    g_ = 5 / 3
    p0 = (P_PROVO_KPA + REG_PSIG * 6.895) * 1000
    flux = p0 * math.sqrt(g_ / (8.314 / 0.039948 * 294.0)) * (2 / (g_ + 1)) ** ((g_ + 1) / (2 * (g_ - 1)))
    d_or = math.sqrt(cap / (0.61 * flux) / (math.pi / 4)) * 1000
    out["cap"] = dict(slpm=CAP_SLPM, box_Lpm=round(CAP_SLPM / std), orifice_mm=round(d_or, 2))
    return out


CAP_SLPM = 100.0     # the flow cap: about 1.15 x the lasing flow in std L/min at sea level (85.7), so a meter set at
                     # Provo's 72.5 has room, and the relief sizes for ~120 L/min in the box (estimate)


def gas_lines(g):
    """Summary lines for gas_line()."""
    f, fd, so, rg, m = g["flow"], g["feed"], g["solenoid"], g["regulator"], g["meter"]
    L = ["FT-1T3's argon line at 86 L/min (2026-12-09; hand calculations, gas_line()):", "",
         f"- **The flow:** {f['box_Lpm']:.0f} L/min in the box is {f['std_Lpm_Provo']:.1f} std L/min ({f['scfh_Provo']} SCFH) "
         f"at Provo's {P_PROVO_KPA} kPa, or {f['std_Lpm_sea_level']:.1f} std L/min ({f['scfh_sea_level']} SCFH) at sea "
         "level (1 atm, 70 F). The CFD's argon is sea level's: at Provo the same velocity takes a sixth less argon and "
         "puts a sixth less shear on the bed.",
         f"- **The flowmeter:** the CGA-580 flowmeter-regulators stop at {FLOWREG_SCFH:.0f} SCFH of argon (about "
         f"{m['flowreg_box']} L/min in the box), so G1 (78595A5) stays on FT-0 and FT-1V and FT-1 takes a regulator and "
         f"a separate {RMC['name']} (G1b, {RMC['scale'][0]:.0f}-{RMC['scale'][1]:.0f} SCFH of air). It reads "
         f"**{m['lasing']} SCFH** at 86 L/min, {m['purge']} at the {PURGE_LPM:.0f} L/min purge and {m['cap']} at the cap; "
         f"its scale covers {m['box_lo']}-{m['box_hi']} L/min in the box, and its 2% of full scale is ±{m['acc_box']} "
         f"L/min. The {T3_DWELL_LPM:g} L/min dwell stays on G7's needle valve.",
         f"- **The regulator:** a seat of Cv {rg['cv_min']} passes the {CAP_SLPM:.0f} std L/min cap (choked) from a "
         f"cylinder at {REG_CHANGEOVER_PSIG:.0f} psig; Victor's SR450D (Cv {REG_SR450D_CV}) passes {rg['sr450d_slpm']}. "
         "G1b's Harris 25GX doesn't publish a Cv or a capacity: check it with Harris, or buy the SR450D.",
         f"- **The feed** (3/8 in. tube, Ø{fd['id_mm']:g} bore, {fd['length_m']:g} m, at about the box's pressure after the "
         f"needle valve): {fd['v_m_s']} m/s, Re {fd['Re']:,}; {fd['dp_friction_kPa']} kPa in friction and "
         f"{fd['dp_fittings_kPa']} kPa in the fittings, so the flowmeter's outlet sits about "
         f"{fd['dp_friction_kPa'] + fd['dp_fittings_kPa']:.0f} kPa over the box: fine for a regulator at {REG_PSIG:.0f} psig. "
         f"But the jet entering the nozzle's Ø10 plenum carries {fd['jet_dynamic_Pa']} Pa of dynamic pressure, about the "
         f"{fd['holes_dp_Pa']} Pa the {NOZZLE_HOLES[0]} Ø{NOZZLE_HOLES[1]:g} distributor holes drop "
         f"({fd['holes_v_m_s']} m/s): the holes facing the feed will pass more than their share.",
         f"- **The main solenoid** (8077K237, Cv {so['cv']}, max {SOLENOID_MAX_PSI:.0f} psi): {so['upstream_drop_psi']} psi "
         f"at {REG_PSIG:.0f} psig ahead of the flowmeter, but {so['downstream_drop_mbar']} mbar if it sits after the meter "
         "at the line's pressure. So it goes between the regulator and the flowmeter.",
         f"- **A blocked exhaust** raises the box {g['blocked']['rise_mbar_s']} mbar/s at 86 L/min: from +10 mbar to the "
         f"door's +{DOOR_LIFT_MBAR:.0f} in {g['blocked']['s_from_10_to_lift']} s, too fast for software. The relief (E6) "
         f"has to be passive and pass the most the feed can send: with a {g['cap']['orifice_mm']} mm orifice choked at "
         f"{REG_PSIG:.0f} psig after the flowmeter, {g['cap']['slpm']:.0f} std L/min (about {g['cap']['box_Lpm']} L/min in "
         f"the box) under +{RELIEF_MAX_MBAR:.0f} mbar, and it has to stay shut while lasing: set it at least "
         f"{RELIEF_MARGIN_MBAR:g} mbar over the box's lasing pressure with a loaded HEPA (the table below).",
         f"- **The HEPA element is the term no one publishes.** 9179K14's drop at 86 L/min is estimated from H13 media "
         "below; the one capsule HEPA found with a published curve (Whatman HEPA-CAP 75) drops about "
         f"{g['hepa_cap75'][0]} mbar for air and {g['hepa_cap75'][1]} for argon at this flow, which would open the relief. "
         "Measure the element on the bench at 86 L/min before the first T3 build (regulator, RMC-104, element, a "
         "manometer); over ~3 mbar, put two in parallel or use a bigger housing.", ""]
    rows = []
    for name, e in g["exhaust"].items():
        room = (f"+{e['relief_from']}-{RELIEF_MAX_MBAR:.0f}" if e["relief_from"] < RELIEF_MAX_MBAR else "none")
        rows.append(dict(exhaust=name, lasing_mbar=e["lasing_mbar"], loaded_HEPA_mbar=e["lasing_loaded_mbar"],
                         dwell_mbar=e["dwell_mbar"], flow_only_mbar=e["flow_mbar"], relief_setting_mbar=room))
    L += [f"The box's pressure over the room (door lifts at +{DOOR_LIFT_MBAR:.0f} mbar, relief below "
          f"+{RELIEF_MAX_MBAR:.0f}); 'bigger bores': {EXH_BIG_TEXT}:", "", md_table(rows, list(rows[0])), ""]
    first = next(iter(g["exhaust"]))
    L += [f"Exhaust, {first}, element by element at 86 L/min:", "", md_table(g["exhaust"][first]["rows"],
                                                                         ["element", "dp_Pa", "basis"])]
    return L


def argon_t3():
    """Argon a three-bar FT-1T3 build uses (PR 339 §10.2 re-derived), in the box's terms and in standard m3 at Provo,
    and the supply that implies."""
    t = T3_BUILD_H * 60                                               # min
    lasing = t * T3_LASING * T3_LPM / 1000
    between = t * (1 - T3_LASING) * T3_DWELL_LPM / 1000
    n100, lo, hi = purge_allowance_t3()
    purge_m3 = (round(lo) / 1000, round(hi) / 1000)
    cool = COOL_H * 60 * COOL_LPM / 1000
    std = t3_std_factor()
    rows = []

    def add(what, box_lo, box_hi, basis):
        rows.append(dict(item=what, box_m3=f"{box_lo:.2f}" if box_lo == box_hi else f"{box_lo:.2f}-{box_hi:.2f}",
                         std_m3_Provo=f"{box_lo * std:.2f}" if box_lo == box_hi else f"{box_lo * std:.2f}-{box_hi * std:.2f}",
                         basis=basis))

    add("lasing", lasing, lasing, f"{T3_LASING:.0%} of {T3_BUILD_H} h at {T3_LPM:g} L/min")
    add("between scans", between, between, f"{1 - T3_LASING:.0%} of {T3_BUILD_H} h at {T3_DWELL_LPM:g} L/min")
    add("build (PR 339's 'about 17 m3')", lasing + between, lasing + between, "the two above")
    add("purge to 100 ppm", *purge_m3, f"{n100:.2f} volume changes x {GAS_L:.1f} L x {MIXING_PENALTY[0]:g}-"
        f"{MIXING_PENALTY[1]:g}: the T3 bed has no purge CFD, so it keeps the pre-CFD allowance (the Ø40's CFD: "
        f"{purge()[-1]['argon_L_low'] / 1000:.2f}-{purge()[-1]['argon_L_high'] / 1000:.2f})")
    add("cool-down", cool, cool, f"{COOL_H:g} h at {COOL_LPM:g} L/min")
    tot = [lasing + between + pg + cool for pg in purge_m3]
    add("a build, start to safe-to-open", *tot, "the sum")
    s = [x * std for x in tot]
    cyl = f"{s[0] / CYLINDER_M3:.1f}-{s[1] / CYLINDER_M3:.1f}"
    if cyl.split("-")[0] == cyl.split("-")[1]:
        cyl = f"about {cyl.split('-')[0]}"
    scfh = T3_LPM * std / SCFH_LPM
    nb = (f"{DEWAR[1] / s[1]:.0f}", f"{DEWAR[1] / s[0]:.0f}")
    nb = f"about {nb[0]}" if nb[0] == nb[1] else f"{nb[0]}-{nb[1]}"
    note = (f"So a build takes {cyl} size-300 cylinders ({CYLINDER_M3:g} std m3 each): two on a manifold a build "
            f"(parts.csv G2b), or a {DEWAR[0]} liquid cylinder ({DEWAR[1]:g} std m3 of gas, {DEWAR[2]:.0f} SCFH continuous "
            f"against the {scfh:.0f} needed, {DEWAR[3]:g} %/day boil-off, about {DEWAR[1] * DEWAR[3] / 100:.1f} std m3 a "
            f"day standing) for {nb} builds; a liquid cylinder in the lab needs an "
            f"O2-deficiency check with EHS. At {ARGON_USD_PER_M3[0]:g}-{ARGON_USD_PER_M3[1]:g} $/std m3 "
            f"({ARGON_PRICE_BASIS}) a build's argon is ${s[0] * ARGON_USD_PER_M3[0]:.0f}-{s[1] * ARGON_USD_PER_M3[1]:.0f}: "
            f"about ${sum(s) / 2 * ARGON_USD_TYPICAL['industrial']:.0f} industrial and "
            f"${sum(s) / 2 * ARGON_USD_TYPICAL['UHP']:.0f} UHP on a university Airgas contract (analysis/argon/options.md).")
    return dict(rows=rows, note=note, std_m3=s, box_m3=tot)


def argon_options_t3() -> str:
    """Issue 426's gas options for the T3 (analysis/argon/options.py writes analysis/out/argon/options.json; run it
    after changing anything above). '' if it hasn't been run."""
    f = HERE / "analysis" / "out" / "argon" / "options.json"
    if not f.exists():
        return ""
    o = {r["key"]: r for r in json.loads(f.read_text())["opts"]}

    def m3(k):
        lo, hi = o[k]["m3"]
        return f"{lo:.1f}-{hi:.1f}"
    today = m3("A'")
    return (f"The count above runs {T3_LPM:g} L/min and drops to {T3_DWELL_LPM:g} L/min whenever the laser is off. "
            f"Issue 426's option table (analysis/out/argon/options.md) puts the same build at {today} std m3 as "
            f"ftctl runs it today (the full flow through the recoats), {m3('B')} at PR 397's 110 L/min, and "
            f"{m3('K')} with the recirculating loop (an option for steady use after the first print: a gas-tight "
            f"blower, a dryer, a 2 L/min bleed and O2-controlled make-up; parts.csv G11-G11m at qty 0, ftctl "
            f"Gas.loop).")


# --------------------------------------------------------------------------------------------------
# 2. Cost from parts.csv
# --------------------------------------------------------------------------------------------------
OPTIONS = ("FT0", "FT1", "FT1V")
PO_LIMIT = 3500.0   # BYU: a PO for a single-vendor order of $3,500 or more (capstone.byu.edu, read 2026-11-25); purchasing.byu.edu
                    # (read 2026-11-28): "Per-transaction limit: Up to $3,500", raises "will not be approved", split
                    # transactions prohibited, over $3,500 "Create a Workday requisition instead"
CARD_MONTH = (10000.0, 20000.0)  # BYU purchasing card monthly limits: individual card, department custodian card (2026-11-28)
ROUND_TO = 500.0    # Sterling (PR 294, 2026-12-09): "Update the BOM (round to the nearest $500)". Totals and group subtotals
                    # are reported rounded; purchase-order amounts stay exact, because the $3,500 limit applies to them.


def r500(x: float) -> int:
    """x rounded to the nearest ROUND_TO dollars (halves up)."""
    return int(math.floor(x / ROUND_TO + 0.5) * ROUND_TO)


def costs():
    """Per option: exact low/high totals, group subtotals, vendors at or over the PO limit and the card total; and the
    same totals rounded to the nearest ROUND_TO ('low_r', 'high_r', 'groups_r', 'card_total_r')."""
    rows = list(csv.DictReader(open(HERE / "parts.csv")))
    res = {}
    for opt in OPTIONS:
        lo = hi = 0.0
        by_vendor: dict[str, float] = {}
        many = 0.0     # #493: a row bought from several vendors, each its own order (L10w's loop parts): on cards
        groups: dict[str, list[float]] = {}
        for r in rows:
            q = float(r[opt] or 0)
            if not q:
                continue
            ul, uh = float(r["unit_low"]), float(r["unit_high"])
            lo += q * ul
            hi += q * uh
            g = groups.setdefault(r["group"], [0.0, 0.0])
            g[0] += q * ul
            g[1] += q * uh
            if r["part_number"] not in ("(labour)", "(labor)"):   # internal shop time is not a purchase
                if r["vendor"].startswith("various ("):
                    many += q * uh
                else:
                    by_vendor[r["vendor"]] = by_vendor.get(r["vendor"], 0.0) + q * uh
        po = {v: round(t) for v, t in by_vendor.items() if t >= PO_LIMIT}
        card = round(sum(t for v, t in by_vendor.items() if t < PO_LIMIT) + many)   # everything else goes on cards (high prices)
        res[opt] = dict(low=round(lo), high=round(hi), groups={k: (round(a), round(b)) for k, (a, b) in groups.items()},
                        po_vendors=po, card_total=card,
                        low_r=r500(lo), high_r=r500(hi), groups_r={k: (r500(a), r500(b)) for k, (a, b) in groups.items()},
                        card_total_r=r500(card))
    return rows, res


# --------------------------------------------------------------------------------------------------
# 3. Schedule: working days from the decision (day 0), low and high. Each task lists what it waits for.
#    Durations are vendor statements read on 2026-11-25/26 converted to working days, or estimates (marked).
# --------------------------------------------------------------------------------------------------
# Shop time per state from fab/ (FreeCAD CAM + PR 266's allowances; fab/out/hours.json, round 2). The early estimate
# uses the low hours (robot-shop.md's smaller allowances) at SHOP_H_PER_DAY[0]; the late one the full hours at
# SHOP_H_PER_DAY[1]. Shop hours a working day are an estimate: one machinist full time plus a student (8 h/day) or one
# person at most of a day (5 h/day). Parts are made in state order, so S1's parts are ready first.
SHOP_H_PER_DAY = (8.0, 5.0)


def shop_days(state):
    try:
        h = json.load(open(HERE / "fab" / "out" / "hours.json"))["by_state"][state]
        lo, hi = float(h["low"]), float(h["h"])
    except Exception:                       # fab/ not run: round 1's estimates
        lo, hi = dict(S1=3, S2=3, **{"FT-0": 6, "FT-1": 12, "FT-1V": 6}).get(state, 5), 15
    return (round(lo / SHOP_H_PER_DAY[0], 1), round(hi / SHOP_H_PER_DAY[1], 1)), (lo, hi)


def shop_tasks(upto):
    order = ["S1", "S2", "FT-0", "FT-1", "FT-1V"]
    out, prev = {}, ["McMaster stock and hardware"]
    for st in order[: order.index(upto) + 1]:
        d, (lo, hi) = shop_days(st)
        name = f"{st} parts made"
        out[name] = (d, list(prev), f"fab/out/hours.json: {lo:.1f}-{hi:.1f} shop h at {SHOP_H_PER_DAY[0]:g}-{SHOP_H_PER_DAY[1]:g} h a working day (estimate)")
        prev = [name]
    return out


COMMON = {
    # procurement (PCard orders go out on day 0)
    "used optics chain arrives": ((3, 8), [], "eBay windows to 84602 read 2026-11-27 (Nov 30-Dec 3) and LTL freight for the laser (estimate)"),
    "McMaster stock and hardware": ((1, 2), [], "McMaster: most orders arrive same or next day"),
    "safety parts and eyewear": ((2, 5), [], "Digi-Key in stock (D4NS-2CF 354, D4DS-K1 68, 2026-12-11) / Thorlabs LG1, LSS10N 'Today' / Uline 'ships today' (2026-12-12); every safety line on a card since the service barrier (parts.csv S9) left the kit (2026-12-13; #412 had it on a Workday requisition, 3-10 days)"),
    "O2 analyzers arrive": ((4, 10), [], "eBay window Dec 1-7 (Alpha Omega Series 3000, read 2026-11-27); Kele OX-6 lead time not read (estimate)"),
    "argon cylinder and regulator": ((2, 5), [], "estimate (gas supplier delivery; McMaster regulator next day)"),
    "RTC4 card + PC and software": ((3, 7), [], "eBay 366737163447 'Estimated between Wed, Dec 2 and Tue, Dec 8' (read 2026-11-27); lab PC with a PCIe slot"),
    "208/240 V circuit for the laser": ((3, 15), [], "estimate: a Physical Facilities work order, unless the room already has a 208/240 V outlet (check on day 0)"),
    # approvals, started on day 0 (unknown durations: estimates)
    "LSO registration and SOP": ((5, 15), [], "estimate: BYU's laser-safety pages need a login; start on day 0"),
    "EHS review (Al powder)": ((5, 15), [], "estimate: dust hazard analysis scope, start on day 0"),
}
def _t3_shop_h():
    """FT-1T3's 20 pieces alone (fab/out/hours.json by_state 'FT-1T3': low and expected hours), else PR 339 §4.1's
    40-60 h guess."""
    try:
        h = json.load(open(HERE / "fab" / "out" / "hours.json"))["by_state"]["FT-1T3"]
        return float(h["low"]), float(h["h"]), "fab/out/hours.json"
    except Exception:
        return 40.0, 60.0, "PR 339 §4.1, estimate"


T3_SHOP_H = _t3_shop_h()
T3_GAS_DAYS = (5, 10)        # the slowest part: the Dwyer RMC-104, "1 to 2 Weeks" (Global Test Supply, read 2026-12-09)
T3_GAS_BASIS = ("parts.csv G1b-G3b: the Dwyer RMC-104's '1 to 2 Weeks' (Global Test Supply, 2026-12-09); the regulator, "
                "fittings, second cylinder and manifold: estimate (stock items)")
BENCH = ((2, 4), ["used optics chain arrives", "RTC4 card + PC and software", "LSO registration and SOP", "safety parts and eyewear",
                  "S1 parts made", "208/240 V circuit for the laser"], "estimate")

# FT-1T3 (2026-12-09): FT-1's three-bar bed. Its first coupons still come off the Ø40 bed, which is kept as a hand swap;
# the T3 bed goes in after them, once its pieces, the outside wire EDM of its bore and the 86 L/min argon are in.
def t3_tasks():
    return {
        "T3 pieces made": ((round(T3_SHOP_H[0] / SHOP_H_PER_DAY[0], 1), round(T3_SHOP_H[1] / SHOP_H_PER_DAY[1], 1)),
                           ["FT-1 parts made"], f"parts.csv F2d: {T3_SHOP_H[0]:.0f}-{T3_SHOP_H[1]:.0f} shop h ({T3_SHOP_H[2]}) "
                           f"after FT-1's pieces, at {SHOP_H_PER_DAY[0]:g}-{SHOP_H_PER_DAY[1]:g} h a working day"),
        "T3 bore, wire EDM (outside)": ((6, 16), ["McMaster stock and hardware"],
                                        "estimate: the block's blank sawn and drilled for the wire (1 day), then a wire-EDM "
                                        "shop's 1-3 weeks for the bore and the overflow slot (fab/README.md: 4.7-7.8 h of "
                                        "wire; not quoted; parts.csv F1e)"),
        "argon for 86 L/min": (T3_GAS_DAYS, [], T3_GAS_BASIS),
        "T3 bed in, 86 L/min commissioning": ((1, 3), ["FIRST COUPONS", "T3 pieces made", "T3 bore, wire EDM (outside)",
                                                       "argon for 86 L/min"], "estimate: swap the bed, check the box's "
                                                       "pressure against the exhaust budget (fast_track.py gas_line()), heat"),
        "FIRST BARS": ((1, 2), ["T3 bed in, 86 L/min commissioning"],
                       "milestone: one build of three E8 blanks, 4.1 h with no dwell (PR 339 §10.2); 4.1-6.2 h with "
                       "the block 20 K under the plate, 5.5-10.9 h at 200 C (analysis/out/fea/thermal_t3.md)"),
    }


T3_TASKS = t3_tasks()

ALTERNATIVES = {
    "FT-0 single-track bench": {
        **COMMON, **shop_tasks("FT-0"),
        "enclosure arrives": ((3, 8), [], "estimate: distributor stock (Saginaw SCE-16EL1208SSLP, $694.24, stock not stated), ground"),
        "bench check of laser + scan head": BENCH,
        "assemble box, heater, gas": ((1, 2), ["FT-0 parts made", "enclosure arrives"], "estimate"),
        "purge and heat commissioning": ((1, 2), ["assemble box, heater, gas", "O2 analyzers arrive", "argon cylinder and regulator"], "estimate"),
        "FIRST TRACKS": ((1, 2), ["bench check of laser + scan head", "purge and heat commissioning", "EHS review (Al powder)"], "milestone"),
        "hand-spread single layers and pads": ((2, 4), ["FIRST TRACKS"], "estimate"),
    },
    "FT-1 purge-box LPBF (stages on one PO)": {
        **COMMON, **shop_tasks("FT-1"),
        "Zaber stages arrive (PO)": ((11, 20), [], "BYU PO 10-14 days (capstone.byu.edu) + Zaber X-LSM150B-E03 and X-VSR20A-E01 "
                                     "'Lead Time: 1-5 Days' (read 2026-12-09; Zaber: possibly longer until 2027-01-04 over the holidays) + transit"),
        "enclosure arrives": ((3, 8), [], "estimate: distributor stock, ground"),
        "bench check of laser + scan head": BENCH,
        "assemble mechanism in the box": ((3, 5), ["FT-1 parts made", "Zaber stages arrive (PO)", "enclosure arrives"], "estimate"),
        "purge and heat commissioning": ((1, 3), ["assemble mechanism in the box", "O2 analyzers arrive", "argon cylinder and regulator"], "estimate"),
        "interlock commissioning": ((1, 2), ["assemble mechanism in the box", "safety parts and eyewear"], "estimate"),
        "FIRST TRACKS": ((1, 2), ["bench check of laser + scan head", "purge and heat commissioning", "interlock commissioning", "EHS review (Al powder)"], "milestone"),
        "powder layers: dose, spread, pads": ((3, 5), ["FIRST TRACKS"], "estimate"),
        "FIRST COUPONS": ((2, 5), ["powder layers: dose, spread, pads"], "milestone"),
        **T3_TASKS,
    },
    "FT-1 purge-box LPBF (stages on PCards)": {
        **COMMON, **shop_tasks("FT-1"),
        "stages arrive (PCard)": ((3, 10), [], "Zaber X-LSM150B-E03 'Lead Time: 1-5 Days' (read 2026-12-09; possibly longer until "
                                  "2027-01-04 over the holidays) + transit; Thorlabs MTS50/M-Z8 + KDC101 'Available: Today'"),
        "enclosure arrives": ((3, 8), [], "estimate: distributor stock, ground"),
        "bench check of laser + scan head": BENCH,
        "assemble mechanism in the box": ((3, 5), ["FT-1 parts made", "stages arrive (PCard)", "enclosure arrives"], "estimate"),
        "purge and heat commissioning": ((1, 3), ["assemble mechanism in the box", "O2 analyzers arrive", "argon cylinder and regulator"], "estimate"),
        "interlock commissioning": ((1, 2), ["assemble mechanism in the box", "safety parts and eyewear"], "estimate"),
        "FIRST TRACKS": ((1, 2), ["bench check of laser + scan head", "purge and heat commissioning", "interlock commissioning", "EHS review (Al powder)"], "milestone"),
        "powder layers: dose, spread, pads": ((3, 5), ["FIRST TRACKS"], "estimate"),
        "FIRST COUPONS": ((2, 5), ["powder layers: dose, spread, pads"], "milestone"),
        **T3_TASKS,
    },
    "FT-1V same, in a stock vacuum chamber": {
        **COMMON, **shop_tasks("FT-1V"),
        "Zaber stages arrive (PO)": ((11, 20), [], "BYU PO + Zaber 1-5 days + transit"),
        "chamber frame and plates arrive (PO)": ((11, 16), [], "Ideal Vacuum P107540 frame and P108171 plates 'Available now' (2026-11-25) + BYU PO + LTL"),
        "pump, KF parts, Pirani": ((2, 7), [], "McMaster 4396K21 next day, or used IDP-3 (eBay window Dec 2-8, read 2026-11-27)"),
        "bench check of laser + scan head": BENCH,
        "assemble mechanism in the chamber": ((3, 6), ["FT-1V parts made", "Zaber stages arrive (PO)", "chamber frame and plates arrive (PO)"], "estimate"),
        "leak check, pump-purge, heat": ((2, 4), ["assemble mechanism in the chamber", "pump, KF parts, Pirani", "O2 analyzers arrive", "argon cylinder and regulator"], "estimate"),
        "interlock commissioning": ((1, 2), ["assemble mechanism in the chamber", "safety parts and eyewear"], "estimate"),
        "FIRST TRACKS": ((1, 2), ["bench check of laser + scan head", "leak check, pump-purge, heat", "interlock commissioning", "EHS review (Al powder)"], "milestone"),
        "powder layers: dose, spread, pads": ((3, 5), ["FIRST TRACKS"], "estimate"),
        "FIRST COUPONS": ((2, 5), ["powder layers: dose, spread, pads"], "milestone"),
    },
}


def forward(tasks):
    done: dict[str, tuple[float, float, float, float]] = {}

    def finish(name):
        if name in done:
            return done[name]
        (dl, dh), deps, _ = tasks[name]
        sl = max((finish(d)[2] for d in deps), default=0)
        sh = max((finish(d)[3] for d in deps), default=0)
        done[name] = (sl, sh, sl + dl, sh + dh)
        return done[name]

    for n in tasks:
        finish(n)
    return done


def schedule():
    out = {}
    for alt, tasks in ALTERNATIVES.items():
        out[alt] = forward(tasks)
    return out


def gantt(sched):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    alts = list(sched)
    # the axis runs to the latest finish plus room for its label, in whole weeks, at least 12 weeks
    end = max(60, 5 * (int(max(v[3] for a in alts for v in sched[a].values()) / 5 + 0.999) + 2))
    fig, axes = plt.subplots(len(alts), 1, figsize=(11.5, 2.6 + 0.36 * sum(len(sched[a]) for a in alts)),
                             gridspec_kw=dict(height_ratios=[len(sched[a]) for a in alts]))
    for ax, alt in zip(axes, alts):
        tasks = ALTERNATIVES[alt]
        names = sorted(sched[alt], key=lambda n: (sched[alt][n][2], sched[alt][n][3]))
        for i, n in enumerate(names):
            sl, sh, fl, fh = sched[alt][n]
            milestone = n.isupper()
            approval = n in ("LSO registration and SOP", "EHS review (Al powder)")
            color = "#b2182b" if milestone else ("#999999" if approval else "#2166ac")
            ax.barh(i, fl - sl, left=sl, color=color, alpha=0.9, height=0.55)
            ax.barh(i, fh - fl, left=fl, color=color, alpha=0.30, height=0.55)
            if milestone:
                ax.text(fh + 0.4, i, f"{fl / 5:.1f}-{fh / 5:.1f} wk", va="center", fontsize=8, color=color, weight="bold")
        ax.set_yticks(range(len(names)))
        ax.set_yticklabels(names, fontsize=7.5)
        ax.invert_yaxis()
        ax.set_xlim(0, end)
        ax.set_xticks(range(0, end + 1, 5))
        ax.set_xticklabels([f"{d // 5}" for d in range(0, end + 1, 5)], fontsize=8)
        ax.axvspan(15, 30, color="#4daf4a", alpha=0.06)
        ax.set_title(alt, fontsize=9.5, loc="left")
        ax.grid(axis="x", color="#dddddd", lw=0.6)
        ax.set_axisbelow(True)
    axes[-1].set_xlabel("weeks from the decision (5 working days a week); dark = earliest, light = up to the late estimate; "
                        "green band = 3-6 weeks", fontsize=8)
    fig.suptitle("Fast-track alternatives: forward-pass schedule (estimates; approvals grey, milestones red)", fontsize=10.5)
    fig.tight_layout(rect=(0, 0, 1, 0.985))
    fig.savefig(IMG / "gantt.png", dpi=130, bbox_inches="tight")
    plt.close(fig)


def layout():
    """To-scale side section of FT-1 (x along the box's 16 in axis, z up, mm). A sketch for agreeing the layout,
    not a model: sizes are from the parts' listings where known and marked estimates otherwise."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Polygon, Circle

    L, H = BOX_IN[0] * 25.4, BOX_IN[2] * 25.4        # 406 x 203 mm inside
    wall = 2.0
    deck_t = DECK_T_MM
    standoff = STANDOFF["L_mm"]
    block_w, block_h = WELL_BLOCK_MM[0], WELL_BLOCK_MM[2]
    cx = L / 2
    block_z0 = deck_t + standoff
    bed_z = BED_Z_MM
    plate_stack = 18.0                                    # 12 mm heater plate + 6 mm substrate disc
    lens_wd = 300.0                                       # LINOS f = 254 mm working distance (estimate; check the lens)
    lens_z0 = bed_z + lens_wd
    win_z = H
    fig, ax = plt.subplots(figsize=(9.5, 8.6))

    def box(x, z, w, h, fc, ec="k", lw=0.8, ls="-", a=1.0, label=None, fs=7, lx=None, lz=None, ha="center"):
        ax.add_patch(Rectangle((x, z), w, h, fc=fc, ec=ec, lw=lw, ls=ls, alpha=a))
        if label:
            ax.text(lx if lx is not None else x + w / 2, lz if lz is not None else z + h / 2, label, fontsize=fs,
                    ha=ha, va="center")

    # stainless box (on its back: the hinged door is the lid)
    box(-wall, -wall, L + 2 * wall, wall, "#9aa5b1")
    box(-wall, 0, wall, H, "#9aa5b1")
    box(L, 0, wall, H, "#9aa5b1")
    box(-wall, H, cx - 32 + wall, wall, "#9aa5b1")
    box(cx + 32, H, L - cx - 32 + wall, wall, "#9aa5b1")
    ax.text(L - 4, H - 50, "16 x 12 x 8 in 304 box,\nlid = its hinged door", fontsize=7, ha="right")
    # window and ring clamp, cover slide
    box(cx - 25.4, H - 4.8, 50.8, 9.53, "#cfe8ff", label=None)
    box(cx - 38, H + wall, 76, 8, "#c9c9c9", label="window ring", fs=6.5)
    box(cx - 28, H - 14, 56, 1.5, "#e6f3ff")
    ax.text(cx + 40, H - 14, "cover slide", fontsize=6.5, va="center")
    # deck, standoffs, well block, plate
    box(8, 0, L - 16, deck_t, "#c7ccd1", label="deck plate (6061, 10 mm)", fs=6.5, lx=70)
    for dx in (-30, 30):
        box(cx + dx - 3.2, deck_t, 6.4, standoff, "#f2e6c9")
    box(cx - block_w / 2, block_z0, (block_w - PLATE_D_MM) / 2, block_h, "#e8a87c")
    box(cx + PLATE_D_MM / 2, block_z0, (block_w - PLATE_D_MM) / 2, block_h, "#e8a87c")
    ax.text(cx - block_w / 2 - 3, block_z0 + block_h / 2, "well block\n200 °C", fontsize=6.5, ha="right", va="center")
    box(cx - PLATE_D_MM / 2 + 0.2, bed_z - plate_stack, PLATE_D_MM - 0.4, 6, "#d0d0d0")
    box(cx - PLATE_D_MM / 2 + 0.2, bed_z - plate_stack - 12 + 6, PLATE_D_MM - 0.4, 12, "#e8a87c")
    ax.text(cx + block_w / 2 + 3, bed_z - 4, "Ø40 plate + substrate, 200 °C", fontsize=6.5, va="center")
    for dx in (-12, 12):
        box(cx + dx - 3.2, bed_z - plate_stack - 12 - standoff + 6, 6.4, standoff, "#f2e6c9")
    # rod, gland, stage below
    rod_top = bed_z - plate_stack - 12 - standoff + 6
    box(cx - 5, -120, 10, rod_top + 120, "#b0b7bf")
    box(cx - 22, -wall - 10, 44, 10, "#c7ccd1", label="rod O-ring gland", fs=6.5, lx=cx + 26, ha="left")
    box(cx - 40, -205, 80, 70, "#5b7fb5", label="Zaber X-VSR20A\n(20 mm, outside)", fs=6.5)
    box(cx - 30, -135, 60, 15, "#7f9cc9")
    # recoater stage (behind the section plane) and hopper-blade
    box(30, deck_t + 2, 330, 26, "#5b7fb5", ls="--", a=0.35)
    ax.annotate("Zaber X-LSM150B recoater stage\n(behind the well, under a shield;\nits arm reaches over the bed)", xy=(80, deck_t + 20),
                xytext=(-185, -70), fontsize=6.5, arrowprops=dict(arrowstyle="->", lw=0.6))
    hx = cx - PLATE_D_MM / 2 - 38
    ax.add_patch(Polygon([(hx, bed_z + 45), (hx + 30, bed_z + 45), (hx + 18, bed_z + 6), (hx + 12, bed_z + 6)],
                         closed=True, fc="#d9d9d9", ec="k", lw=0.8))
    box(hx + 21, bed_z, 3, 7, "#333333")
    ax.text(hx + 15, bed_z + 52, "hopper + silicone-cord blade\n(moves with the stage)", fontsize=6.5, ha="center")
    ax.annotate("", xy=(hx + 70, bed_z + 30), xytext=(hx + 35, bed_z + 30), arrowprops=dict(arrowstyle="->", lw=0.8))
    # overflow cup
    box(cx + block_w / 2 + 6, deck_t, 30, 45, "#eeeeee")
    ax.annotate("overflow cup", xy=(cx + block_w / 2 + 21, deck_t + 30), xytext=(cx + 95, 25), fontsize=6.5,
                arrowprops=dict(arrowstyle="->", lw=0.6))
    # gas
    box(0, bed_z + 2, 40, 5, "#9ecae1")
    ax.annotate("argon slot nozzle\n45 x 4 mm, 2.5 m/s", xy=(40, bed_z + 4.5), xytext=(12, bed_z + 105), fontsize=6.5,
                arrowprops=dict(arrowstyle="->", lw=0.6))
    ax.annotate("", xy=(cx + 60, bed_z + 6), xytext=(45, bed_z + 6), arrowprops=dict(arrowstyle="->", color="#3182bd", lw=1.2))
    box(L - 2, bed_z - 6, 16, 14, "#c9c9c9")
    ax.text(L + 18, bed_z + 40, "exhaust -> HEPA ->\ncheck valve (+5-10 mbar)\n-> building exhaust", fontsize=6.5, va="center")
    # fan on the box
    ax.add_patch(Circle((L + 30, -40), 24, fc="#eeeeee", ec="k", lw=0.8))
    ax.text(L + 30, -40, "fan on\nthe box", fontsize=6, ha="center", va="center")
    # optics: lens, head, collimator, beam tube, beam cone
    box(cx - 60, lens_z0, 120, 62, "#7d7d7d", label="LINOS f = 254 mm", fs=6.5)
    box(cx - 70, lens_z0 + 62, 140, 120, "#4d4d4d", label="", fs=6.5)
    ax.text(cx, lens_z0 + 122, "hurrySCAN 25", fontsize=7, ha="center", va="center", color="white")
    box(cx + 70, lens_z0 + 110, 90, 26, "#999999", label="collimator <- fibre", fs=6.5)
    box(cx - 30, H + wall + 8, 60, lens_z0 - H - wall - 8, "#eeeeee", a=0.6)
    ax.text(cx + 34, (H + lens_z0) / 2, "beam tube\n(interlocked)", fontsize=6.5, va="center")
    ax.add_patch(Polygon([(cx - 10, lens_z0), (cx + 10, lens_z0), (cx + PLATE_D_MM / 2, bed_z), (cx - PLATE_D_MM / 2, bed_z)],
                         closed=True, fc="#ff6b6b", ec="none", alpha=0.35))
    # T-slot frame
    for x in (-60, L + 60 - 20):
        box(x, -wall, 20, lens_z0 + 200, "#b9c0c7", a=0.6)
    box(-60, lens_z0 + 182, L + 140, 20, "#b9c0c7", a=0.6, label="T-slot frame (head height set by the lens working distance)", fs=6.5)
    # dimensions
    ax.annotate("", xy=(-90, bed_z), xytext=(-90, lens_z0), arrowprops=dict(arrowstyle="<->", lw=0.6))
    ax.text(-95, (bed_z + lens_z0) / 2, f"~{lens_wd:.0f} mm\nworking\ndistance\n(estimate)", fontsize=6.5, ha="right", va="center")
    ax.annotate("", xy=(-30, bed_z), xytext=(-30, H), arrowprops=dict(arrowstyle="<->", lw=0.6))
    ax.text(-34, (bed_z + H) / 2, f"{H - bed_z:.0f} mm\nbed to window", fontsize=6.5, ha="right", va="center")
    ax.plot([-60, L + 60], [bed_z, bed_z], color="#999999", lw=0.5, ls=":")
    ax.set_xlim(-190, L + 150)
    ax.set_ylim(-215, lens_z0 + 215)
    ax.set_aspect("equal")
    ax.set_xlabel("mm")
    ax.set_title("FT-1 purge-box LPBF: side section, to scale (sketch, not a model)", fontsize=10)
    fig.tight_layout()
    fig.savefig(IMG / "ft1-section.png", dpi=140)
    plt.close(fig)
    return dict(bed_z=bed_z, bed_to_window=H - bed_z, lens_z0=lens_z0, overall_height_mm=lens_z0 + 200 + 205)


def md_table(rows, cols):
    head = "| " + " | ".join(cols) + " |\n|" + "---|" * len(cols) + "\n"
    return head + "".join("| " + " | ".join(str(r[c]) for c in cols) + " |\n" for r in rows)


def main():
    OUT.mkdir(exist_ok=True)
    IMG.mkdir(exist_ok=True)
    lines = ["# fast_track.py output", ""]
    p = purge()
    lines += [f"Box {BOX_IN[0]} x {BOX_IN[1]} x {BOX_IN[2]} in: {BOX_L:.1f} L, gas volume ~{GAS_L:.1f} L; purge at {PURGE_LPM:.0f} L/min.", "",
              md_table(p, list(p[0]))]
    b = build_time_and_gas()
    lines += ["Build time, argon and powder:", "", md_table(b, list(b[0]))]
    h = heat()
    lines += ["Heat budget at 200 °C (well block + plate on Macor standoffs):", "", md_table([h], list(h))]
    o = optics()
    lines += ["Optics (f = 254 mm, M2 1.1):", "", md_table(o, list(o[0]))]
    g = gas_line()
    lines += gas_lines(g)
    at3 = argon_t3()
    lines += ["FT-1T3's argon a build (PR 339 §10.2, re-derived; 'box' = volume at the box's pressure and 25 C, 'std' = "
              "1 atm and 70 F, what cylinder contents are quoted in):", "", md_table(at3["rows"], list(at3["rows"][0])),
              at3["note"], ""]
    ao = argon_options_t3()
    if ao:
        lines += [ao, ""]
    rows, c = costs()
    lines += [f"Cost by alternative (parts.csv), rounded to the nearest ${ROUND_TO:,.0f} (each line on its own, so the "
              "groups need not add up to the total; exact sums in out/costs.csv):", ""]
    for opt, v in c.items():
        m = v["groups"].get("Monitoring", (0, 0))
        lines.append(f"- **{opt}**: ${v['low_r']:,}-{v['high_r']:,} (without the monitoring group: "
                     f"${r500(v['low'] - m[0]):,}-{r500(v['high'] - m[1]):,}); "
                     f"vendors at or over ${PO_LIMIT:,.0f} (PO, exact): "
                     + (", ".join(f"{k} (${t:,})" for k, t in v["po_vendors"].items()) or "none")
                     + f"; on cards (every other vendor, high prices): ${v['card_total_r']:,}, "
                     + f"{v['card_total'] / CARD_MONTH[0]:.1f}x one card's ${CARD_MONTH[0]:,.0f} monthly limit "
                     + f"({v['card_total'] / CARD_MONTH[1]:.1f}x a department custodian card's ${CARD_MONTH[1]:,.0f})")
        for gname, (a, bb) in v["groups_r"].items():
            lines.append(f"  - {gname}: ${a:,}-{bb:,}")
    with open(OUT / "costs.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["option", "group", "low_usd", "high_usd", f"low_usd_nearest_{ROUND_TO:.0f}", f"high_usd_nearest_{ROUND_TO:.0f}"])
        for opt, v in c.items():
            for gname, (a, bb) in v["groups"].items():
                w.writerow([opt, gname, a, bb, *v["groups_r"][gname]])
            w.writerow([opt, "TOTAL", v["low"], v["high"], v["low_r"], v["high_r"]])
    s = schedule()
    lines += ["", "Milestones (working days -> weeks):", ""]
    sched_rows = []
    for alt, d in s.items():
        for n, (sl, sh, fl, fh) in d.items():
            sched_rows.append(dict(alternative=alt, task=n, start_low_d=sl, start_high_d=sh, finish_low_d=fl, finish_high_d=fh,
                                   basis=ALTERNATIVES[alt][n][2]))
            if n.isupper():
                lines.append(f"- {alt}: {n} at {fl:.0f}-{fh:.0f} working days = {fl / 5:.1f}-{fh / 5:.1f} weeks")
    # sensitivity: shop hours a working day against FT-1's first coupons (stages on PCards)
    global SHOP_H_PER_DAY
    keep, alt = SHOP_H_PER_DAY, "FT-1 purge-box LPBF (stages on PCards)"
    lines += ["", f"Shop throughput against {alt}: FIRST COUPONS and FIRST BARS (early with the low hours, late with the "
              "full hours):", ""]
    for hpd in (5.0, 8.0, 12.0):
        SHOP_H_PER_DAY = (hpd, hpd)
        tasks = dict(ALTERNATIVES[alt])
        tasks.update(shop_tasks("FT-1"))
        tasks.update(t3_tasks())
        res = forward(tasks)
        fl, fh = res["FIRST COUPONS"][2:]
        bl, bh = res["FIRST BARS"][2:]
        lines.append(f"- {hpd:g} shop h a working day: coupons {fl / 5:.1f}-{fh / 5:.1f} weeks, bars {bl / 5:.1f}-{bh / 5:.1f} weeks")
    SHOP_H_PER_DAY = keep
    with open(OUT / "schedule.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(sched_rows[0]))
        w.writeheader()
        w.writerows(sched_rows)
    for name, data in (("purge", p), ("build", b), ("optics", o)):
        with open(OUT / f"{name}.csv", "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)
    (OUT / "summary.md").write_text("\n".join(lines) + "\n")
    gantt(s)
    lay = layout()
    lines.append(f"\nLayout sketch: bed {lay['bed_z']:.0f} mm above the box floor, {lay['bed_to_window']:.0f} mm below the window; "
                 f"lens {lay['lens_z0']:.0f} mm above the floor; overall ~{lay['overall_height_mm']:.0f} mm with the stage below.")
    (OUT / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
