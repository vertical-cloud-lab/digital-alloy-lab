"""FT-1 audit (issue 661): does anything set the build plate level with the powder plane?

The plate (substrate on the heater plate) hangs on the end of a 1/2 in. x 0.035 in. tube. The heater plate's socket
is 12.95 +0.05/0 x 8 deep on a 12.62-12.73 rod, so the socket's wall does not set the plate's attitude; the rod's
end face on the socket's floor does. The bore guides the plate with 0.1 mm a side over the stack's 30 mm height, so
it only caps the tilt. This script takes the tolerances the drawings give (fab/out/pieces.json at 499a3a4) and asks
how far out of level the plate's face comes, against the pass mark of procedure P-07d (PR 505, 59cf1d8): every gap
within +-0.02 mm of the mean.

Part 2: the section left in the rod at the lead notches (MK-06a: three 7 mm notches; MK-06c: five, which the fab
pack's own note says merge into one 258 degree window), as a spring and against yield.

usage: python plate_level.py        (writes plate_level.json next to itself)
"""
import json
import math
import pathlib
import random

OUT = pathlib.Path(__file__).parent
random.seed(661)

ROD_OD = 12.70
SEAT_D = 12.70                 # the rod's end face bears on its own outside diameter at most
TOL = {
    # name: (limit in mm, across this many mm, source)
    "rod end square": (0.05, ROD_OD, "MK-06a/c tol: 'ends square within 0.05'"),
    "socket floor": (0.02, 12.95, "not on the drawing; a helix-milled flat floor, assumed 0.02"),
    "heater plate top to its underside": (0.03, None, "MK-04/MK-25 tol: 'parallel to the bottom within 0.03' (over the plate)"),
    "substrate thickness": (0.06, None, "MK-05/MK-26 tol: thickness 6.00 +-0.03 (wedge up to 0.06 over the plate)"),
}
ROD_TO_BORE_MRAD = 1.0          # the drive's travel against the bore: the audit's own ask (0.8 to 5 mrad), not a drawing


def tilt_samples(span_plate, n=200000, dist="uniform"):
    """Sum of the contributions as 2-D tilt vectors (mrad) with random directions."""
    out = []
    for _ in range(n):
        tx = ty = 0.0
        for name, (lim, across, _src) in TOL.items():
            L = across if across else span_plate
            mag = lim / L * 1000.0
            m = random.uniform(0, mag) if dist == "uniform" else min(abs(random.gauss(0, mag / 3)), mag)
            a = random.uniform(0, 2 * math.pi)
            tx += m * math.cos(a)
            ty += m * math.sin(a)
        m = random.uniform(0, ROD_TO_BORE_MRAD)
        a = random.uniform(0, 2 * math.pi)
        tx += m * math.cos(a)
        ty += m * math.sin(a)
        out.append((tx, ty))
    return out


def pct(v, p):
    v = sorted(v)
    return v[min(len(v) - 1, int(p / 100.0 * len(v)))]


res = {"inputs": {k: {"limit_mm": v[0], "across_mm": v[1], "source": v[2]} for k, v in TOL.items()},
       "rod_to_bore_mrad": ROD_TO_BORE_MRAD}

# worst case and what the pass mark needs
worst40 = sum(v[0] / (v[1] or 39.8) for v in TOL.values()) * 1000 + ROD_TO_BORE_MRAD
worst_t3 = sum(v[0] / (v[1] or 112.0) for v in TOL.values()) * 1000 + ROD_TO_BORE_MRAD
res["worst_case_mrad"] = {"d40": round(worst40, 2), "t3": round(worst_t3, 2)}
res["rod_end_alone_mrad"] = round(0.05 / ROD_OD * 1000, 2)
cap = {"d40": 2 * 0.100 / 30.0 * 1000, "t3": 2 * 0.085 / 30.0 * 1000}      # bore clearance over the stack's height
res["bore_caps_tilt_at_mrad"] = {k: round(v, 2) for k, v in cap.items()}

beds = {
    # bed: (plate span for the parallelism tolerances, the spans the check is made over)
    "d40": (39.8, {"across the O30 build area": 30.0, "across the O40 disc": 39.8}),
    "t3": (112.0, {"along the 112 mm plate": 112.0, "across its 51 mm width": 51.0}),
}
PASS_RANGE = 0.04               # P-07d: every gap within +-0.02 of the mean
for bed, (span, checks) in beds.items():
    for dist in ("uniform", "normal"):
        s = tilt_samples(span, dist=dist)
        mags = [min(math.hypot(a, b), cap[bed]) for a, b in s]
        r = {"tilt_mrad_p50": round(pct(mags, 50), 2), "tilt_mrad_p90": round(pct(mags, 90), 2),
             "tilt_mrad_p99": round(pct(mags, 99), 2)}
        for label, L in checks.items():
            if bed == "d40":
                rng = [m * L / 1000.0 for m in mags]                           # a round area: the full tilt shows
            else:                                                             # a rectangle: the component along L
                rng = [min(abs(a), cap[bed]) * L / 1000.0 for a, _b in s]
            r[label] = {"range_mm_p50": round(pct(rng, 50), 3), "range_mm_p90": round(pct(rng, 90), 3),
                        "pass_fraction": round(sum(1 for x in rng if x <= PASS_RANGE) / len(rng), 3),
                        "tilt_allowed_mrad": round(PASS_RANGE / L * 1000, 2),
                        "rod_end_runout_allowed_mm": round(PASS_RANGE / L * ROD_OD, 4)}
        res[f"{bed}_{dist}"] = r

