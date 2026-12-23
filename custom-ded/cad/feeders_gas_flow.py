"""Powder-flow checks for CuDED-1's feeders (issue 518): the heel each hopper leaves, the mass-flow hopper angle,
and the speed and bends of the powder lines.

No CadQuery here, so `checks.py` and the subsystem report can call it cheaply. Every number has a source in
`SRC_FLOW`, comes from the formulas below, or is labeled an estimate.

The heel is the powder that stays in a feeder when it can no longer feed. A disc feeder leaves three kinds:

1. **Wall heel.** Powder rests on a hopper wall whose slope from the horizontal (beta = 90 deg - cone half-angle) is
   at or below the powder's wall friction angle. It forms a wedge between the wall and a free surface rising from
   the outlet edge at the drained angle of repose. A flat-bottomed hopper keeps the whole annulus. A cone steeper
   than the wall friction keeps nothing.
2. **Disc heap.** The heap the outlet leaves on the disc: a cylinder the outlet's size and as tall as the
   outlet-to-disc gap, plus a skirt at the angle of repose.
3. **Line holdup.** Powder in flight in the hoses, Y mixer and splitter, about 0.03 g at 2 g/min and 1 s transit
   (model, below). The gas purge at the end of a run clears it.

The tail is the powder still in the outlet tube when the hopper runs dry. It feeds out, but at a falling rate, so
it is reported apart from the heel.

Run:  python custom-ded/cad/feeders_gas_flow.py          # prints the heel table and the line checks
"""
from __future__ import annotations

import math

