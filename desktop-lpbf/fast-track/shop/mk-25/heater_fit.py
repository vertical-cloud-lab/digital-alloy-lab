"""MK-25's heater holes: how much a looser hole (a letter C drill, 0.242 in.) costs the cartridges (Jan 1 2027).

The cartridge: LulzBot KT-CP0013, 24 V 50 W, Ø6 x 20 mm (shop/out/jan4-final.csv line L281). LulzBot gives no
diameter tolerance. Industrial 6 mm cartridges are made 0.03 to 0.06 under (Misumi) or +-0.05 (Tempco), so 5.94 to
6.00 is taken here until one is measured. The plate group is four of them. What each has to pass:

  - at the set point, 24 to 31 W for the group (analysis/out/fea/thermal_t3.md, MK-27 as drawn: idle / argon on),
    so 6 to 8 W a cartridge;
  - at full power (the warm-up, about 9 min to 199 °C, and any time the loop saturates), 50 W a cartridge:
    13.3 W/cm2 (86 W/in2) on its 20 mm heated length.

The gap between the sheath and the hole's wall is argon (the box is purged), k about 0.028 W/m K at 300 °C. The
hole's wall is at the plate's temperature, which the controller holds; the fit only changes how hot the sheath runs
above it. Two bounds, per unit length (radiation across the gap adds under 2 %):

  centered   ln(r_hole / r_cart) / (2 pi k): the worst case, a cartridge held in the middle of its hole;
  touching   the eccentric-cylinder conduction shape factor, 2 pi / acosh((r1^2 + r2^2 - e^2) / (2 r1 r2)), with the
             cartridge against one side down its length and 5 um of roughness left between them.

A cartridge in a vertical blind hole, its leads bent into a groove, leans on the wall somewhere: the truth lies
between the two, nearer the touching bound where it touches.

    python3 heater_fit.py      -> heater_fit.json
"""
import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
K_AR = 0.028            # W/m K, argon near 300 °C
L_HEAT = 0.020          # m
ROUGH = 0.005           # mm left between sheath and wall where they "touch"
POWERS = {"set_point_8W": 8.0, "full_50W": 50.0}
CARTS = (5.94, 6.00)
HOLES = {"drawing_old_max_6.15": 6.15, "drawing_old_min_6.10": 6.10, "letter_B_reamed_0.241in_6.12": 6.12,
         "letter_C_nominal_6.15": 0.242 * 25.4, "letter_C_drilled_0.05_over_6.20": 0.242 * 25.4 + 0.05,
         "new_max_6.20": 6.20}


def dT(power, d_cart, d_hole, mode):
    q = power / L_HEAT                                     # W/m
    r1, r2 = d_cart / 2e3, d_hole / 2e3
    if mode == "centered":
        r_per_len = math.log(r2 / r1) / (2 * math.pi * K_AR)
    else:
        e = r2 - r1 - ROUGH / 1e3
        arg = (r1 ** 2 + r2 ** 2 - e ** 2) / (2 * r1 * r2)
        r_per_len = math.acosh(arg) / (2 * math.pi * K_AR)
    return q * r_per_len


out = dict(inputs=dict(k_argon_W_mK=K_AR, heated_length_mm=L_HEAT * 1e3, roughness_um=ROUGH * 1e3,
                       cartridge_mm=list(CARTS), heat_flux_full_W_cm2=round(50.0 / (math.pi * 0.6 * 2.0), 1)),
           rows=[])
for name, dh in HOLES.items():
    for dc in CARTS:
        row = dict(hole=name, hole_mm=round(dh, 3), cartridge_mm=dc, fit_mm=round(dh - dc, 3))
        for pn, pw in POWERS.items():
            for mode in ("centered", "touching"):
                row["%s_%s_K" % (pn, mode)] = round(dT(pw, dc, dh, mode), 1)
        out["rows"].append(row)
(HERE / "heater_fit.json").write_text(json.dumps(out, indent=1) + "\n")
print("%-34s %6s %5s %5s | %7s %7s | %7s %7s" % ("hole", "D", "cart", "fit", "8W ctr", "8W tch", "50W ctr", "50W tch"))
for r in out["rows"]:
    print("%-34s %6.3f %5.2f %5.3f | %7.1f %7.1f | %7.1f %7.1f" % (
        r["hole"], r["hole_mm"], r["cartridge_mm"], r["fit_mm"], r["set_point_8W_centered_K"],
        r["set_point_8W_touching_K"], r["full_50W_centered_K"], r["full_50W_touching_K"]))
