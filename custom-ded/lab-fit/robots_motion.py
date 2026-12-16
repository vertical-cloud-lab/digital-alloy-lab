"""Back-of-envelope numbers behind custom-ded/lab-fit/robots.md (issue 469).

Run:  /tmp/venv312/bin/python custom-ded/lab-fit/robots_motion.py

Every input is either a sourced value (URL in the comment) or labeled ESTIMATE.
Prints five small tables: payload margin, docking error, inert-gas use, O2 in the
CB 154 containment enclosure, and the diffuse-reflection hazard distance.
"""
import math

# --------------------------------------------------------------------------
# A. Payload margin on a UR12e
# --------------------------------------------------------------------------
UR12E_PAYLOAD_KG = 12.5  # UR12e datasheet: https://www.universal-robots.com/manuals/latest/en/datasheets/ur12e/
HOSE_BRACKET_KG = (1.5, 3.0)  # ESTIMATE: adapter plate, powder line, 2 gas lines, coolant in/out, fiber, cables carried by the flange
HEADS = {
    # name: (mass_low_kg, mass_high_kg, source)
    "Coaxial powder head, 4-6 kW class (Greenstone GST-LD)": (5.0, 5.0,
        "https://www.greenstone-tech.com/machinery-equipment/greenstone-gst-ld-ip65-coaxial-powder-laser-cladding-head-water-cooled-up-to-6-kw/"),
    "Coaxial wire LMD head (Fraunhofer ILT, 2016)": (5.0, 5.0,
        "https://www.ilt.fraunhofer.de/content/dam/ilt/en/documents/annual_reports/AR16/TF2/AR16_P64_coaxial-wire-feed-laser-metal-deposition.pdf"),
    "Lab-built coaxial powder head, 1-2 kW (ESTIMATE)": (3.0, 6.0, "ESTIMATE"),
    "Meltio Engine Blue deposition head": (23.0, 27.5,
        "https://meltio3d.com/wp-content/uploads/2025/03/Meltio-Engine-Blue-Robot-Requirements.pdf"),
}


def payload_table():
    print("\nA. Payload margin on a UR12e (12.5 kg rated at the flange)")
    print("| Head | Head kg | + hoses/bracket kg (estimate) | Total kg | Share of 12.5 kg |")
    print("|---|---|---|---|---|")
    for name, (lo, hi, _src) in HEADS.items():
        tot_lo, tot_hi = lo + HOSE_BRACKET_KG[0], hi + HOSE_BRACKET_KG[1]
        head_s = f"{lo:g}" if lo == hi else f"{lo:g}-{hi:g}"
        print(f"| {name} | {head_s} | {HOSE_BRACKET_KG[0]:g}-{HOSE_BRACKET_KG[1]:g} | "
              f"{tot_lo:.1f}-{tot_hi:.1f} | {100*tot_lo/UR12E_PAYLOAD_KG:.0f}-{100*tot_hi/UR12E_PAYLOAD_KG:.0f} % |")
    print("Note: UR derates payload with center-of-gravity offset; check UR's payload chart for the real CoG.")


# --------------------------------------------------------------------------
# B. MiR250 docking error seen at the DED nozzle
# --------------------------------------------------------------------------
# MiR250 Specifications, 2023-06-28, "in controlled conditions", single robot, no payload:
# https://www.hartfiel.com/wp-content/uploads/2024/04/MiR250-Specs.pdf
DOCK = {
    # marker: (x_mm, y_mm, yaw_deg or None)
    "L-marker": (6.0, 3.0, 1.0),
    "V-marker": (9.0, 17.0, 3.0),
    "VL-marker": (3.0, 3.0, None),  # no yaw figure given
    "Bar-marker": (18.0, 4.0, 1.5),
    "ROEQ precision dock (vendor claim)": (1.0, 1.0, None),  # https://mobile-industrial-robots.com/products/mir-go/roeq-precision-docking (404 on 2026-12-16; figure from search-indexed text)
}
NOZZLE_RADII_M = (0.6, 1.0, 1.3)  # nozzle distance from the arm base; 1.3 m = UR12e reach
NEEDED_MM = 0.2  # ESTIMATE: registration a DED layer stack tolerates (a fraction of a 0.3-0.5 mm layer)