SRC_FLOW = {
    "bulk": "custom-ded/design/architecture.md section 4: CuNi and NAB powder packs at about 4.2-4.5 g/cm3 apparent "
            "density (PR 245 survey's vendor questions)",
    "repose": "Uhlmann et al. 2024, Materials 17, 3396, https://doi.org/10.3390/ma17143396 (via custom-ded/lab-fit/"
              "feedstock.md section 3): angle of repose 20.1 deg for the gas-atomized Cu-alloy reference, 13.7 deg "
              "for ultrasonically atomized powder",
    "jenike": "Arnold and McLean 1976, Powder Technology 13, 255-260, https://doi.org/10.1016/0032-5910(76)85011-5: "
              "approximation to Jenike's conical mass-flow boundary",
    "study_heel": "custom-ded/lab-fit/feedstock_use.py HEEL_G = 30 g per hopper (estimate; no vendor publishes a "
                  "minimum charge)",
    "lot": "custom-ded/design/architecture.md section 4: the atomizer's 0.5 kg lots, 110-120 mL",
    "timmons": "Timmons, Nasiri, Bishop 2025, J. Manuf. Mater. Process. 9, 147, https://doi.org/10.3390/jmmp9050147: "
               "gas-atomized Al-Si bronze C64200, apparent density 4.45 g/cm3, tap 4.55 g/cm3",
    "lanzerstorfer": "Lanzerstorfer 2025, Int. J. Adv. Manuf. Technol. 136, 5427-5435, "
                     "https://doi.org/10.1007/s00170-025-15175-w, fig. 8 (read by eye): wall friction of gas-atomized "
                     "316L, CoCr and tool-steel powders on 304 stainless, about 29 deg at 240 Pa, 20-23 deg at 2 kPa",
    "wassgren": "Wassgren, Powder Storage and Flow (Purdue notes, 2024), section 9.1, eq. 9.1, "
                "https://engineering.purdue.edu/~wassgren/notes/Powder_Storage_and_Flow_Wassgren.pdf: the same "
                "Arnold-McLean fit, with 3 deg of margin for cones",
    "metco_twin": "Oerlikon Metco Twin 150-LC data sheet DSE-0122.2 (2022), https://www.metcojoiningcladding.com/"
                  "ecoma/files/DSE-0122_Twin150-LC_EN.pdf: disc grooves 2 x 0.3 to 16 x 3.2 mm; for <= 5 g/min a "
                  "3.5 x 0.3 mm groove; suction and spreader heights -0.2 to +1.5 mm over the disc; 0.2-10 rpm",
    "nist_ar": "NIST Chemistry WebBook, argon isotherm at 20 C, 1.01-6.01 bar, https://webbook.nist.gov/cgi/fluid.cgi?"
               "ID=C7440371&Type=IsoTherm&T=20&PLow=1.01325&PHigh=6.01325&PInc=0.5&TUnit=C&PUnit=bar&DUnit=kg%2Fm3"
               "&VisUnit=uPa*s, read 2026-12-17: 1.6618 kg/m3 and 22.307 uPa s at 1.0132 bar",
    "swagelok_cv": "Swagelok Valve Sizing Technical Bulletin MS-06-84 rev 4, https://www.swagelok.com/downloads/"
                   "webcatalogs/EN/MS-06-84.pdf, read 2026-12-17: low pressure drop gas flow q = N2 Cv p1 "
                   "(1 - 2 dp / 3 p1) sqrt(dp / (p1 Gg T1)), N2 = 6950 for std L/min, bar abs and K",
    "asco_cv": "ASCO Series 8262/8263 catalog p. 32, row 8262H022 (construction ref 4): 1/4 NPT, 5/32 in. orifice, "
               "Cv 0.52, https://s3.amazonaws.com/s3.supplyhouse.com/product_files/Asco-RedHat-8262H202-240V-"
               "Submittal-Sheet.pdf, read 2026-12-17",
    "gt350_flow": "ESAB/Victor Gas Equipment catalog 2023 p. 2-38, GT350 two-stage flow chart (Cv 0.149), "
                  "https://cdn.shopify.com/s/files/1/2778/4524/files/Victor-ESAB_GasEquipment_Section_catalog-2023.pdf,"
                  " read by eye 2026-12-17: the 60 psig curve holds about 56 psig at 500 SCFH of air",
    "dwyer_rmc": "Dwyer Rate-Master spec sheet, RMC range chart (104: 40-400 SCFH air, 105: 60-600 SCFH air) and "
                 "process connection 1/2 in. female NPT, https://assets.omega.com/spec/RM-Series_spec.pdf; manual: "
                 "inlet at the bottom rear, outlet at the top rear, piping at least 1/2 in. IPS, "
                 "https://assets.omega.com/manuals/RM-Series_manual.pdf; both read 2026-12-17",
    "smc_fittings": "SMC KQ2 catalog pp. 2.1-13, 2.1-14, 2.1-22 and 2.1-27 (KQ2H, KQ2L, KQ2T, KQ2E and KQ2LE), "
                    "https://content2.smcetech.com/pdf/KQ2.pdf; SMC Series TU min. bend radius 15 mm (TU0604) and "
                    "27 mm (TU1065), https://content2.smcetech.com/pdf/TU.pdf, read 2026-12-17",
    "gas_budget": "custom-ded/design/out/gas-budget.md: one purge to 100 ppm at 100 L/min, purges at 100-200 L/min, "
                  "deposition at 25 L/min",
}

# Powder properties: (low, expected, high) with the source key or "estimate".
POWDER = {
    # low: the PR 245 survey's 4.2; expected: measured apparent density of a gas-atomized Cu-Al-Si bronze; high:
    # an NAB tap-density estimate (4.6-5.1 g/cm3 tapped, estimate)
    "bulk_g_cm3": ((4.2, 4.45, 4.7), "bulk, timmons (4.7: estimate)"),
    # drained angle of repose: 20.1 deg measured for the gas-atomized reference; the ultrasonic powder's 13.7 deg is
    # the low end; 35 deg is a conservative high for a satellited or moist lot (estimate)
    "repose_deg": ((13.7, 20.1, 35.0), "repose (35 deg high: estimate)"),
    # wall friction of gas-atomized metal powder on stainless at the 0.2-2 kPa of a small hopper (measured)
    "wall_friction_deg": ((20.0, 25.0, 30.0), "lanzerstorfer"),
    # effective angle of internal friction of a free-flowing spherical powder: estimate 30-40 deg
    "delta_deg": ((30.0, 35.0, 40.0), "estimate"),
}


def p(key, which=1):
    return POWDER[key][0][which]


# ------------------------------------------------------------------------------------------------ hopper physics
CONE_MARGIN_DEG = 3.0   # wassgren: design a cone 3 deg steeper than the limit


