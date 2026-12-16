#!/usr/bin/env python3
"""How hot the light that comes back off the plate makes the parts it lands on (issue 451, second pass): order-of-
magnitude estimates from out/stray.json, for the damage table in the README.

Every input below is a source value or an estimate, labeled as such; the models are textbook upper bounds:

  1. Local, parked: the 4 mm cell with the highest irradiance, absorbed and held there in steady state on a
     semi-infinite block: dT = q a / k for a uniform disc of radius a (Carslaw and Jaeger; a = 2.26 mm, the disc of the
     cell's area). The light moves with the scan, so the real rise is lower.
  2. Ghost focus, parked: a Gaussian spot of the ghost's power P and peak irradiance I0 (its 1/e2 radius
     w = sqrt(2 P / (pi I0))), absorbed and held in steady state: dT = A P / (sqrt(2 pi) k w). Again an upper bound.
  3. Whole part: watts absorbed while the laser is on (mean over the T3 blanks x absorptance), the same averaged over
     a layer (x the beam-on share the fast-track's box budget implies, 0.38), and the heating rate of 100 g of
     aluminum with no cooling at all (an upper bound on how fast it warms while the laser is on).
  4. The door and walls are painted steel sheet, not blocks: their rise is the layer-averaged absorbed flux over
     the sheet's area shed by natural convection from both faces, dT = q / (2 h), h 5-10 W/m2 K (estimate).
  5. The box: the light that leaves the plate and stays in the box, against the absorbed laser heat the fast-track
     README's box budget counts (46-91 W averaged over a layer at 400 W, 30 % of the plate scanned, A 0.3-0.6).

-> out/thermal.json.  Run: python desktop-lpbf/analysis/optics/back-reflection/sim/run_thermal.py  (stdlib only)
"""
from __future__ import annotations

import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "out"

# ---------------------------------------------------------------------------------------------------------------
# inputs
# ---------------------------------------------------------------------------------------------------------------
K_6061 = 167.0          # W/m K, 6061-T6 (ASM, asm.matweb.com MA6061T6)
CP_AL = 896.0           # J/kg K, 6061-T6 (same page)
K_304 = 16.2            # W/m K, 304 at 100 C (ASM, asm.matweb.com MQ304A)
A_RADIUS = 4.0 / math.sqrt(math.pi) / 2 * 1e-3      # m: the disc with a 4 mm cell's area
ABS = {                 # absorptance at 1.07 um
    "bare 6061": (0.05, 0.15),       # smooth Al 0.047 from n + ik = 1.21 + 10.3i (Boley 2015); oxide, roughness and
                                     # alloy raise it (estimate: up to 0.15; no 1.07 um measurement for 6061 found)
    "black anodize": (0.85, 0.85),   # estimate; no 1.07 um measurement found (edison/sim-damage, data gap)
    "304": (0.3, 0.4),               # estimate for oxidized stainless at 1 um
    "painted steel (box door, walls)": (0.5, 0.9),   # estimate: the enclosure's powder coat, no 1.07 um data
}
FINISH = {              # what each part in run_stray.PARTS is (fast-track/fab; the lens's barrel is the maker's)
    "slot nozzle (6061 on PEEK)": "bare 6061",
    "exhaust collector (6061 on PEEK)": "bare 6061",
    "hopper, parked (304)": "304",
    "slide holder underside (6061)": "bare 6061",
    "slide holder outer wall (6061)": "bare 6061",
    "slide holder bore (6061)": "bare 6061",
    "window clamp ring and seat (6061, FKM O-rings)": "bare 6061",
    "flange and beam tube (6061)": "bare 6061",
    "lens collar (6061)": "bare 6061",
    "lens nose (outside the Ø70 exit)": "black anodize",     # estimate: lens barrels are usually black anodized
    "door underside (steel)": "painted steel (box door, walls)",
    "box walls": "painted steel (box door, walls)",
}
K_OF = {"bare 6061": K_6061, "black anodize": K_6061, "304": K_304, "painted steel (box door, walls)": 50.0}
BOX_BUDGET_W = (46.0, 91.0)       # fast-track README, "Laser heat absorbed, averaged over a layer"
SHEET_AREA_CM2 = {                # run_stray.py's box: interior x +-201.3, y +-150.5, door underside at z 148.12
    "door underside (steel)": 40.26 * 30.10,
    "box walls": 2 * (40.26 + 30.10) * 14.812,
}
H_CONV = (5.0, 10.0)              # W/m2 K, natural convection on each face (estimate)
DUTY = 46.0 / (400 * 0.3)         # the beam-on share of a layer that budget implies (46 W = 400 W x 0.3 x duty)
ABOVE_WINDOW = ("flange and beam tube (6061)", "lens collar (6061)", "lens nose (outside the Ø70 exit)",
                "into the lens (returns.py)")      # outside the box: the light that goes back up through the window


def local_dT(q_Wcm2, A, k):
    return A * q_Wcm2 * 1e4 * A_RADIUS / k