def docking_table():
    print("\nB. MiR250 docking error at the nozzle (worst-case corner, x/y plus yaw x radius)")
    head = " | ".join(f"at {r:g} m" for r in NOZZLE_RADII_M)
    print(f"| Marker | x, y, yaw (spec) | {head} | vs {NEEDED_MM} mm needed (estimate) |")
    print("|---|---|" + "---|" * len(NOZZLE_RADII_M) + "---|")
    for name, (x, y, yaw) in DOCK.items():
        cells = []
        for r in NOZZLE_RADII_M:
            lat = 0.0 if yaw is None else r * 1000 * math.sin(math.radians(yaw))
            err = math.hypot(x, y + lat)
            cells.append(f"{err:.0f} mm" if err >= 2 else f"{err:.1f} mm")
        yaw_s = "n/a" if yaw is None else f"{yaw:g} deg"
        worst = math.hypot(x, y + (0 if yaw is None else NOZZLE_RADII_M[-1] * 1000 * math.sin(math.radians(yaw))))
        print(f"| {name} | ±{x:g}, ±{y:g} mm, {yaw_s} | " + " | ".join(cells) + f" | {worst/NEEDED_MM:.0f}x too large |")


# --------------------------------------------------------------------------
# C. Inert gas: purge volume and argon per build
# --------------------------------------------------------------------------
O2_AIR_PPM = 209_000
ENCLOSURES = {
    # name: (gas volume m3, mixing efficiency low..high, note)  all ESTIMATE unless noted
    "Robot cell, 2.5 m cube (Meltio asks 3 m cube for a 2 m arm)": (2.5 ** 3, (0.5, 0.8)),
    "Glovebox around a 300 mm gantry": (1.0, (0.6, 0.9)),
    "Sealed purge box around a 200-300 mm XY table": (0.6 * 0.6 * 0.6, (0.6, 0.9)),
    "Benchtop-mill sheet-metal enclosure (leaky)": (0.8, (0.3, 0.6)),
}
TARGETS_PPM = (1000, 100, 50)
PROCESS_GAS_LPM = (15.0, 25.0)  # ESTIMATE: carrier 3-8 L/min per feeder + coaxial shield 10-15 L/min (+ trailing shield in open air)
BUILD_H = 4.0  # PR 245 survey: a 0.5 kg lot is about 4 h of deposition at 2 g/min
PURGE_LPM = 50.0  # ESTIMATE: purge flow from one regulator before deposition starts
CYL_M3 = 9.3  # ESTIMATE: size-300 argon cylinder; consistent with PR 294's 16.1 % O2 result below


def purge_m3(v, c_ppm, eff):
    """Well-mixed dilution purge: V_gas = V ln(C0/C) / efficiency."""
    return v * math.log(O2_AIR_PPM / c_ppm) / eff


def gas_table():
    print("\nC. Argon to purge (well-mixed dilution, V ln(C0/C)/efficiency) and per 4 h build")
    print(f"| Enclosure | Gas volume m3 | Purge to 1000 / 100 / 50 ppm, std m3 | Time to 1000 ppm at {PURGE_LPM:g} L/min | + process gas 4 h, std m3 | Size-300 cylinders per build (to 50 ppm) |")
    print("|---|---|---|---|---|---|")
    proc = [q * 60 * BUILD_H / 1000 for q in PROCESS_GAS_LPM]
    for name, (v, (e_lo, e_hi)) in ENCLOSURES.items():
        cells = []
        for c in TARGETS_PPM:
            cells.append(f"{purge_m3(v, c, e_hi):.1f}-{purge_m3(v, c, e_lo):.1f}")
        p50 = (purge_m3(v, 50, e_hi), purge_m3(v, 50, e_lo))
        cyl = ((p50[0] + proc[0]) / CYL_M3, (p50[1] + proc[1]) / CYL_M3)
        t_lo, t_hi = (purge_m3(v, 1000, e) * 1000 / PURGE_LPM / 60 for e in (e_hi, e_lo))
        t_s = f"{t_lo*60:.0f}-{t_hi*60:.0f} min" if t_hi < 2 else f"{t_lo:.1f}-{t_hi:.1f} h"
        print(f"| {name} | {v:.2f} | " + " / ".join(cells) + f" | {t_s} | {proc[0]:.1f}-{proc[1]:.1f} | {cyl[0]:.1f}-{cyl[1]:.1f} |")


