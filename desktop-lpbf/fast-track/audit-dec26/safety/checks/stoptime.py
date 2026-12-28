"""Stop time of the interlock path, and what reaches a person in that time.

Own check for the FT-1 safety audit of Dec 26 (issue 664). It does not import the repo's
lso_numbers.py or safety_calcs.py.

Inputs and where each comes from
  - Omron G9SE-201, response time ON to OFF: 15 ms max (maker's data sheet).
  - IPG YLR-series user guide (generic, 2012): opening the interlock removes diode power and the main supply,
    "500 ms under normal conditions", "<= 1000 ms" with one discharge channel failed. The EOS variant of the
    laser has its own connectors, so this figure needs a bench measurement on the unit itself.
  - Exposure limits (ANSI Z136.1 / IEC 60825-1, 1050-1400 nm, point source, C_C = 1 at 1070 nm):
      eye,  50 us to 10 s:  9.0e-3 * t^0.75  J/cm2 ;  t >= 10 s: 5 mW/cm2
      skin, 1e-7 to 10 s:   1.1 * C_A * t^0.25 J/cm2 with C_A = 5 ;  t >= 10 s: 0.2 * C_A W/cm2
  - ISO 13855 approach speeds: 2,000 mm/s (hand, short reach), 1,600 mm/s (walking / longer reach).
"""
import json
import math
import os

P = 400.0                    # W, the laser's rating
T_RELAY = 0.015              # s
T_LASER_OK = 0.500           # s
T_LASER_ONE_FAULT = 1.000    # s
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


def mpe_eye(t):              # J/cm2
    return 9.0e-3 * t ** 0.75 if t < 10 else 5e-3 * t


def mpe_skin(t):             # J/cm2
    return 1.1 * 5.0 * t ** 0.25 if t < 10 else 1.0 * t


def diffuse_irradiance(power, rho, r_m, cos_theta=1.0):
    """Lambertian reflector, W/cm2 at distance r on the normal."""
    return rho * power * cos_theta / (math.pi * r_m ** 2) / 1e4


cases = [
    ("the sheet's row: relay only", 0.020),
    ("relay + laser, makers' figures", T_RELAY + T_LASER_OK),
    ("relay + laser with one loop failed", T_RELAY + T_LASER_ONE_FAULT),
]
rows = []
for name, t in cases:
    row = {"path": name, "t_s": t, "energy_J": P * t,
           "hand_travel_mm_at_2000": 2000 * t, "hand_travel_mm_at_1600": 1600 * t,
           "eye_mpe_mJ_cm2": 1e3 * mpe_eye(t), "skin_mpe_J_cm2": mpe_skin(t)}
    for rho in (1.0, 0.5, 0.3):
        for r in (0.3, 0.5, 1.0):
            h = diffuse_irradiance(P, rho, r) * t
            row[f"diffuse_rho{rho}_r{r}_x_eye_mpe"] = h / mpe_eye(t)
    # a hand in the converging beam inside the tube: about 3 mm across at the window, 5 mm at the lens
    for d_mm in (3.0, 5.0):
        area = math.pi * (d_mm / 20) ** 2
        row[f"direct_{d_mm}mm_x_skin_mpe"] = (P / area) * t / mpe_skin(t)
    rows.append(row)

# the distance at which a diffuse reflection of the whole beam drops to the long-exposure eye limit (5 mW/cm2)
nhz = {f"rho{rho}": math.sqrt(rho * P / (math.pi * 5e-3 * 1e4)) for rho in (1.0, 0.5, 0.3)}

os.makedirs(OUT, exist_ok=True)
json.dump({"rows": rows, "diffuse_hazard_distance_m": nhz}, open(os.path.join(OUT, "stoptime.json"), "w"), indent=1)

md = ["| Stop path | Time | Energy at 400 W | A hand moves (ISO 13855) | Diffuse reflection seen at 0.3 m, times the eye limit "
      "(reflectance 1.0 / 0.5 / 0.3) | Same at 1.0 m | Skin in the Ø3 mm beam, times the skin limit |",
      "|---|---:|---:|---:|---:|---:|---:|"]
for r in rows:
    md.append(f"| {r['path']} | {1e3 * r['t_s']:.0f} ms | {r['energy_J']:.0f} J | "
              f"{r['hand_travel_mm_at_1600']:.0f}-{r['hand_travel_mm_at_2000']:.0f} mm | "
              f"{r['diffuse_rho1.0_r0.3_x_eye_mpe']:.1f} / {r['diffuse_rho0.5_r0.3_x_eye_mpe']:.1f} / {r['diffuse_rho0.3_r0.3_x_eye_mpe']:.1f} | "
              f"{r['diffuse_rho1.0_r1.0_x_eye_mpe']:.2f} / {r['diffuse_rho0.5_r1.0_x_eye_mpe']:.2f} / {r['diffuse_rho0.3_r1.0_x_eye_mpe']:.2f} | "
              f"{r['direct_3.0mm_x_skin_mpe']:.0f} |")
md.append("")
md.append("Distance at which a diffuse reflection of the whole 400 W falls to the long-exposure eye limit "
          "(5 mW/cm²): " + ", ".join(f"{v:.2f} m at reflectance {k[3:]}" for k, v in nhz.items()) + ".")
open(os.path.join(OUT, "stoptime.md"), "w").write("\n".join(md) + "\n")
print("\n".join(md))
