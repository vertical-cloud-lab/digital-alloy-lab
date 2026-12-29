"""FT-1 audit (issue 661): two thermal stacks at the heated bed, by hand formulas.

1. The well block (6061, 200 C) stands on four Macor standoffs on the deck (cooler), each with an M3 x 35 up through
   deck, standoff and into the block. How far do the block's feet move against the deck, and what does that do to
   the screws if nothing slides?
2. The plate is zeroed cold against the well top (procedure P-07d). The well top rises on the block; the plate rises
   on the rod and its own stack. How far apart do they end up hot?

Inputs are the drawings' dimensions (fab/out/pieces.json at 499a3a4) and handbook expansion coefficients; the
temperatures of the deck and along the rod are assumptions, given as ranges.
usage: python thermal.py     (writes thermal.json next to itself)
"""
import json
import math
import pathlib

OUT = pathlib.Path(__file__).parent
A_AL, A_304, A_MACOR = 23.6e-6, 17.3e-6, 9.3e-6      # per K, 20-200 C
E_SCREW, RP02 = 193e3, 450.0                         # A2-70 / A4-70: 0.2 % proof 450 MPa
D3 = 2.39                                            # M3 root diameter, mm

res = {}
# ---- 1. feet against the deck
feet = {"O40 block (MK-03), taps at (+-33, +-33)": math.hypot(33.0, 33.0),
        "T3 block (MK-24), standoffs at x +-48, y -31.5 / +48.5": math.hypot(48.05, 40.05)}
L_free = 6.6 + 12.7                                  # deck under the head, plus the standoff
r1 = {}
for name, r in feet.items():
    row = {"radius_mm": round(r, 1)}
    for dT in (100, 150):
        d = r * A_AL * dT
        sigma = 6 * E_SCREW * d * (D3 / 2) / L_free ** 2          # both ends held square (fixed-guided)
        row[f"dT_{dT}K"] = {"shift_mm": round(d, 3), "screw_bending_MPa_if_nothing_slides": round(sigma, 0)}
    r1[name] = row
r1["shift_at_which_an_M3_yields_mm"] = round(RP02 * L_free ** 2 / (6 * E_SCREW * (D3 / 2)), 3)
r1["friction_available_per_standoff_N"] = {"cold preload 660 N, mu 0.3-0.5": [198, 330],
                                            "hot preload 260-460 N (fasteners helper F-07)": [78, 230]}
I3 = math.pi * D3 ** 4 / 64
r1["force_to_bend_one_screw_0.15mm_N"] = round(12 * E_SCREW * I3 * 0.15 / L_free ** 3, 0)
res["block_feet_against_deck"] = r1

# ---- 2. the plate's zero, cold against hot
dT_block = 180.0
well_top = 12.7 * A_MACOR * 100.0 + 40.0 * A_AL * dT_block
r2 = {"well_top_rise_mm": round(well_top, 3)}
for rod_len, rod_dT in ((76.6, 50.0), (76.6, 100.0), (152.0, 50.0), (152.0, 100.0)):
    plate = rod_len * A_304 * rod_dT + (30.0 - 8.0) * A_AL * dT_block
    r2[f"rod {rod_len} mm at mean +{rod_dT:.0f} K"] = {"plate_top_rise_mm": round(plate, 3),
                                                      "plate_minus_well_mm": round(plate - well_top, 3)}
res["plate_zero_hot_against_cold"] = r2
json.dump(res, open(OUT / "thermal.json", "w"), indent=1)
print(json.dumps(res, indent=1))
