"""FT-1's laser-hazard numbers for the day-0 request to BYU's laser safety officer (issue #260, PR 294, round 3).

The method and the MPE values are PR 266's (`desktop-lpbf/safety_calcs.py` section 1: ANSI Z136.1 as tabulated in the
NIU laser safety manual, which cites Z136.1-2000). Only the inputs change, to the fast-track machine's: the used IPG
YLR-400-SM-EOS (400 W, not 500 W), the LINOS f = 254 mm objective (not 160 mm) and the 5 mm collimated beam. These are
the inputs an LSO's own hazard evaluation needs; the LSO's numbers decide, not these.

    python desktop-lpbf/fast-track/day0/lso_numbers.py      # writes day0/lso-numbers.md
"""
from __future__ import annotations

import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
PI = math.pi

# Inputs (sources in the README of the study and in parts.csv)
LAM = 1070e-9        # m, IPG YLR series
P = 400.0            # W, YLR-400-SM-EOS nominal CW output (parts.csv L1)
M2 = 1.1             # IPG single-mode, M^2 < 1.1
D_COL = 5e-3         # m, IPG's standard collimated beam (README section 3.2; 73-76 um spot at f = 254 mm)
F_FT = 0.254         # m, LINOS F-Theta-Ronar 4401-288-000-20
BARE_DIV = 0.140     # rad full angle at 1/e^2 (86 % of the power), bare fiber output: PR 266's figure for an IPG QBH
                     # (safety_calcs.py, "rad full angle, 86 %"); it matters only if the collimator is off
R_SPEC = 0.9         # specular reflectance of bare Al at 1070 nm (assumed, as PR 266 and process/README.md)

# Stop time of the safety path (FT-1 audit 5 F1, audit 1 E-01; the sheet used to say 20 ms, the relay alone).
# A door switch or the E-stop opens the safety relay, which opens the laser's interlock loops; the laser then
# removes its own power. Both figures are makers' upper bounds until the time is measured on this laser.
T_RELAY_MS = 15.0            # Omron G9SE-201 data sheet: response time, ON to OFF, 15 ms max
T_LASER_MS = 500.0           # IPG YLR-series interface guide: emission off within 500 ms of the interlock opening
T_LASER_ONE_FAULT_MS = 1000.0   # the same guide: <= 1000 ms with one of the laser's two discharge channels failed
T_GATE_MS = 0.02             # the scan controller's gate: 20 us. Firmware-driven, so NOT a safety function
T_STOP_MEASURED_MS = None    # measured on this laser at S2 (day-0 test 6; measuring sheet, row S1): put the number here

# MPE at 1070 nm, t >= 10 s (PR 266 safety_calcs.py, from the NIU manual's Z136.1 tables)
CA, CC = 5.0, 1.0
MPE_EYE = 5.0e-3 * CC          # W/cm^2
MPE_SKIN = 0.2 * CA            # W/cm^2
A7 = PI * 0.35 ** 2            # cm^2, 7 mm pupil
AEL1 = MPE_EYE * A7            # W, Class 1 accessible emission ~ MPE x 7 mm pupil (derived)


SQRT2 = math.sqrt(2.0)


def nohd(power, phi_full, a_cm=0.0):
    """Z136.1-style NOHD in m: (sqrt(4 P / (pi MPE)) - a) / phi, P in W, MPE in W/cm^2, a the exit diameter in cm.

    Z136.1 defines the beam diameter a and the divergence phi at the 1/e points of the irradiance. For a Gaussian
    beam those are the 1/e^2 values divided by sqrt(2) (see `nohd_gauss`); with 1/e^2 values the formula puts the
    on-axis irradiance at half its real value and the distance comes out short by sqrt(2).
    """
    return (math.sqrt(4 * power / (PI * MPE_EYE)) - a_cm) / phi_full / 100.0


def nohd_gauss(power, phi_e2_full, a_e2_cm=0.0):
    """NOHD in m for a Gaussian beam given by its 1/e^2 full divergence and 1/e^2 exit diameter (FT-1 audit 5 F3)."""
    return nohd(power, phi_e2_full / SQRT2, a_e2_cm / SQRT2)


def od(power_w):
    """Optical density for the power through a 7 mm pupil: OD = log10(H0 / MPE)."""
    return math.log10(power_w / A7 / MPE_EYE)


