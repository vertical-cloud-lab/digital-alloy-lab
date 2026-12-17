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
AR = {"rho_kg_m3": 1.66, "mu_pa_s": 2.27e-5}   # argon at 20 C, 1 atm (handbook values)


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


if __name__ == "__main__":
    print("mass-flow half-angle limits (deg):",
          [round(mass_flow_half_angle(phw, d), 1) for phw, d in ((20, 35), (25, 35), (30, 35), (30, 40))])
    test = {"R": 30, "r0": 3, "theta": 20, "gap": 1.5, "tube": 10, "vol_ml": 150}
    for w, r in zip(("low", "expected", "high"), heel_range(test)):
        print(w, {k: round(v, 2) if isinstance(v, float) else v for k, v in r.items()})
    flat = dict(test, theta=90.0)
    print("flat bottom, expected:", {k: round(v, 1) if isinstance(v, float) else v for k, v in heel(flat).items()})
    print("4 mm ID at 5 L/min: v", round(line_speed(5, 4), 2), "m/s, Re", round(reynolds(5, 4)))