# ---------------- part 2: the rod's section at the lead notches ----------------
E = 193e3                      # 304, MPa
SY = 205.0                     # annealed 304 tube, 0.2 % proof (ASTM A269's minimum is 205 MPa)
t = 0.889
Rm = ROD_OD / 2 - t / 2
Ro = ROD_OD / 2
H = 6.5                        # the notches' height


def arc_section(half_angle_deg):
    """One arc web of half-angle a, symmetric about +y. Returns (area, ybar, I about the centroid's x axis (weak),
    I about the y axis (strong))."""
    a = math.radians(half_angle_deg)
    A = 2 * a * Rm * t
    ybar = Rm * math.sin(a) / a
    Ix = Rm ** 3 * t * (a + math.sin(a) * math.cos(a) - 2 * math.sin(a) ** 2 / a)
    Iy = Rm ** 3 * t * (a - math.sin(a) * math.cos(a))
    return A, ybar, Ix, Iy


full_I = math.pi / 64 * (ROD_OD ** 4 - (ROD_OD - 2 * t) ** 4)
sec = {"full tube I mm4": round(full_I, 1)}

# MK-06a: three notches 7 wide (each spans 2*asin(3.5/6.35) = 66.9 deg) at 120 deg: three webs of 53.1 deg
span_notch = 2 * math.degrees(math.asin(3.5 / Ro))
web3 = 120.0 - span_notch
I3 = 0.5 * Rm ** 3 * t * math.radians(3 * web3)          # three-fold symmetry: the same about every axis
sec["MK-06a"] = {"notch_span_deg": round(span_notch, 1), "web_deg_each": round(web3, 1), "I_mm4": round(I3, 1),
                 "fraction_of_full": round(I3 / full_I, 2),
                 "yield_moment_Nmm": round(SY * I3 / Ro, 0),
                 "tilt_per_Nmm_mrad": round(H / (E * I3) * 1000, 5)}

# MK-06c: notches at 84.4, 120.8, 180, 239.2, 275.6 deg from the set screw, each +-33.45 deg: one window
angs = [84.4, 120.8, 180.0, 239.2, 275.6]
lo, hi = min(angs) - span_notch / 2, max(angs) + span_notch / 2
web = 360.0 - (hi - lo)
A, ybar, Ix, Iy = arc_section(web / 2)
c_weak = max(ybar - Rm * math.cos(math.radians(web / 2)) + 0.0, Ro - ybar)      # ends of the arc, or its crown
c_strong = Ro * math.sin(math.radians(web / 2))
My_weak = SY * Ix / c_weak
My_strong = SY * Iy / c_strong
W_plate = 112 * 51 * 30 * 2.70e-6 * 9.81                 # the T3 plate stack's weight, N
sec["MK-06c"] = {
    "window_deg": round(hi - lo, 1), "web_deg": round(web, 1), "web_area_mm2": round(A, 2),
    "web_centroid_from_axis_mm": round(ybar, 2),
    "I_weak_mm4": round(Ix, 2), "I_strong_mm4": round(Iy, 1),
    "weak_fraction_of_full": round(Ix / full_I, 4), "strong_fraction_of_full": round(Iy / full_I, 3),
    "tilt_per_Nmm_weak_mrad": round(H / (E * Ix) * 1000, 4),
    "tilt_per_Nmm_strong_mrad": round(H / (E * Iy) * 1000, 5),
    "plate_weight_N": round(W_plate, 2),
    "sag_from_own_weight_mrad": round(W_plate * ybar * H / (E * Ix) * 1000, 3),
    "sag_from_own_weight_across_51_mm": round(W_plate * ybar * H / (E * Ix) * 51.0, 4),
    # the web is centred on the set screw (MK-25: on the -y side), so the weak axis is x: the plate's +-y edges rock
    "force_at_the_plate_long_edge_25.5mm_per_0.02mm_there_N": round(0.02 / 25.5 / (H / (E * Ix)) / 25.5, 2),
    "force_at_the_plate_end_56mm_per_0.02mm_there_N": round(0.02 / 56.0 / (H / (E * Iy)) / 56.0, 2),
    "yield_moment_weak_Nmm": round(My_weak, 0), "yield_moment_strong_Nmm": round(My_strong, 0),
    "force_to_yield_at_the_long_edge_25.5mm_N": round(My_weak / 25.5, 1),
    "force_to_yield_at_the_plate_end_56mm_N": round(My_strong / 56.0, 1),
}
res["rod_sections"] = sec
json.dump(res, open(OUT / "plate_level.json", "w"), indent=1)

print("rod end alone, at the drawing's limit: %.2f mrad; worst case of the chain: O40 %.1f, T3 %.1f mrad; the bore caps "
      "the tilt at %.1f (O40) and %.1f (T3) mrad" % (res["rod_end_alone_mrad"], worst40, worst_t3, cap["d40"], cap["t3"]))
for k in ("d40_uniform", "d40_normal", "t3_uniform", "t3_normal"):
    r = res[k]
    print(k, "tilt p50 %.2f p90 %.2f mrad" % (r["tilt_mrad_p50"], r["tilt_mrad_p90"]))
    for label, v in r.items():
        if isinstance(v, dict):
            print("    %-28s range p50 %.3f p90 %.3f mm; passes +-0.02: %4.1f %%; needs tilt <= %.2f mrad = rod end "
                  "square within %.4f mm" % (label, v["range_mm_p50"], v["range_mm_p90"], 100 * v["pass_fraction"],
                                             v["tilt_allowed_mrad"], v["rod_end_runout_allowed_mm"]))
print(json.dumps(sec, indent=1))