def ghost_dT(P, I0_Wcm2, A, k):
    w = math.sqrt(2 * P / (math.pi * I0_Wcm2 * 1e4))
    return A * P / (math.sqrt(2 * math.pi) * k * w), w


def main():
    st = json.loads((OUT / "stray.json").read_text())
    res = {"inputs": dict(k_6061=K_6061, cp_al=CP_AL, k_304=K_304, absorptance=ABS, finish=FINISH,
                          cell_radius_mm=A_RADIUS * 1e3, box_budget_W=BOX_BUDGET_W, duty=DUTY),
           "parts": {}, "ghosts": {}, "box": {}}
    for surf in ("polished k 0.58", "milled_x k 0.58", "blasted k 0.58", "powder k 0.58",
                 "melt pool (2 um dimple) k 0.58"):
        e = st["surfaces"][surf]
        rows = {}
        for part, fin in FINISH.items():
            a_lo, a_hi = ABS[fin]
            k = K_OF[fin]
            mean_W, max_W = e["mean_W"].get(part, 0.0), e["max_W"].get(part, 0.0)
            q = e["peak_Wcm2_4mm"].get(part)
            sheet = part in SHEET_AREA_CM2
            r = dict(finish=fin, mean_W=mean_W, max_W=max_W,
                     absorbed_mean_W=(a_lo * mean_W, a_hi * mean_W),
                     absorbed_layer_avg_W=(a_lo * mean_W * DUTY, a_hi * mean_W * DUTY),
                     K_per_min_per_100g_Al=None if sheet else (a_lo * mean_W / (0.1 * CP_AL) * 60,
                                                              a_hi * mean_W / (0.1 * CP_AL) * 60),
                     peak_Wcm2=q,
                     local_dT_K=None if (q is None or sheet) else (local_dT(q, a_lo, k), local_dT(q, a_hi, k)))
            if sheet:
                qa = [a * mean_W * DUTY / SHEET_AREA_CM2[part] * 1e4 for a in (a_lo, a_hi)]      # W/m2, layer mean
                r["sheet_dT_K"] = (qa[0] / (2 * H_CONV[1]), qa[1] / (2 * H_CONV[0]))
            rows[part] = r
        # the box: what leaves the plate and stays in the box (everything but what goes back up through the window)
        refl = e["P_refl_W"]
        up = sum(e["mean_W"].get(p, 0.0) for p in ABOVE_WINDOW)
        res["parts"][surf] = rows
        res["box"][surf] = dict(P_refl_W=refl, back_up_through_window_W=up, stays_in_box_share=1 - up / refl)
    # the reflected share of the beam that stays in the box, averaged over a layer like the budget's absorbed share
    share = res["box"]["blasted k 0.58"]["stays_in_box_share"]
    res["box"]["reflected_light_in_box_averaged_W"] = (400 * (1 - 0.6) * DUTY * share, 400 * (1 - 0.3) * DUTY * share)
    for lab, faces in st["ghosts"].items():
        out = []
        for f in faces:
            for fin in ("bare 6061", "black anodize"):
                dT, w = ghost_dT(f["P_W"], f["worst_Wcm2"], ABS[fin][1], K_6061)
                out.append(dict(face=f["face"], P_W=f["P_W"], worst_Wcm2=f["worst_Wcm2"], spot_w_um=w * 1e6,
                                on=fin, parked_dT_K=dT))
        res["ghosts"][lab] = out
    (OUT / "thermal.json").write_text(json.dumps(res, indent=1) + "\n")

    print("part / surface: mean W, absorbed W (laser on), layer-avg absorbed W, K/min per 100 g Al (no cooling) or "
          "the sheet's rise, peak W/cm2, local parked dT (K)")
    for surf, rows in res["parts"].items():
        print(surf)
        for part, r in rows.items():
            if r["mean_W"] < 0.5:
                continue
            ldt = "" if r["local_dT_K"] is None else "%.2g-%.2g" % r["local_dT_K"]
            rate = ("sheet +%.1f-%.1f K" % r["sheet_dT_K"]) if "sheet_dT_K" in r else \
                ("%5.2f-%5.2f K/min" % r["K_per_min_per_100g_Al"])
            print("   %-48s %6.1f  %5.1f-%5.1f  %5.1f-%5.1f  %-20s %8s  %s" % (
                part, r["mean_W"], *r["absorbed_mean_W"], *r["absorbed_layer_avg_W"], rate,
                "" if r["peak_Wcm2"] is None else "%.0f" % r["peak_Wcm2"], ldt))
    print("box:", json.dumps(res["box"], indent=None))
    print("ghosts (parked, steady state, at the worst point):")
    for lab, rows in res["ghosts"].items():
        for r in rows:
            if r["face"].startswith("slide, upper") or r["face"].startswith("window, lower"):
                print("   %-60s %-18s %-14s %5.2f W, %8.0f W/cm2, w %4.0f um: +%.0f K" % (
                    lab, r["face"], r["on"], r["P_W"], r["worst_Wcm2"], r["spot_w_um"], r["parked_dT_K"]))


if __name__ == "__main__":
    main()
