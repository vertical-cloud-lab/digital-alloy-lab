"""Pressure relief and the new box: my own arithmetic for the FT-1 safety audit of Dec 26 (issue 664).

Checks, from first principles, the numbers PR 506's GAS.md gives for the dead-weight pallet relief, and adds the
cases that change with the Wiegmann box (a clamped door that no longer lifts at 22 mbar).
"""
import json
import math
import os

G = 9.796                     # m/s2 at Provo
P_ATM = 86.8e3                # Pa, about 0.857 atm
RHO_AR = 1.784 * (P_ATM / 101325.0) * (273.15 / 293.15)      # kg/m3 in the box
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
res = {"rho_argon_box": RHO_AR}

# 1. set pressure of the pallet from its mass and the land's mean diameter
m, d_land = 0.1613, 0.033
res["pallet_set_mbar"] = m * G / (math.pi / 4 * d_land ** 2) / 100

# 2. flow through the lifted pallet: curtain area pi*D*h, Cd 0.6
def curtain_lpm(h_m, dp_pa, cd=0.6):
    return cd * math.pi * d_land * h_m * math.sqrt(2 * dp_pa / RHO_AR) * 6e4
res["flow_at_0.62mm_lift_Lmin"] = curtain_lpm(0.62e-3, 1850)
res["flow_at_3mm_stop_Lmin"] = curtain_lpm(3e-3, 1850)
res["flow_at_3mm_stop_100mbar_Lmin"] = curtain_lpm(3e-3, 1e4)

# 3. how fast a blocked box rises (isothermal), for the box's gross volume and with a third of it filled by parts
v_gross = 16 * 12 * 8 * 0.0254 ** 3      # m3
for name, v in (("gross", v_gross), ("two_thirds_free", v_gross * 2 / 3)):
    for q_lpm in (27.0, 86.0, 114.6):
        res[f"rise_mbar_per_s_{name}_{q_lpm:g}Lmin"] = P_ATM * (q_lpm / 6e4) / v / 100
    res[f"s_to_200mbar_{name}_114.6Lmin"] = 200 / (P_ATM * (114.6 / 6e4) / v / 100)

# 4. force on the 16 x 12 in door (the lid)
a_door = 16 * 12 * 0.0254 ** 2
for mbar in (18.5, 22, 50, 100, 200, 2068):
    res[f"door_force_N_at_{mbar:g}mbar"] = a_door * mbar * 100

# 5. the lid as a flat plate, simply supported, 305 x 406 mm (alpha for b/a = 1.33 is about 0.070)
E, a = 193e9, 0.305
for t_mm in (1.52, 1.90):
    for mbar in (18.5, 50, 100):
        res[f"lid_sag_mm_{t_mm}mm_{mbar:g}mbar"] = 1e3 * 0.070 * mbar * 100 * a ** 4 / (E * (t_mm * 1e-3) ** 3)

# 6. the window: 5 mm fused silica on a 96 mm seal, simply supported; stress = 3(3+nu)/8 * p * R^2 / t^2
nu, R, t = 0.17, 0.048, 0.005
k = 3 * (3 + nu) / 8 * R ** 2 / t ** 2
res["window_stress_MPa_per_bar"] = k * 1e5 / 1e6
res["window_bar_at_7MPa_design"] = 7e6 / k / 1e5
res["window_bar_at_50MPa_rupture"] = 50e6 / k / 1e5

os.makedirs(OUT, exist_ok=True)
json.dump(res, open(os.path.join(OUT, "relief.json"), "w"), indent=1)
for key, val in res.items():
    print(f"{key:45s} {val:.4g}")
