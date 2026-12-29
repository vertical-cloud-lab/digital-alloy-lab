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
- The committed programs `process/out/rung1_bare_plate.npz`, `rung2_single_tracks.npz`,
  `build_first_coupons_15mm.npz` and `build_t3_three_bars_11mm.npz` (PR 294, 499a3a4, unchanged on this branch), read
  as data for sections 5 to 7; the reduced section is ASTM E8 sub-size flat, 32 x 6 mm, centered on each blank.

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


# 5. F10: the committed rung programs against the interim rule "every line above 50 W goes 30 mm or more from the lens
#    axis". The files are PR 294's (499a3a4, unchanged on this branch); each segment row is delta-coded in um, and each
#    part's power is in the meta's pset name. The lines run along x through x = 0, so the nearest approach is |cy + 30|.
import re
PROG = Path(__file__).resolve().parents[2] / "process" / "out"
f10 = {}
for name in ("rung1_bare_plate", "rung2_single_tracks"):
    d = np.load(PROG / f"{name}.npz", allow_pickle=False)
    segs = np.cumsum(d["seg_delta_um"].astype(np.int64), axis=0) / 1000.0
    meta = json.loads(str(d["meta"]))
    assert np.allclose(segs[:, 1], segs[:, 3]) and np.allclose(segs[:, 0] + segs[:, 2], 0)   # lines along x, centred
    rows = [(float(re.match(r"([\d.]+)W", q["pset"]).group(1)), abs(q["cy"] - axis[1])) for q in meta["parts"]]
    inside = [w for w, r in rows if r < 30.0 and w > 50.0]
    f10[name] = {"lines": len(rows), "above_50W_inside_30mm": len(inside),
                 "their_powers_W": sorted(set(inside)), "all_powers_W": sorted(set(w for w, _ in rows)),
                 "nearest_mm": round(min(r for _, r in rows), 2)}
out["5_F10_rungs_inside_30mm"] = f10

# 6. F10 again: the committed builds' parts against the same 30 mm line. Here the delta coding runs over the whole file
#    (decoding per layer puts T3 vectors 104 mm out, past the field, and cube C's past its own edges).
def seg_dist(S):
    a, b = S[:, :2], S[:, 2:]
    ab = b - a
    L2 = (ab ** 2).sum(1)
    t = np.where(L2 > 0, ((axis - a) * ab).sum(1) / np.where(L2 > 0, L2, 1.0), 0.0).clip(0, 1)
    return np.hypot(*(a + t[:, None] * ab - axis).T)
f10b = {}
for name in ("build_first_coupons_15mm", "build_t3_three_bars_11mm"):
    d = np.load(PROG / f"{name}.npz", allow_pickle=False)
    S = np.cumsum(d["seg_delta_um"].astype(np.int64), axis=0) / 1000.0
    r = seg_dist(S)
    meta = json.loads(str(d["meta"]))
    f10b[name] = {q["name"]: {"nearest_mm": round(float(r[d["part"] == i].min()), 1),
                              "vectors_inside_30mm_pct": round(100 * float((r[d["part"] == i] < 30.0).mean()))}
                  for i, q in enumerate(meta["parts"]) if (d["part"] == i).any()}
out["6_F10_builds_inside_30mm"] = f10b

# 7. F2: where the inward-hatch rule cuts the T3 build's hatch lines. Model: a hatch line (kind 0) is cut at the foot of
#    the perpendicular from the lens axis when that foot lies inside the line; count the feet inside each bar's
#    machined reduced section (ASTM E8 sub-size flat: 32 mm long, 6 mm wide, centered on the 104 x 13 mm blank).
d = np.load(PROG / "build_t3_three_bars_11mm.npz", allow_pickle=False)
S = np.cumsum(d["seg_delta_um"].astype(np.int64), axis=0) / 1000.0
meta = json.loads(str(d["meta"]))
a, b = S[:, :2], S[:, 2:]
ab = b - a
L2 = (ab ** 2).sum(1)
tt = np.where(L2 > 0, ((axis - a) * ab).sum(1) / np.where(L2 > 0, L2, 1.0), -1.0)
foot = a + tt[:, None] * ab
cut = (d["kind"] == 0) & (tt > 0) & (tt < 1)
f2 = {"vectors_before": int(len(S)), "vectors_after_cutting": int(len(S) + cut.sum())}
for i, q in enumerate(meta["parts"]):
    m = cut & (d["part"] == i)
    f = foot[m]
    f2[q["name"]] = {"cuts": int(m.sum()),
                     "cuts_in_reduced_section": int(((np.abs(f[:, 0] - q["cx"]) <= 16.0)
                                                     & (np.abs(f[:, 1] - q["cy"]) <= 3.0)).sum())}
out["7_F2_cuts"] = f2

if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    (here / "out").mkdir(exist_ok=True)
    (here / "out" / "retry_checks.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