def main():
    w_in = D_COL / 2
    w0 = M2 * LAM * F_FT / (PI * w_in)
    zr = PI * w0 ** 2 / (M2 * LAM)
    th = w_in / F_FT
    phi_col = 4 * M2 * LAM / (PI * D_COL)
    rows = [
        ("MPE, eye, t >= 10 s", f"{MPE_EYE * 1e3:.1f} mW/cm²", "Z136.1 via the NIU manual (PR 266)"),
        ("MPE, skin, t >= 10 s", f"{MPE_SKIN:.1f} W/cm²", "same"),
        ("Class 1 accessible emission (MPE x 7 mm pupil)", f"{AEL1 * 1e3:.2f} mW", "derived"),
        ("Focused spot (1/e² diameter), Rayleigh range", f"{2 * w0 * 1e6:.0f} µm, {zr * 1e3:.1f} mm", "Gaussian, M² 1.1"),
        ("Peak irradiance at focus", f"{2 * P / (PI * w0 ** 2) / 1e4:.1e} W/cm²", "same"),
        ("NHZ, collimated 5 mm beam (head off or between collimator and head)",
         f"{nohd_gauss(P, phi_col, a_e2_cm=D_COL * 100) / 1e3:.1f} km",
         f"divergence {phi_col * 1e3:.2f} mrad full at 1/e², {phi_col / SQRT2 * 1e3:.2f} mrad at 1/e (Z136.1's definition)"),
        ("NHZ, direct beam through the f-theta, from the focus", f"{nohd_gauss(P, 2 * th):.0f} m",
         f"{2 * th * 1e3:.1f} mrad full angle at 1/e², {2 * th / SQRT2 * 1e3:.1f} mrad at 1/e"),
        ("NHZ, specular off a bare Al plate (R 0.9)", f"{nohd_gauss(R_SPEC * P, 2 * th):.0f} m", "from the focus, same angles"),
        ("NHZ, bare fiber end (collimator off)", f"{nohd_gauss(P, BARE_DIV):.0f} m",
         f"{BARE_DIV * 1e3:.0f} mrad full angle at 1/e² (PR 266's figure), {BARE_DIV / SQRT2 * 1e3:.0f} mrad at 1/e"),
    ]
    for rho, what in ((0.1, "powder (rho 0.1)"), (0.5, "powder (rho 0.5)"), (1.0, "any surface (rho 1, the upper bound)")):
        rows.append((f"NHZ, diffuse off {what}", f"{math.sqrt(rho * P / (PI * MPE_EYE)) / 100:.2f} m", "Lambertian, normal viewing"))
    for lab, pw in (("Eyewear OD, direct 400 W", P), ("Eyewear OD, specular 0.9 x 400 W", R_SPEC * P),
                    ("Eyewear OD, 40 W (ftctl's 10 % floor; no step runs it with the box open)", 40.0),
                    ("Eyewear OD, 4 W (1 %)", 4.0)):
        rows.append((lab, f">= {od(pw):.1f}", "OD = log10(H0/MPE), 7 mm pupil"))
    rows.append(("Window or viewing-panel OD for Class 1 behind it, full 400 W", f">= {math.log10(P / AEL1):.1f}", "derived"))
    t_stop = T_RELAY_MS + T_LASER_MS
    t_fault = T_RELAY_MS + T_LASER_ONE_FAULT_MS
    rows.append((f"Stop time of the safety path (a door switch or the E-stop to no beam): up to {t_stop:.0f} ms",
                 f"{P * t_stop / 1e3:.0f} J on a stationary spot",
                 f"makers' upper bounds: safety relay {T_RELAY_MS:.0f} ms (Omron G9SE-201) + laser {T_LASER_MS:.0f} ms "
                 "(IPG's interface guide); P x t"))
    rows.append((f"The same with one of the laser's two discharge channels failed: up to {t_fault:.0f} ms",
                 f"{P * t_fault / 1e3:.0f} J", f"relay {T_RELAY_MS:.0f} ms + laser {T_LASER_ONE_FAULT_MS:.0f} ms (the same guide)"))
    if T_STOP_MEASURED_MS is None:
        rows.append(("Stop time measured on this laser", "___ ms (not measured yet)",
                     "timed at the first power step in the closed box, before any open-beam work; set "
                     "`T_STOP_MEASURED_MS` in `lso_numbers.py`"))
    else:
        rows.append(("Stop time measured on this laser", f"{T_STOP_MEASURED_MS:.0f} ms, "
                     f"{P * T_STOP_MEASURED_MS / 1e3:.0f} J on a stationary spot", "measured; P x t"))
    rows.append((f"Scan controller's gate, {T_GATE_MS * 1e3:.0f} µs: not a safety function",
                 f"{P * T_GATE_MS / 1e3 * 1e3:.0f} mJ", "driven by firmware, so no stop-time claim rests on it"))
    lines = ["# FT-1 laser-hazard numbers for the LSO (`lso_numbers.py`)", "",
             f"Inputs: {P:.0f} W CW at {LAM * 1e9:.0f} nm, M² {M2}, {D_COL * 1e3:.0f} mm collimated beam, f = {F_FT * 1e3:.0f} mm. "
             "Method and MPE values: PR 266's `desktop-lpbf/safety_calcs.py` §1 (ANSI Z136.1 via the NIU manual). "
             "Estimates for the request; the LSO's evaluation decides.", "",
             "| Quantity | Value | Basis |", "|---|---|---|"]
    lines += [f"| {a} | {b} | {c} |" for a, b, c in rows]
    (HERE / "lso-numbers.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