def mass_flow_half_angle(phi_w_deg, delta_deg):
    """Largest cone half-angle (from vertical) that still gives mass flow (Arnold and McLean 1976), before the
    3 deg margin."""
    sd = math.sin(math.radians(delta_deg))
    a = math.degrees(math.acos((1 - sd) / (2 * sd)))
    b = phi_w_deg + math.degrees(math.asin(math.sin(math.radians(phi_w_deg)) / sd))
    return 90.0 - 0.5 * a - 0.5 * b


def wall_heel_mm3(R, r0, theta_deg, repose_deg, phi_w_deg, margin_deg=5.0, stirrer_gap=None):
    """Powder left on a cone (half-angle theta from vertical; 90 = flat bottom) of top radius R over an outlet of
    radius r0. Zero if the wall is steeper than the wall friction angle plus a margin. A stirrer that sweeps a flat
    bottom leaves only the layer under its blades (stirrer_gap, mm)."""
    beta = 90.0 - theta_deg
    if beta > phi_w_deg + margin_deg:
        return 0.0
    if stirrer_gap is not None:
        return math.pi * (R * R - r0 * r0) * stirrer_gap
    k = max(0.0, math.tan(math.radians(repose_deg)) - math.tan(math.radians(beta)))
    integral = (R ** 3 - r0 ** 3) / 3.0 - r0 * (R * R - r0 * r0) / 2.0
    return 2.0 * math.pi * k * integral


def disc_heap_mm3(r0, gap, repose_deg):
    """Heap under an outlet of radius r0 standing `gap` above the disc: a cylinder plus a skirt at the angle of
    repose, V = pi g (r0^2 + r0 s + s^2 / 3) with s = g / tan(repose)."""
    if gap <= 0:
        return 0.0
    s = gap / math.tan(math.radians(repose_deg))
    return math.pi * gap * (r0 * r0 + r0 * s + s * s / 3.0)


def cone_volume_mm3(R, r0, theta_deg):
    if theta_deg >= 89.9:
        return 0.0
    h = (R - r0) / math.tan(math.radians(theta_deg))
    return math.pi * h * (R * R + R * r0 + r0 * r0) / 3.0


def heel(hopper, which=1):
    """Heel of one hopper for the powder case `which` (0 low, 1 expected, 2 high property values; the repose and
    wall-friction values that leave the most powder are paired as the high case).

    hopper: dict with R (cylinder radius, mm), r0 (outlet radius), theta (cone half-angle from vertical, deg;
    90 = flat bottom), gap (outlet to disc, mm), tube (outlet tube length, mm), vol_ml (rated volume), and
    optional stirrer_gap (mm) and shoe_r (bore radius of a fixed shoe around the outlet, mm)."""
    rho = p("bulk_g_cm3", which) / 1000.0                       # g/mm3
    rep = p("repose_deg", which)
    phw = p("wall_friction_deg", which)
    wall = wall_heel_mm3(hopper["R"], hopper["r0"], hopper["theta"], rep, phw,
                         stirrer_gap=hopper.get("stirrer_gap"))
    heap = disc_heap_mm3(hopper["r0"], hopper["gap"], rep)
    if hopper.get("shoe_r"):              # a fixed shoe around the outlet caps the heap at its bore
        heap = min(heap, math.pi * hopper["shoe_r"] ** 2 * hopper["gap"])
    tail = math.pi * hopper["r0"] ** 2 * hopper.get("tube", 0.0)
    theta_mf = mass_flow_half_angle(phw, p("delta_deg", which))
    return {"wall_g": wall * rho, "heap_g": heap * rho, "heel_g": (wall + heap) * rho, "tail_g": tail * rho,
            "mass_flow_limit_deg": theta_mf, "mass_flow": hopper["theta"] <= theta_mf - CONE_MARGIN_DEG,
            "cone_ml": cone_volume_mm3(hopper["R"], hopper["r0"], hopper["theta"]) / 1000.0}


def heel_range(hopper):
    """Heel for the low, expected and high powder cases."""
    return [heel(hopper, w) for w in (0, 1, 2)]


# ------------------------------------------------------------------------------------------------ powder lines
AR = {"rho_kg_m3": 1.6618, "mu_pa_s": 2.2307e-5}   # argon at 20 C, 1 atm (SRC_FLOW["nist_ar"])


