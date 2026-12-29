"""Second read of the report's must-fix and should-fix numbers, by the retry run (Dec 29, 2026).

Written cold from the design's inputs, without importing the other scripts in this folder or any repo code, so that
it is a second, independent route to the same numbers. Inputs and where each comes from:

- 1070 nm, M^2 1.05 to 1.3, a 5.0 mm (or 7.5 mm) collimated beam and f = 254 mm: the design's laser and lens.
- The plate's centre is the machine origin and the lens axis sits 30 mm toward -Y of it: PR 556 (6b4855a)
  `control/ftctl/config.py`, `Scan.y_offset_mm = -30.0`. The keep-out is `BackReflection.r_min_mm = 15.0`.
- The grid: PR 556 `control/xy2-100/calibration.md` step 2 calls `fieldcal.grid_points(5.0, 60.0)` with the default
  centre (0, 0), and `grid_layer` adds an L at the lowest, then leftmost, node + 1.5 mm (long leg 3 mm along +Y,
  short leg 1.5 mm along +X). Re-implemented here from that description.
- The focus ladder: `commission.py::focus_ladder` at PR 294 (499a3a4), dz = -1, -0.5, 0, +0.5, +1 mm.
- The dump: Kentek's 150 W/cm^2, the deck top 52.7 mm under the powder plane, a body 114.3 mm long on 28 mm of
  elbows, and the inner cone's tip 16.4 mm under the mouth (the report's F5 inputs: the distributor's drawing,
  the CAD's levels). The diverging lens is a thin lens of f = -12 mm in the converging cone of the f-theta lens.
- The melt pool, 177 um wide and 83 um deep at 255 W and 1.25 m/s: the report's F9 (the design's is 176 x 83).

Run: python retry_checks.py  (writes out/retry_checks.json)
"""
import json
import math
from pathlib import Path

import numpy as np

LAM = 1.070e-3   # mm
F = 254.0        # mm
out = {}

# 1. Spot, Rayleigh range, and what the committed +-1 mm ladder can see
spot = {}
for d_in in (5.0, 7.5):
    for m2 in (1.05, 1.1, 1.3):
        w0 = m2 * LAM * F / (math.pi * d_in / 2)           # waist radius, mm
        zr = math.pi * w0 ** 2 / (m2 * LAM)                 # mm
        grow = lambda dz: math.sqrt(1 + (dz / zr) ** 2) - 1
        spot[f"D{d_in:g}_M2_{m2:g}"] = {"spot_um": round(2e3 * w0, 1), "zR_mm": round(zr, 2),
                                         "growth_at_1mm_pct": round(100 * grow(1.0), 2),
                                         "growth_at_8mm_pct": round(100 * grow(8.0), 1)}
out["1_spot_and_ladder"] = spot

# 2. F14: PR 556's calibration grid in the frame of the lens axis
pitch, field_d, half_w = 5.0, 60.0, 38.0
n = int(math.floor(half_w / pitch + 1e-9))
g = np.arange(-n, n + 1) * pitch
X, Y = np.meshgrid(g, g)
P = np.c_[X.ravel(), Y.ravel()]
P = P[np.hypot(P[:, 0], P[:, 1]) <= field_d / 2 + 1e-9]
axis = np.array([0.0, -30.0])
r = np.hypot(*(P - axis).T)
i0 = np.lexsort((P[:, 0], P[:, 1]))[0]                  # lowest y, then lowest x, as numpy.lexsort orders it
ox, oy = P[i0] + 1.5
L_ends = np.array([[ox, oy + 3.0], [ox, oy], [ox + 1.5, oy]])
arm = 0.6
# nearest approach of each cross's arms to the axis (two 1.2 mm strokes through the node)
def cross_min(p):
    best = 1e9
    for dx, dy in ((1, 0), (0, 1)):
        t = np.clip(np.dot(axis - p, (dx, dy)), -arm, arm)
        best = min(best, float(np.hypot(*(p + t * np.array((dx, dy)) - axis))))
    return best
cm = np.array([cross_min(p) for p in P])
out["2_F14_grid"] = {"crosses": int(len(P)), "lowest_left_node": P[i0].tolist(),
                     "crosses_with_node_on_axis": int(np.sum(r < 1e-9)),
                     "crosses_whose_node_is_within_15mm": int(np.sum(r < 15.0)),
                     "crosses_whose_node_is_within_15.6mm": int(np.sum(r < 15.6)),
                     "crosses_with_an_arm_inside_15mm": int(np.sum(cm < 15.0)),
                     "L_mark_distance_to_axis_mm": [round(float(np.hypot(*(e - axis))), 2) for e in L_ends]}

# 3. F5: the dump's irradiance behind a thin f = -12 mm lens in the converging cone
LIMIT, P_W, D_IN = 150.0, 400.0, 5.0
DECK, ELBOWS, BODY, TIP = -52.7, 28.0, 114.3, 16.4
mouth = DECK + ELBOWS + BODY
def at_absorber(h_lens, f_lens):
    d_lens = D_IN * h_lens / F                         # cone's 1/e^2 diameter at the lens (geometric; zR << h)
    s_i = 1.0 / (1.0 / f_lens + 1.0 / h_lens)          # virtual source above the lens (negative = above)
    L = h_lens - mouth + TIP
    d = d_lens * (-s_i + L) / (-s_i)
    w_cm = d / 20.0
    peak = 2 * P_W / (math.pi * w_cm ** 2)
    return {"lens_to_cone_tip_mm": round(L, 1), "beam_at_lens_mm": round(d_lens, 2), "beam_at_tip_mm": round(d, 1),
            "peak_W_cm2": round(peak), "peak_over_limit": round(peak / LIMIT, 2),
            "mean_over_limit": round(peak / 2 / LIMIT, 2)}
out["3_F5_dump"] = {"mouth_z_mm": round(mouth, 1),
                    "lens_at_h120_f-12": at_absorber(120.0, -12.0),
                    "lens_in_window_seat_z167.7_f-12": at_absorber(167.7, -12.0),
                    "lens_in_window_seat_z152.0_f-12": at_absorber(152.0, -12.0),
                    "lens_in_window_seat_z152.0_f-9": at_absorber(152.0, -9.0)}

# 4. The 60 um question: the lack-of-fusion sum with the step and with the loose-powder depth
W, D, h = 177.0, 83.0, 100.0
out["4_lack_of_fusion"] = {f"layer_{t:g}um": round((h / W) ** 2 + (t / D) ** 2, 3) for t in (30.0, 60.0)}
out["4_lack_of_fusion"]["energy_J_per_mm3"] = round(255.0 / (1250.0 * 0.10 * 0.030), 1)
out["4_lack_of_fusion"]["energy_J_per_m"] = round(255.0 / 1.25, 1)

# 5. F5 again, for a lid 20 to 24 mm lower than the CAD's (the Wiegmann's sales drawing: an 8.00 in tub and a flat lid
#    on its rim, against the Saginaw's 8 in body and 25 mm collar that the CAD's 226.5 mm comes from). The window's
#    seat moves down with the lid; the deck and the dump do not.
out["5_F5_seat_for_a_lower_lid"] = {f"lid_{dz:g}mm_lower_f{f:g}": at_absorber(167.7 - dz, f)["peak_over_limit"]
                                    for dz in (20.0, 22.0, 24.0) for f in (-12.0, -9.0, -6.0)}

if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    (here / "out").mkdir(exist_ok=True)
    (here / "out" / "retry_checks.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