# --------------------------------------------------------------------------
# D. O2 in CB 154's containment enclosure when argon is released into it
# --------------------------------------------------------------------------
ROOM_M3 = 1300 * 0.0283168  # ~1,300 ft3 containment enclosure (PR 294, desktop-lpbf/fast-track/day0/cb154-facility.md)
ALARM_PCT = 19.5  # PR 294 fixed O2 monitor set point


def o2_after(release_m3, room_m3=ROOM_M3):
    """Well-mixed room, no fresh-air exchange, mixed gas leaves as argon enters."""
    return 20.9 * math.exp(-release_m3 / room_m3)


def o2_table():
    print(f"\nD. O2 in the CB 154 containment enclosure ({ROOM_M3:.1f} m3), no fresh air, well mixed")
    print("| Release | Argon std m3 | O2 after, % | Fresh air needed to hold 19.5 %, m3/min |")
    print("|---|---|---|---|")
    cases = [
        ("One size-300 cylinder (check vs PR 294's 16.1 %)", CYL_M3, None),
        ("Process gas, 15 L/min for 4 h", 15 * 0.06 * BUILD_H, 0.015),
        ("Process gas, 25 L/min for 4 h", 25 * 0.06 * BUILD_H, 0.025),
        ("Purge of the 2.5 m robot cell to 1000 ppm", purge_m3(2.5 ** 3, 1000, 0.8), None),
    ]
    for name, m3, q in cases:
        need = "n/a" if q is None else f"{q * ALARM_PCT / (20.9 - ALARM_PCT):.2f}"
        print(f"| {name} | {m3:.1f} | {o2_after(m3):.1f} | {need} |")


# --------------------------------------------------------------------------
# E. Diffuse-reflection nominal hazard distance for an open-beam robot cell
# --------------------------------------------------------------------------
def mpe_w_m2(t_s=10.0, c_c=1.0):
    """ANSI Z136.1 ocular MPE, 1050-1400 nm, 1.8e-5 s to 1000 s: 9.0 C_C t^0.75 mJ/cm^2.
    C_C = 1 for 1050-1150 nm. Returned as irradiance in W/m^2. LSO to confirm (ESTIMATE)."""
    h_j_m2 = 9.0 * c_c * t_s ** 0.75 * 1e-3 * 1e4
    return h_j_m2 / t_s


def nohd_diffuse_m(p_w, rho, theta_deg=0.0, t_s=10.0):
    """Lambertian diffuse reflector: r = sqrt(rho P cos(theta) / (pi MPE))."""
    return math.sqrt(rho * p_w * math.cos(math.radians(theta_deg)) / (math.pi * mpe_w_m2(t_s)))


def nohd_table():
    print(f"\nE. Diffuse-reflection NOHD at 1070 nm, 10 s exposure, MPE = {mpe_w_m2():.0f} W/m2 (ESTIMATE)")
    print("| Laser power | rho 0.3 | rho 0.6 | rho 0.95 (Cu-like) |")
    print("|---|---|---|---|")
    for p in (500, 1000, 2000):
        print(f"| {p} W | " + " | ".join(f"{nohd_diffuse_m(p, r):.1f} m" for r in (0.3, 0.6, 0.95)) + " |")
    side = math.sqrt(ROOM_M3 / 2.4)  # ESTIMATE: 2.4 m ceiling in the enclosure
    print(f"Containment enclosure if 2.4 m high: about {side:.1f} m x {side:.1f} m of floor (ESTIMATE)")


if __name__ == "__main__":
    payload_table()
    docking_table()
    gas_table()
    o2_table()
    nohd_table()