def line_speed(q_l_min, id_mm):
    """Mean gas speed (m/s) for a carrier flow q (L/min) in a tube of inner diameter id."""
    a = math.pi * (id_mm / 1000.0) ** 2 / 4.0
    return q_l_min / 60000.0 / a


def reynolds(q_l_min, id_mm):
    v = line_speed(q_l_min, id_mm)
    return AR["rho_kg_m3"] * v * id_mm / 1000.0 / AR["mu_pa_s"]


def transit_s(length_mm, q_l_min, id_mm, slip=0.8):
    """Powder transit time through a line: gas speed times a particle slip factor (estimate 0.8)."""
    return length_mm / 1000.0 / (line_speed(q_l_min, id_mm) * slip)


def holdup_g(feed_g_min, transit):
    return feed_g_min / 60.0 * transit


# ------------------------------------------------------------------------------------------------ gas panel plumbing
# Argon density at 20 C by absolute pressure (bar), from the NIST isotherm (SRC_FLOW["nist_ar"]).
AR_NIST = ((1.0132, 1.6618), (2.0132, 3.3041), (3.0132, 4.9487), (4.0133, 6.5954), (5.0133, 8.2444),
           (6.0133, 9.8955))
AIR_RHO = 101325.0 * 0.028965 / (8.314462 * 293.15)   # dry air at 20 C, 1 atm, ideal gas: 1.204 kg/m3 (model)
G_AR = AR["rho_kg_m3"] / AIR_RHO                       # argon's specific gravity to air, 1.380
SCFH_L_MIN = 28.316847 / 60.0                          # 1 standard ft3/h in L/min (definition)
PANEL_FLOW = {
    "set_psig": 60.0,             # GT350-60-580 at the top of its 2-60 psig range (estimate of the set point)
    "droop_psi": 4.0,             # at 500 SCFH of air from a 60 psig set point (SRC_FLOW["gt350_flow"], by eye)
    "chart_scfh_air": 500.0,
    "cv_valve": 0.52,             # ASCO 8262H022 (SRC_FLOW["asco_cv"])
    "purge_l_min": (100.0, 200.0),   # SRC_FLOW["gas_budget"]
    "shield_l_min": 50.0,         # full scale of the shield MFC (BC-050L)
    "rmc_scfh_air": {"RMC-104": (40.0, 400.0), "RMC-105": (60.0, 600.0)},   # SRC_FLOW["dwyer_rmc"]
    "tubes": {"6 x 4 mm (SMC TU0604)": (4.0, 15.0), "10 x 6.5 mm (SMC TU1065)": (6.5, 27.0)},  # ID, min bend R
}


def ar_rho(p_bar_abs):
    """Argon density at 20 C (kg/m3), linear between the NIST points."""
    ps = [a for a, _ in AR_NIST]
    rs = [b for _, b in AR_NIST]
    if p_bar_abs <= ps[0]:
        return rs[0] * p_bar_abs / ps[0]
    for (p0, r0), (p1, r1) in zip(AR_NIST, AR_NIST[1:]):
        if p_bar_abs <= p1:
            return r0 + (r1 - r0) * (p_bar_abs - p0) / (p1 - p0)
    return rs[-1] * p_bar_abs / ps[-1]


def tube_flow(q_std_l_min, id_mm, p_bar_g):
    """Argon in a smooth tube at line pressure p (bar gauge): mean speed (m/s), Reynolds number and pressure drop per
    meter (bar/m). Darcy friction factor 64/Re when laminar, Blasius 0.316 Re^-0.25 when turbulent (Re < 1e5)."""
    rho = ar_rho(p_bar_g + 1.01325)
    v = line_speed(q_std_l_min * AR["rho_kg_m3"] / rho, id_mm)       # actual volume flow at line pressure
    re = rho * v * id_mm / 1000.0 / AR["mu_pa_s"]
    f = 64.0 / re if re < 2300.0 else 0.316 * re ** -0.25
    return {"v_m_s": v, "re": re, "dp_bar_m": f / (id_mm / 1000.0) * rho * v * v / 2.0 / 1e5}


def valve_dp_bar(q_std_l_min, cv, p1_bar_abs, t_k=293.15):
    """Pressure drop (bar) across a valve of flow coefficient Cv passing argon, from Swagelok's low pressure drop gas
    equation (SRC_FLOW["swagelok_cv"]), solved for dp by bisection. None if the flow would be choked."""
    def q(dp):
        return 6950.0 * cv * p1_bar_abs * (1.0 - 2.0 * dp / (3.0 * p1_bar_abs)) * math.sqrt(
            dp / (p1_bar_abs * G_AR * t_k))
    lo, hi = 0.0, p1_bar_abs / 2.0
    if q(hi) < q_std_l_min:
        return None
    for _ in range(60):
        mid = (lo + hi) / 2.0
        lo, hi = (mid, hi) if q(mid) < q_std_l_min else (lo, mid)
    return (lo + hi) / 2.0


def rotameter_argon_l_min(scfh_air):
    """An air-scaled variable-area meter read on argon: the float balances rho v^2, so the same float height passes
    sqrt(rho_air / rho_Ar) = 0.85 of the scale's air flow (model; Dwyer's manual gives only the pressure and
    temperature correction)."""
    return scfh_air * SCFH_L_MIN * math.sqrt(AIR_RHO / AR["rho_kg_m3"])


def panel_plumbing(carrier_l_min):
    """Sizing of the gas panel's tubing, valves, regulator and rotameter for the purge and process flows."""
    pf = PANEL_FLOW
    p_g = pf["set_psig"] / 14.5038
    rows = []
    for label, q in ([(f"main and purge path, {q:.0f} L/min purge", q) for q in pf["purge_l_min"]]
                     + [(f"carrier branch, 3 x {carrier_l_min:.0f} L/min", 3 * carrier_l_min),
                        (f"shield branch, {pf['shield_l_min']:.0f} L/min", pf["shield_l_min"])]):
        for tube, (idm, rb) in pf["tubes"].items():
            if "carrier" in label or "shield" in label:
                if "10 x" in tube:
                    continue
            r = tube_flow(q, idm, p_g)
            rows.append({"case": label, "tube": tube, "bend_r_mm": rb, "speed_m_s": round(r["v_m_s"], 1),
                         "re": round(r["re"]), "dp_bar_per_m": round(r["dp_bar_m"], 3)})
    q_max = max(pf["purge_l_min"])
    p1 = p_g - pf["droop_psi"] / 14.5038 + 1.01325
    dv = valve_dp_bar(q_max, pf["cv_valve"], p1)
    air_eq = q_max / SCFH_L_MIN * math.sqrt(G_AR)            # argon flow as the air flow a regulator chart shows
    rmc = {k: [round(rotameter_argon_l_min(a), 1) for a in v] for k, v in pf["rmc_scfh_air"].items()}
    return {"rows": rows, "set_bar_g": round(p_g, 2), "valve_dp_bar": None if dv is None else round(dv, 3),
            "valve_dp_psi": None if dv is None else round(dv * 14.5038, 1), "valve_p1_bar_abs": round(p1, 2),
            "q_max": q_max, "air_equiv_scfh": round(air_eq), "droop_psi": pf["droop_psi"],
            "chart_scfh_air": pf["chart_scfh_air"], "g_ar": round(G_AR, 3), "rmc_argon_l_min": rmc,
            "rmc_factor": round(math.sqrt(AIR_RHO / AR["rho_kg_m3"]), 3)}


if __name__ == "__main__":
    print("mass-flow half-angle limits (deg):",
          [round(mass_flow_half_angle(phw, d), 1) for phw, d in ((20, 35), (25, 35), (30, 35), (30, 40))])
    test = {"R": 30, "r0": 3, "theta": 20, "gap": 1.5, "tube": 10, "vol_ml": 150}
    for w, r in zip(("low", "expected", "high"), heel_range(test)):
        print(w, {k: round(v, 2) if isinstance(v, float) else v for k, v in r.items()})
    flat = dict(test, theta=90.0)
    print("flat bottom, expected:", {k: round(v, 1) if isinstance(v, float) else v for k, v in heel(flat).items()})
    print("4 mm ID at 5 L/min: v", round(line_speed(5, 4), 2), "m/s, Re", round(reynolds(5, 4)))
